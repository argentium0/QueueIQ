import math
import secrets
import sqlite3
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from .database import get_db_connection
from .config import settings
from .metrics import WAITING_TICKETS_GAUGE, ACTIVE_COUNTERS_GAUGE, COMPLETED_TICKETS_TOTAL

def get_utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def parse_iso(ts_str: Optional[str]) -> Optional[datetime]:
    if not ts_str:
        return None
    try:
        return datetime.fromisoformat(ts_str)
    except Exception:
        return None

def get_service_prefix(service_name: str) -> str:
    words = service_name.strip().split()
    if len(words) >= 2:
        return f"{words[0][:1]}{words[1][:1]}".upper()
    return service_name[:3].upper()

def get_recent_mean_service_minutes(conn: sqlite3.Connection, service_id: Optional[int] = None) -> float:
    """Computes mean service duration (in minutes) for recent completed tickets. Defaults to 5.0 mins."""
    query = """
        SELECT called_at, completed_at FROM tickets 
        WHERE status = 'COMPLETED' AND called_at IS NOT NULL AND completed_at IS NOT NULL
    """
    params = []
    if service_id:
        query += " AND service_id = ?"
        params.append(service_id)
    query += " ORDER BY completed_at DESC LIMIT 20;"
    
    cursor = conn.cursor()
    cursor.execute(query, params)
    rows = cursor.fetchall()
    if not rows:
        return 5.0  # default 5 minutes when no historical data

    durations = []
    for row in rows:
        t_called = parse_iso(row["called_at"])
        t_comp = parse_iso(row["completed_at"])
        if t_called and t_comp:
            diff_min = max(0.5, (t_comp - t_called).total_seconds() / 60.0)
            durations.append(diff_min)

    return sum(durations) / len(durations) if durations else 5.0

def join_queue(service_id: int) -> Dict[str, Any]:
    with get_db_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            # Check service validity
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, active FROM services WHERE id = ?;", (service_id,))
            service = cursor.fetchone()
            if not service or not service["active"]:
                raise ValueError("Service not found or inactive")

            # Determine token number
            prefix = get_service_prefix(service["name"])
            cursor.execute("SELECT COUNT(*) as count FROM tickets WHERE service_id = ?;", (service_id,))
            seq = cursor.fetchone()["count"] + 1
            token_number = f"{prefix}-{seq:03d}"
            
            # Generate unguessable private ticket reference
            private_ref = secrets.token_urlsafe(16)
            joined_at = get_utc_now()

            cursor.execute("""
                INSERT INTO tickets (service_id, token_number, status, joined_at, private_reference_hash)
                VALUES (?, ?, 'WAITING', ?, ?);
            """, (service_id, token_number, joined_at, private_ref))
            ticket_id = cursor.lastrowid

            # Calculate position
            cursor.execute("""
                SELECT COUNT(*) as pos FROM tickets 
                WHERE service_id = ? AND status = 'WAITING' AND (joined_at < ? OR (joined_at = ? AND id <= ?));
            """, (service_id, joined_at, joined_at, ticket_id))
            position = cursor.fetchone()["pos"]

            # Count active counters for this service
            cursor.execute("""
                SELECT COUNT(*) as active_count FROM counters 
                WHERE service_id = ? AND status IN ('OPEN', 'BUSY');
            """, (service_id,))
            active_counters = cursor.fetchone()["active_count"]

            mean_service_min = get_recent_mean_service_minutes(conn, service_id)
            if active_counters > 0:
                est_wait = math.ceil(position / active_counters) * int(mean_service_min)
            else:
                est_wait = None  # Counter not open yet

            # Update Prometheus waiting metric
            cursor.execute("SELECT COUNT(*) as total_waiting FROM tickets WHERE service_id = ? AND status = 'WAITING';", (service_id,))
            WAITING_TICKETS_GAUGE.labels(service_name=service["name"]).set(cursor.fetchone()["total_waiting"])

            conn.execute("COMMIT;")

            return {
                "ticket_id": ticket_id,
                "token_number": token_number,
                "status": "WAITING",
                "joined_at": joined_at,
                "private_reference": private_ref,
                "position": position,
                "estimated_wait_minutes": est_wait
            }
        except Exception:
            conn.execute("ROLLBACK;")
            raise

def get_ticket_by_ref(private_ref: str) -> Optional[Dict[str, Any]]:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT t.*, s.name as service_name, c.name as counter_name
            FROM tickets t
            JOIN services s ON t.service_id = s.id
            LEFT JOIN counters c ON t.counter_id = c.id
            WHERE t.private_reference_hash = ?;
        """, (private_ref,))
        ticket = cursor.fetchone()
        if not ticket:
            return None

        status = ticket["status"]
        position = 0
        est_wait = None

        if status == "WAITING":
            cursor.execute("""
                SELECT COUNT(*) as pos FROM tickets 
                WHERE service_id = ? AND status = 'WAITING' 
                  AND (joined_at < ? OR (joined_at = ? AND id <= ?));
            """, (ticket["service_id"], ticket["joined_at"], ticket["joined_at"], ticket["id"]))
            position = cursor.fetchone()["pos"]

            cursor.execute("""
                SELECT COUNT(*) as active_count FROM counters 
                WHERE service_id = ? AND status IN ('OPEN', 'BUSY');
            """, (ticket["service_id"],))
            active_counters = cursor.fetchone()["active_count"]
            mean_service_min = get_recent_mean_service_minutes(conn, ticket["service_id"])
            if active_counters > 0:
                est_wait = math.ceil(position / active_counters) * int(mean_service_min)
        elif status == "CALLED":
            position = 0
            est_wait = 0

        return {
            "ticket_id": ticket["id"],
            "token_number": ticket["token_number"],
            "service_id": ticket["service_id"],
            "service_name": ticket["service_name"],
            "status": ticket["status"],
            "joined_at": ticket["joined_at"],
            "called_at": ticket["called_at"],
            "completed_at": ticket["completed_at"],
            "counter_id": ticket["counter_id"],
            "counter_name": ticket["counter_name"],
            "position": position,
            "estimated_wait_minutes": est_wait
        }

def cancel_ticket_by_ref(private_ref: str) -> Dict[str, Any]:
    with get_db_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id, service_id, status FROM tickets WHERE private_reference_hash = ?;", (private_ref,))
            ticket = cursor.fetchone()
            if not ticket:
                raise ValueError("Ticket not found")
            if ticket["status"] != "WAITING":
                raise ValueError(f"Cannot cancel ticket in status '{ticket['status']}'")

            now = get_utc_now()
            cursor.execute("""
                UPDATE tickets SET status = 'CANCELLED', completed_at = ?
                WHERE id = ? AND status = 'WAITING';
            """, (now, ticket["id"]))

            # Update Prometheus metric
            cursor.execute("SELECT name FROM services WHERE id = ?;", (ticket["service_id"],))
            s_name = cursor.fetchone()["name"]
            cursor.execute("SELECT COUNT(*) as total_waiting FROM tickets WHERE service_id = ? AND status = 'WAITING';", (ticket["service_id"],))
            WAITING_TICKETS_GAUGE.labels(service_name=s_name).set(cursor.fetchone()["total_waiting"])

            conn.execute("COMMIT;")
            return {"ticket_id": ticket["id"], "status": "CANCELLED", "message": "Ticket successfully cancelled"}
        except Exception:
            conn.execute("ROLLBACK;")
            raise

def get_active_ticket(cursor: sqlite3.Cursor, counter_id: int) -> Optional[sqlite3.Row]:
    return cursor.execute("""
        SELECT id AS ticket_id, token_number, called_at FROM tickets
        WHERE counter_id = ? AND status = 'CALLED'
        ORDER BY called_at, id
        LIMIT 1;
    """, (counter_id,)).fetchone()

def get_operator_counters() -> list[Dict[str, Any]]:
    with get_db_connection() as conn:
        # Read each desk and its called ticket from the same database snapshot.
        conn.execute("BEGIN;")
        try:
            counters = conn.execute("SELECT id, name, status FROM counters ORDER BY id;").fetchall()
            cursor = conn.cursor()
            result = []
            for counter in counters:
                active_ticket = get_active_ticket(cursor, counter["id"])
                result.append({**dict(counter), "active_ticket": dict(active_ticket) if active_ticket else None})
            return result
        finally:
            conn.execute("COMMIT;")

def call_next_ticket(counter_id: int, operator_id: int) -> Optional[Dict[str, Any]]:
    with get_db_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id, service_id, status FROM counters WHERE id = ?;", (counter_id,))
            counter = cursor.fetchone()
            if not counter:
                raise ValueError("Counter not found")
            if counter["status"] == "CLOSED":
                raise ValueError("Cannot call ticket: counter is closed. Please open counter first.")
            if counter["status"] == "BUSY" or get_active_ticket(cursor, counter_id):
                raise ValueError("Counter is currently busy serving a ticket.")

            # Find oldest eligible waiting ticket for this service (FIFO)
            cursor.execute("""
                SELECT id, service_id, token_number FROM tickets
                WHERE service_id = ? AND status = 'WAITING'
                ORDER BY joined_at ASC, id ASC
                LIMIT 1;
            """, (counter["service_id"],))
            next_ticket = cursor.fetchone()
            if not next_ticket:
                conn.execute("COMMIT;")
                return None

            now = get_utc_now()
            # Atomically claim the ticket using conditional update
            cursor.execute("""
                UPDATE tickets 
                SET status = 'CALLED', counter_id = ?, called_at = ?
                WHERE id = ? AND status = 'WAITING';
            """, (counter_id, now, next_ticket["id"]))
            
            if cursor.rowcount == 0:
                # Race condition handled: ticket was already claimed by another counter
                conn.execute("COMMIT;")
                return None

            # Mark counter as BUSY and assign operator
            cursor.execute("""
                UPDATE counters 
                SET status = 'BUSY', operator_id = ?
                WHERE id = ?;
            """, (operator_id, counter_id))

            # Update Prometheus gauge
            cursor.execute("SELECT name FROM services WHERE id = ?;", (counter["service_id"],))
            s_name = cursor.fetchone()["name"]
            cursor.execute("SELECT COUNT(*) as total_waiting FROM tickets WHERE service_id = ? AND status = 'WAITING';", (counter["service_id"],))
            WAITING_TICKETS_GAUGE.labels(service_name=s_name).set(cursor.fetchone()["total_waiting"])

            conn.execute("COMMIT;")
            return {
                "ticket_id": next_ticket["id"],
                "token_number": next_ticket["token_number"],
                "counter_id": counter_id,
                "status": "CALLED",
                "called_at": now
            }
        except Exception:
            conn.execute("ROLLBACK;")
            raise

def complete_ticket(ticket_id: int) -> Dict[str, Any]:
    with get_db_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id, service_id, counter_id, status FROM tickets WHERE id = ?;", (ticket_id,))
            ticket = cursor.fetchone()
            if not ticket:
                raise ValueError("Ticket not found")
            if ticket["status"] != "CALLED":
                raise ValueError(f"Cannot complete ticket with status '{ticket['status']}'")

            now = get_utc_now()
            cursor.execute("""
                UPDATE tickets SET status = 'COMPLETED', completed_at = ?
                WHERE id = ?;
            """, (now, ticket_id))

            # Free up counter to OPEN
            if ticket["counter_id"]:
                cursor.execute("""
                    UPDATE counters SET status = 'OPEN' WHERE id = ?;
                """, (ticket["counter_id"],))

            # Metrics
            cursor.execute("SELECT name FROM services WHERE id = ?;", (ticket["service_id"],))
            s_name = cursor.fetchone()["name"]
            COMPLETED_TICKETS_TOTAL.labels(service_name=s_name).inc()

            conn.execute("COMMIT;")
            return {"ticket_id": ticket_id, "status": "COMPLETED", "message": "Ticket completed successfully"}
        except Exception:
            conn.execute("ROLLBACK;")
            raise

def skip_ticket(ticket_id: int) -> Dict[str, Any]:
    with get_db_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id, service_id, counter_id, status FROM tickets WHERE id = ?;", (ticket_id,))
            ticket = cursor.fetchone()
            if not ticket:
                raise ValueError("Ticket not found")
            if ticket["status"] != "CALLED":
                raise ValueError(f"Cannot skip ticket with status '{ticket['status']}'")

            now = get_utc_now()
            cursor.execute("""
                UPDATE tickets SET status = 'SKIPPED', completed_at = ?
                WHERE id = ?;
            """, (now, ticket_id))

            # Free up counter to OPEN
            if ticket["counter_id"]:
                cursor.execute("""
                    UPDATE counters SET status = 'OPEN' WHERE id = ?;
                """, (ticket["counter_id"],))

            conn.execute("COMMIT;")
            return {"ticket_id": ticket_id, "status": "SKIPPED", "message": "Ticket marked as skipped"}
        except Exception:
            conn.execute("ROLLBACK;")
            raise

def update_counter_status(counter_id: int, new_status: str, operator_id: Optional[int] = None) -> Dict[str, Any]:
    with get_db_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id, status FROM counters WHERE id = ?;", (counter_id,))
            counter = cursor.fetchone()
            if not counter:
                raise ValueError("Counter not found")
            if get_active_ticket(cursor, counter_id):
                raise ValueError("Complete or skip the active ticket before changing the desk status.")

            if new_status == "OPEN":
                cursor.execute("""
                    UPDATE counters SET status = 'OPEN', operator_id = ? WHERE id = ?;
                """, (operator_id, counter_id))
            elif new_status == "CLOSED":
                cursor.execute("""
                    UPDATE counters SET status = 'CLOSED' WHERE id = ?;
                """, (counter_id,))

            # Update Prometheus metric for active counters
            cursor.execute("SELECT COUNT(*) as count FROM counters WHERE status IN ('OPEN', 'BUSY');")
            ACTIVE_COUNTERS_GAUGE.set(cursor.fetchone()["count"])

            conn.execute("COMMIT;")
            return {"counter_id": counter_id, "status": new_status}
        except Exception:
            conn.execute("ROLLBACK;")
            raise

def get_public_display() -> Dict[str, Any]:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        # Active calls (status = 'CALLED')
        cursor.execute("""
            SELECT t.token_number, t.called_at, c.name as counter_name, s.name as service_name
            FROM tickets t
            JOIN counters c ON t.counter_id = c.id
            JOIN services s ON t.service_id = s.id
            WHERE t.status = 'CALLED'
            ORDER BY t.called_at DESC;
        """)
        active_calls = [
            {
                "token_number": row["token_number"],
                "counter_name": row["counter_name"],
                "service_name": row["service_name"],
                "called_at": row["called_at"]
            }
            for row in cursor.fetchall()
        ]

        # Waiting summary per service
        cursor.execute("""
            SELECT s.name, COUNT(t.id) as waiting_count
            FROM services s
            LEFT JOIN tickets t ON s.id = t.service_id AND t.status = 'WAITING'
            WHERE s.active = 1
            GROUP BY s.id;
        """)
        waiting_summary = {row["name"]: row["waiting_count"] for row in cursor.fetchall()}

        return {
            "active_calls": active_calls,
            "waiting_summary": waiting_summary,
            "timestamp": get_utc_now()
        }

def get_analytics_data() -> Dict[str, Any]:
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Ticket counts
        cursor.execute("""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN status = 'COMPLETED' THEN 1 ELSE 0 END) as completed,
                SUM(CASE WHEN status = 'CANCELLED' THEN 1 ELSE 0 END) as cancelled,
                SUM(CASE WHEN status = 'SKIPPED' THEN 1 ELSE 0 END) as skipped,
                SUM(CASE WHEN status = 'WAITING' THEN 1 ELSE 0 END) as waiting
            FROM tickets;
        """)
        counts = cursor.fetchone()
        total = counts["total"] or 0
        completed = counts["completed"] or 0
        cancelled = counts["cancelled"] or 0
        skipped = counts["skipped"] or 0
        waiting = counts["waiting"] or 0

        # Active counters
        cursor.execute("SELECT COUNT(*) as active FROM counters WHERE status IN ('OPEN', 'BUSY');")
        active_counters = cursor.fetchone()["active"] or 0

        # Average wait time: called_at - joined_at
        cursor.execute("""
            SELECT joined_at, called_at FROM tickets 
            WHERE called_at IS NOT NULL;
        """)
        wait_times = []
        for row in cursor.fetchall():
            tj = parse_iso(row["joined_at"])
            tc = parse_iso(row["called_at"])
            if tj and tc:
                wait_times.append((tc - tj).total_seconds() / 60.0)
        avg_wait = round(sum(wait_times) / len(wait_times), 1) if wait_times else 0.0

        # Average service duration: completed_at - called_at
        cursor.execute("""
            SELECT called_at, completed_at FROM tickets 
            WHERE status = 'COMPLETED' AND called_at IS NOT NULL AND completed_at IS NOT NULL;
        """)
        durations = []
        for row in cursor.fetchall():
            tc = parse_iso(row["called_at"])
            tcomp = parse_iso(row["completed_at"])
            if tc and tcomp:
                durations.append((tcomp - tc).total_seconds() / 60.0)
        avg_service = round(sum(durations) / len(durations), 1) if durations else 0.0

        # Recent mean service duration
        recent_mean_service = round(get_recent_mean_service_minutes(conn), 1)

        # Estimated clearance time: ceil(waiting / active_counters) * recent_mean_service
        if active_counters > 0:
            est_clearance = math.ceil(waiting / active_counters) * int(recent_mean_service)
        else:
            est_clearance = None

        # Congestion recommendation: recommend another counter if estimate exceeds threshold or no active counters
        recommend_additional = False
        if waiting > 0 and (active_counters == 0 or (est_clearance and est_clearance > settings.CONGESTION_THRESHOLD_MINUTES)):
            recommend_additional = True

        # Cancellation & skip rates
        cancel_rate = round((cancelled / total * 100), 1) if total > 0 else 0.0
        skip_rate = round((skipped / total * 100), 1) if total > 0 else 0.0

        # Peak hours: grouped by arrival hour
        cursor.execute("SELECT joined_at FROM tickets;")
        peak_hours: Dict[str, int] = {}
        for row in cursor.fetchall():
            dt = parse_iso(row["joined_at"])
            if dt:
                hour_key = f"{dt.strftime('%H')}:00"
                peak_hours[hour_key] = peak_hours.get(hour_key, 0) + 1

        return {
            "total_tickets": total,
            "completed_tickets": completed,
            "cancelled_tickets": cancelled,
            "skipped_tickets": skipped,
            "waiting_tickets": waiting,
            "active_counters": active_counters,
            "average_wait_minutes": avg_wait,
            "average_service_duration_minutes": avg_service,
            "cancellation_rate_percent": cancel_rate,
            "skip_rate_percent": skip_rate,
            "estimated_clearance_minutes": est_clearance,
            "recommend_additional_counter": recommend_additional,
            "congestion_threshold_minutes": settings.CONGESTION_THRESHOLD_MINUTES,
            "peak_hours": dict(sorted(peak_hours.items())),
            "recent_service_duration_minutes": recent_mean_service
        }
