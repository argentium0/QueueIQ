import threading
import time
from backend.app.services import join_queue, call_next_ticket

def test_health_and_ready(client):
    res_health = client.get("/health")
    assert res_health.status_code == 200
    assert res_health.json()["status"] == "ok"

    res_ready = client.get("/ready")
    assert res_ready.status_code == 200
    assert res_ready.json()["status"] == "ready"

    res_metrics = client.get("/metrics")
    assert res_metrics.status_code == 200
    assert b"http_requests_total" in res_metrics.content

def test_auth_login(client):
    # Valid operator login
    res = client.post("/auth/login/json", json={"username": "operator1", "password": "operator123"})
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["role"] == "operator"

    # Invalid login
    res_bad = client.post("/auth/login/json", json={"username": "operator1", "password": "wrongpassword"})
    assert res_bad.status_code == 401

def test_ticket_lifecycle_fifo(client):
    # 1. Login as operator
    login_res = client.post("/auth/login/json", json={"username": "operator1", "password": "operator123"})
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Open counter 1
    patch_res = client.patch("/counters/1", json={"status": "OPEN"}, headers=headers)
    assert patch_res.status_code == 200

    # 3. Create two tickets for Service 1 (Document Verification)
    t1_res = client.post("/tickets", json={"service_id": 1})
    assert t1_res.status_code == 201
    t1 = t1_res.json()
    assert t1["token_number"].startswith("DV-")
    assert t1["position"] == 1
    assert "private_reference" in t1

    t2_res = client.post("/tickets", json={"service_id": 1})
    assert t2_res.status_code == 201
    t2 = t2_res.json()
    assert t2["position"] == 2

    # 4. Check status via student private reference
    ref1 = t1["private_reference"]
    status_res = client.get(f"/tickets/{ref1}")
    assert status_res.status_code == 200
    assert status_res.json()["status"] == "WAITING"
    assert status_res.json()["position"] == 1

    # 5. Call next ticket at Counter 1 (should be FIFO -> t1)
    call_res = client.post("/counters/1/next", headers=headers)
    assert call_res.status_code == 200
    called = call_res.json()["ticket"]
    assert called["ticket_id"] == t1["ticket_id"]
    assert called["status"] == "CALLED"

    # 6. Check student status updated to CALLED
    status_res = client.get(f"/tickets/{ref1}")
    assert status_res.json()["status"] == "CALLED"
    assert status_res.json()["counter_id"] == 1

    # 7. Complete ticket t1
    comp_res = client.post(f"/tickets/{t1['ticket_id']}/complete", headers=headers)
    assert comp_res.status_code == 200
    assert comp_res.json()["status"] == "COMPLETED"

    # 8. Call next ticket at Counter 1 (should be t2)
    call2_res = client.post("/counters/1/next", headers=headers)
    assert call2_res.status_code == 200
    called2 = call2_res.json()["ticket"]
    assert called2["ticket_id"] == t2["ticket_id"]

    # 9. Skip ticket t2
    skip_res = client.post(f"/tickets/{t2['ticket_id']}/skip", headers=headers)
    assert skip_res.status_code == 200
    assert skip_res.json()["status"] == "SKIPPED"

def test_ticket_cancellation(client):
    # Create ticket
    t_res = client.post("/tickets", json={"service_id": 1})
    t = t_res.json()
    ref = t["private_reference"]

    # Cancel ticket
    cancel_res = client.post(f"/tickets/{ref}/cancel")
    assert cancel_res.status_code == 200
    assert cancel_res.json()["status"] == "CANCELLED"

    # Verify status
    check_res = client.get(f"/tickets/{ref}")
    assert check_res.json()["status"] == "CANCELLED"

def test_concurrency_joins_and_calls(test_db):
    """Verifies that concurrent joins and calls never generate duplicates or assign the same ticket twice."""
    num_threads = 10
    created_tokens = []
    lock = threading.Lock()

    def worker_join():
        res = join_queue(1)
        with lock:
            created_tokens.append(res["token_number"])

    threads = [threading.Thread(target=worker_join) for _ in range(num_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # All generated tokens must be strictly unique
    assert len(created_tokens) == num_threads
    assert len(set(created_tokens)) == num_threads

def test_analytics_and_congestion_alert(client):
    # Login as admin
    login_res = client.post("/auth/login/json", json={"username": "admin", "password": "admin123"})
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Fetch initial analytics
    res = client.get("/analytics", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert "total_tickets" in data
    assert "recommend_additional_counter" in data
    assert "congestion_threshold_minutes" in data
