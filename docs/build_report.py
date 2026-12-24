import base64
import mimetypes
from pathlib import Path

ROOT = Path(r"d:\assignments\sem 7\DEVOPS\project")
SHOTS = ROOT / "docs" / "screenshots"
LOCUST = ROOT / "locust"
OUT_HTML = ROOT / "docs" / "report_source.html"


def img_data_uri(path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(path))
    mime = mime or "image/png"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


imgs = {
    "student_board": img_data_uri(SHOTS / "01_student_and_public_board.png"),
    "operator_desk": img_data_uri(SHOTS / "02_operator_desk.png"),
    "admin_analytics": img_data_uri(SHOTS / "03_admin_analytics.png"),
    "grafana": img_data_uri(SHOTS / "04_grafana_dashboard.png"),
    "dockerhub": img_data_uri(SHOTS / "05_dockerhub_repos.png"),
    "github_contrib": img_data_uri(SHOTS / "06_github_contributors.png"),
    "k8s_cluster": img_data_uri(SHOTS / "07_k8s_cluster.jpg"),
    "jenkins": img_data_uri(SHOTS / "08_jenkins_build.png"),
    "locust_charts": img_data_uri(LOCUST / "total_requests_per_second_1796061595.412.png"),
}

HTML = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>QueueIQ — Final DevOps Technical Project Report</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Hanken+Grotesk:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600;700&display=swap" rel="stylesheet" />
<style>
  @page {{
    size: A4;
    margin: 12mm 13mm 12mm 13mm;
  }}
  @page :first {{
    margin: 0;
  }}

  :root {{
    --emerald: #0A5F38;
    --emerald-dark: #074428;
    --emerald-soft: #ECF5F0;
    --rose: #FC8EAC;
    --rose-soft: #FFF1F5;
    --canary: #FFFF99;
    --ivory: #FAF8F5;
    --ink: #11221B;
    --muted: #52665D;
    --line: rgba(10, 95, 56, 0.16);
  }}

  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}

  body {{
    margin: 0;
    padding: 0;
    font-family: 'Hanken Grotesk', 'Segoe UI', system-ui, sans-serif;
    color: var(--ink);
    background: #FFFFFF;
    font-size: 9pt;
    line-height: 1.44;
  }}

  h1, h2, h3, .serif {{
    font-family: 'Fraunces', Georgia, serif;
    margin: 0;
    color: var(--emerald);
  }}

  .mono, code {{
    font-family: 'IBM Plex Mono', Consolas, monospace;
  }}

  code {{
    font-size: 7.9pt;
    background: var(--emerald-soft);
    color: var(--emerald-dark);
    padding: 0.5px 4px;
    border-radius: 3.5px;
  }}

  /* ---------- COVER PAGE ---------- */
  .cover {{
    width: 210mm;
    height: 297mm;
    background: var(--ivory);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
    page-break-after: always;
  }}

  .cover-hero {{
    background: linear-gradient(145deg, #074428 0%, #0A5F38 62%, #0E7043 100%);
    color: #FFFFFF;
    padding: 15mm 16mm 14mm 16mm;
    position: relative;
  }}

  .cover-hero::after {{
    content: "";
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 5px;
    background: linear-gradient(90deg, var(--rose) 0%, var(--canary) 55%, var(--rose) 100%);
  }}

  .cover-top-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 11mm;
  }}

  .brand-lockup {{
    display: flex;
    align-items: center;
    gap: 10px;
  }}

  .brand-icon {{
    width: 42px;
    height: 42px;
    border-radius: 10px;
    background: rgba(255, 255, 255, 0.12);
    border: 1.5px solid rgba(255, 255, 255, 0.28);
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  .brand-name {{
    font-family: 'Fraunces', Georgia, serif;
    font-size: 20pt;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: -0.03em;
  }}

  .course-pill {{
    background: var(--canary);
    color: var(--emerald-dark);
    font-size: 7.8pt;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    padding: 5.5px 12px;
    border-radius: 999px;
  }}

  .cover-eyebrow {{
    color: var(--rose);
    font-size: 8.2pt;
    font-weight: 800;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin-bottom: 6px;
  }}

  .cover-title {{
    font-family: 'Fraunces', Georgia, serif;
    font-size: 29pt;
    line-height: 1.08;
    font-weight: 700;
    color: #FFFFFF;
    margin: 0 0 10px 0;
    letter-spacing: -0.02em;
  }}

  .cover-subtitle {{
    font-size: 10.6pt;
    color: rgba(255, 255, 255, 0.87);
    max-width: 162mm;
    margin: 0;
    line-height: 1.48;
  }}

  .cover-body {{
    padding: 9mm 16mm 8mm 16mm;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .meta-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin-bottom: 7mm;
  }}

  .meta-box {{
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 9px;
    padding: 8px 10px;
  }}

  .meta-label {{
    font-size: 6.8pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.13em;
    color: var(--muted);
    margin-bottom: 3px;
  }}

  .meta-val {{
    font-size: 8.1pt;
    font-weight: 700;
    color: var(--emerald-dark);
    white-space: nowrap;
  }}

  .cover-section-label {{
    font-size: 7.5pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.16em;
    color: var(--emerald);
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}

  .cover-section-label::before {{
    content: "";
    width: 16px;
    height: 3px;
    background: var(--rose);
    border-radius: 2px;
  }}

  .roster-table {{
    width: 100%;
    border-collapse: collapse;
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 9px;
    overflow: hidden;
    font-size: 8.3pt;
  }}

  .roster-table th {{
    background: var(--emerald);
    color: #FFFFFF;
    text-align: left;
    padding: 7px 9px;
    font-size: 7.2pt;
    letter-spacing: 0.09em;
    text-transform: uppercase;
  }}

  .roster-table td {{
    padding: 6.8px 9px;
    border-bottom: 1px solid var(--line);
    vertical-align: middle;
  }}

  .roster-table tr:last-child td {{
    border-bottom: none;
  }}

  .cover-footer {{
    border-top: 1px solid var(--line);
    padding: 6.5mm 16mm;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #FFFFFF;
    font-size: 8pt;
    color: var(--muted);
  }}

  /* ---------- CONTENT PAGES ---------- */
  .page {{
    page-break-after: always;
    position: relative;
    min-height: 271mm;
    display: flex;
    flex-direction: column;
  }}
  .page:last-child {{
    page-break-after: auto;
  }}

  .page-content {{
    flex: 1;
  }}

  .running-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1.5px solid var(--emerald);
    padding-bottom: 4px;
    margin-bottom: 10px;
    font-size: 7.4pt;
    text-transform: uppercase;
    letter-spacing: 0.13em;
    color: var(--muted);
  }}

  .running-header strong {{
    color: var(--emerald);
    font-weight: 800;
  }}

  .page-footer {{
    margin-top: auto;
    padding-top: 6px;
    border-top: 1px solid var(--line);
    display: flex;
    justify-content: space-between;
    font-size: 7.3pt;
    color: var(--muted);
  }}

  .sec-tag {{
    display: inline-block;
    font-size: 7.2pt;
    font-weight: 800;
    letter-spacing: 0.17em;
    text-transform: uppercase;
    color: var(--emerald);
    background: var(--rose-soft);
    border: 1px solid rgba(252, 142, 172, 0.55);
    padding: 2px 8px;
    border-radius: 999px;
    margin-bottom: 4px;
  }}

  h2.sec-title {{
    font-size: 16.8pt;
    line-height: 1.15;
    margin-bottom: 6px;
    letter-spacing: -0.02em;
  }}

  h3.sub-title {{
    font-size: 10.8pt;
    margin: 9px 0 4px 0;
    color: var(--emerald-dark);
  }}

  p {{
    margin: 0 0 6px 0;
  }}

  .lead {{
    font-size: 9.2pt;
    color: #263B32;
    margin-bottom: 8px;
  }}

  /* Cards & Callouts */
  .card {{
    background: var(--ivory);
    border: 1px solid var(--line);
    border-radius: 9px;
    padding: 9px 11px;
    margin-bottom: 8px;
  }}

  .callout {{
    background: var(--emerald-soft);
    border-left: 4px solid var(--emerald);
    border-radius: 0 8px 8px 0;
    padding: 7.5px 11px;
    margin: 8px 0;
    font-size: 8.4pt;
  }}

  .callout-accent {{
    background: #FFFEE0;
    border-left: 4px solid var(--emerald);
    border-radius: 0 8px 8px 0;
    padding: 8.5px 11px;
    margin: 0;
    font-size: 8.4pt;
  }}

  /* Tables */
  table.data-table {{
    width: 100%;
    border-collapse: collapse;
    margin: 6px 0 8px 0;
    font-size: 8pt;
  }}

  table.data-table th {{
    background: var(--emerald);
    color: #FFFFFF;
    text-align: left;
    padding: 5.5px 7px;
    font-size: 7.1pt;
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }}

  table.data-table td {{
    padding: 5px 7px;
    border-bottom: 1px solid var(--line);
    vertical-align: top;
  }}

  table.data-table tr:nth-child(even) td {{
    background: #FAFBF9;
  }}

  /* KPI Strip */
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    margin: 7px 0;
  }}

  .kpi-box {{
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-top: 3px solid var(--emerald);
    border-radius: 8px;
    padding: 7px 9px;
  }}

  .kpi-box.rose {{
    border-top-color: var(--rose);
  }}

  .kpi-num {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 13.5pt;
    font-weight: 700;
    color: var(--emerald);
    line-height: 1.1;
  }}

  .kpi-lbl {{
    font-size: 7pt;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--muted);
    margin-top: 2px;
    font-weight: 700;
  }}

  /* Figures & Screenshots */
  .fig {{
    border: 1px solid var(--line);
    border-radius: 9px;
    background: #FFFFFF;
    overflow: hidden;
    margin-bottom: 8px;
    page-break-inside: avoid;
  }}

  .fig img {{
    display: block;
    width: 100%;
    height: auto;
    object-fit: contain;
    background: #F6F8F7;
  }}

  .fig-cap {{
    background: var(--ivory);
    border-top: 1px solid var(--line);
    padding: 4.5px 9px;
    font-size: 7.5pt;
    line-height: 1.35;
    color: var(--muted);
  }}

  .fig-cap strong {{
    color: var(--emerald-dark);
  }}

  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }}

  .diagram-wrap {{
    border: 1px solid var(--line);
    border-radius: 10px;
    background: #FFFFFF;
    padding: 8px;
    margin: 6px 0 8px 0;
  }}

  .badge-pass {{
    display: inline-block;
    background: var(--emerald-soft);
    color: var(--emerald-dark);
    font-weight: 800;
    font-size: 7pt;
    padding: 1.5px 6px;
    border-radius: 999px;
    text-transform: uppercase;
  }}

  .challenge-card {{
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-left: 3.5px solid var(--rose);
    border-radius: 8px;
    padding: 6.5px 10px;
    margin-bottom: 6px;
  }}

  .challenge-title {{
    font-weight: 800;
    font-size: 8.4pt;
    color: var(--emerald-dark);
    margin-bottom: 2px;
  }}

  .contrib-card {{
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-left: 4px solid var(--emerald);
    border-radius: 8px;
    padding: 6.5px 10px;
    margin-bottom: 6.5px;
  }}

  .contrib-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 2.5px;
  }}

  .contrib-name {{
    font-family: 'Fraunces', Georgia, serif;
    font-size: 9.6pt;
    font-weight: 700;
    color: var(--emerald-dark);
  }}

  .contrib-role {{
    font-size: 7.1pt;
    font-weight: 700;
    color: var(--emerald);
    background: var(--rose-soft);
    padding: 1.5px 7px;
    border-radius: 999px;
  }}

  ul.clean {{
    margin: 3px 0 6px 15px;
    padding: 0;
  }}
  ul.clean li {{
    margin-bottom: 3px;
  }}
</style>
</head>
<body>

<!-- ==================== PAGE 1: COVER PAGE ==================== -->
<section class="cover">
  <div class="cover-hero">
    <div class="cover-top-row">
      <div class="brand-lockup">
        <div class="brand-icon">
          <svg viewBox="0 0 40 40" width="26" height="26">
            <circle cx="19" cy="18" r="9" fill="none" stroke="white" stroke-width="2.4" />
            <path d="m22 21 8 8" fill="none" stroke="#FC8EAC" stroke-width="2.8" stroke-linecap="round" />
          </svg>
        </div>
        <span class="brand-name">QueueIQ</span>
      </div>
      <span class="course-pill">CSC418 • DevOps for Cloud Computing</span>
    </div>

    <div class="cover-eyebrow">Final Semester Technical Project Report</div>
    <h1 class="cover-title">Cloud-Native Virtual Queue Management &amp; Service Analytics System</h1>
    <p class="cover-subtitle">
      End-to-end containerized campus queue platform engineered with FastAPI, SQLite WAL concurrency, React, Docker, Jenkins CI/CD, Azure Kubernetes (k3s), and Prometheus/Grafana observability.
    </p>
  </div>

  <div class="cover-body">
    <div>
      <div class="cover-section-label">Production Deployment &amp; Repository Metadata</div>
      <div class="meta-grid">
        <div class="meta-box">
          <div class="meta-label">Live Cloud Endpoint</div>
          <div class="meta-val mono" style="font-size:6.6pt;">https://queueiq-app.eastasia.cloudapp.azure.com</div>
        </div>
        <div class="meta-box">
          <div class="meta-label">GitHub Repository</div>
          <div class="meta-val mono">github.com/argentium0/QueueIQ</div>
        </div>
        <div class="meta-box">
          <div class="meta-label">Container Registry</div>
          <div class="meta-val mono">docker.io/argentium0/queueiq-*</div>
        </div>
        <div class="meta-box">
          <div class="meta-label">Cloud Region &amp; Runtime</div>
          <div class="meta-val">Azure East Asia • k3s v1.37.2</div>
        </div>
        <div class="meta-box">
          <div class="meta-label">Course Instructor</div>
          <div class="meta-val">Sr. Ahmed Ali</div>
        </div>
        <div class="meta-box">
          <div class="meta-label">Submission Date</div>
          <div class="meta-val">December 2026</div>
        </div>
      </div>

      <div class="cover-section-label">Project Team Roster (5 Members)</div>
      <table class="roster-table">
        <thead>
          <tr>
            <th>Member Name</th>
            <th>Registration No.</th>
            <th>GitHub Handle</th>
            <th>Primary Engineering Ownership</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Muhammad Abdullah</strong></td>
            <td class="mono">FA23-BCS-051</td>
            <td class="mono">argentium0</td>
            <td>Lead Backend, SQLite Engine, System Architecture &amp; Integration</td>
          </tr>
          <tr>
            <td><strong>Mahnoor Sardar</strong></td>
            <td class="mono">FA23-BCS-054</td>
            <td class="mono">mahnoor-sardar</td>
            <td>Student Portal, Digital Boarding Pass, QR Check-In &amp; UI/UX</td>
          </tr>
          <tr>
            <td><strong>Syed Hanzala Abid</strong></td>
            <td class="mono">FA23-BCS-112</td>
            <td class="mono">ghazi235</td>
            <td>Operator Desk Console, Public Calling Board &amp; Admin Analytics</td>
          </tr>
          <tr>
            <td><strong>Abdul Ahad</strong></td>
            <td class="mono">FA23-BCS-005</td>
            <td class="mono">ksn21471-spec</td>
            <td>DevOps IaC, Docker, Azure VM, k3s, Helm Monitoring &amp; Jenkins CI/CD</td>
          </tr>
          <tr>
            <td><strong>Abdur Rehman Jadoon</strong></td>
            <td class="mono">FA23-BCS-006</td>
            <td class="mono">QA &amp; Docs Lead</td>
            <td>Pytest Concurrency Suite, Locust Load Testing, Security Audit &amp; Report</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="callout-accent">
      <strong>Executive Verification Highlight:</strong> QueueIQ is deployed live on Microsoft Azure Kubernetes (<code>k3s</code>) with 100% automated GitHub-to-Jenkins-to-k3s delivery (Build <code>#5</code> green), real-time Prometheus/Grafana telemetry, zero-PII public displays, and verified load performance of <strong>3,379 requests with 0 failures (19 ms median latency)</strong>.
    </div>
  </div>

  <div class="cover-footer">
    <div><strong>COMSATS University Islamabad, Abbottabad Campus</strong> • Department of Computer Science</div>
    <div class="mono">QueueIQ • CSC418 Final Report</div>
  </div>
</section>

<!-- ==================== PAGE 2: PROJECT DESCRIPTION ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>QueueIQ — Final DevOps Report</strong>
      <span>Section 01 • Project Description &amp; Core Design</span>
    </div>

    <span class="sec-tag">Section 01</span>
    <h2 class="sec-title">Project Description &amp; Functional Architecture</h2>
    <p class="lead">
      <strong>QueueIQ</strong> is a cloud-native virtual queue management and service analytics platform built for high-traffic university service counters such as Document Verification and Fee Submission. It eliminates physical crowding by issuing QR-accessible digital tokens, enforcing strict atomic FIFO counter dispatch, and forecasting queue congestion in real time.
    </p>

    <div class="grid-2">
      <div class="card">
        <h3 class="sub-title" style="margin-top:0;">Problem Addressed</h3>
        <p style="font-size:8.3pt;margin-bottom:0;">
          Physical university service queues create unpredictable wait times, congested hallways, opaque service progress, and uneven desk utilization. Administrators lack live visibility into service durations, drop-off rates, or the exact moment an additional service counter must be opened.
        </p>
      </div>
      <div class="card">
        <h3 class="sub-title" style="margin-top:0;">Proposed &amp; Delivered Solution</h3>
        <p style="font-size:8.3pt;margin-bottom:0;">
          QueueIQ delivers a unified browser platform backed by an atomic REST API and embedded SQLite WAL database. Visitors check in via QR or web, operators dispatch tokens deterministically, lobby displays announce calls without exposing personal data, and administrators receive automated SLA congestion alerts.
        </p>
      </div>
    </div>

    <h3 class="sub-title">Four Specialized Browser Interfaces</h3>
    <table class="data-table">
      <thead>
        <tr>
          <th style="width:22%;">Portal / View</th>
          <th style="width:20%;">Access Model</th>
          <th>Delivered Capabilities</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Student Check-In &amp; Concierge Pass</strong></td>
          <td>Public (Upfront Home)</td>
          <td>Service selection with live waiting depth, unique token issuance (<code>DV-001</code>, <code>FS-001</code>), private unguessable reference persisted in <code>localStorage</code>, live position &amp; ETA polling (2.5s), Web Audio turn alert chime, QR sharing modal, and self-cancellation.</td>
        </tr>
        <tr>
          <td><strong>Public Calling Board</strong></td>
          <td>Public (Upfront + Fullscreen TV)</td>
          <td>High-contrast live calling cards showing only token numbers and target counter names (strictly zero PII), live digital clock, per-service queue depth bars, and one-click Fullscreen TV mode.</td>
        </tr>
        <tr>
          <td><strong>Operator Desk Console</strong></td>
          <td>JWT Role Auth (<code>operator</code>)</td>
          <td>Accessed via top-header Staff Access pill. Desk Open/Close power control, atomic FIFO Call Next Visitor dispatch, live service chronometer stopwatch, Complete Service, and Skip No-Show actions.</td>
        </tr>
        <tr>
          <td><strong>Admin Analytics Dashboard</strong></td>
          <td>JWT Role Auth (<code>admin</code>)</td>
          <td>Real-time throughput KPIs, average wait &amp; handling durations, separate cancellation &amp; skip rates, live counter fleet monitor, hourly peak-arrival chart, and automated additional-counter congestion alerts.</td>
        </tr>
      </tbody>
    </table>

    <h3 class="sub-title">Deterministic Ticket State Machine &amp; SQLite Concurrency Design</h3>
    <p style="font-size:8.5pt;">
      To prevent duplicate ticket assignments or race conditions under concurrent bursts, token allocation and counter claims execute inside short <code>BEGIN IMMEDIATE</code> SQLite transactions with Write-Ahead Logging (<code>PRAGMA journal_mode=WAL</code>), foreign key enforcement, and a bounded 5-second busy timeout. Invalid state transitions and claims from <code>CLOSED</code> or <code>BUSY</code> counters are rejected at the service layer.
    </p>

    <!-- VECTOR SVG 1: TICKET LIFECYCLE STATE MACHINE -->
    <div class="diagram-wrap">
      <svg viewBox="0 0 740 152" width="100%" height="auto" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="arrG" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M0,1 L9,5 L0,9 z" fill="#0A5F38"/>
          </marker>
          <marker id="arrR" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M0,1 L9,5 L0,9 z" fill="#D95D82"/>
          </marker>
        </defs>
        <rect x="0" y="0" width="740" height="152" rx="8" fill="#FAF8F5"/>
        <rect x="18" y="24" width="126" height="44" rx="9" fill="#FFFFFF" stroke="#0A5F38" stroke-width="2"/>
        <text x="81" y="43" text-anchor="middle" font-family="IBM Plex Mono" font-size="11" font-weight="700" fill="#0A5F38">POST /tickets</text>
        <text x="81" y="57" text-anchor="middle" font-family="Hanken Grotesk" font-size="9" fill="#52665D">Student Check-In</text>

        <rect x="192" y="24" width="128" height="44" rx="9" fill="#ECF5F0" stroke="#0A5F38" stroke-width="2"/>
        <text x="256" y="43" text-anchor="middle" font-family="IBM Plex Mono" font-size="12" font-weight="700" fill="#0A5F38">WAITING</text>
        <text x="256" y="57" text-anchor="middle" font-family="Hanken Grotesk" font-size="9" fill="#52665D">FIFO Queue • Position N</text>

        <rect x="376" y="24" width="132" height="44" rx="9" fill="#0A5F38" stroke="#074428" stroke-width="2"/>
        <text x="442" y="43" text-anchor="middle" font-family="IBM Plex Mono" font-size="12" font-weight="700" fill="#FFFF99">CALLED</text>
        <text x="442" y="57" text-anchor="middle" font-family="Hanken Grotesk" font-size="9" fill="#FFFFFF">Counter BUSY • Turn Alert</text>

        <rect x="568" y="24" width="150" height="44" rx="9" fill="#0A5F38" stroke="#074428" stroke-width="2"/>
        <text x="643" y="43" text-anchor="middle" font-family="IBM Plex Mono" font-size="12" font-weight="700" fill="#FFFFFF">COMPLETED</text>
        <text x="643" y="57" text-anchor="middle" font-family="Hanken Grotesk" font-size="9" fill="#FC8EAC">Terminal • Duration Logged</text>

        <rect x="192" y="102" width="128" height="36" rx="8" fill="#FFF1F5" stroke="#FC8EAC" stroke-width="1.8"/>
        <text x="256" y="118" text-anchor="middle" font-family="IBM Plex Mono" font-size="11" font-weight="700" fill="#9E2A4D">CANCELLED</text>
        <text x="256" y="131" text-anchor="middle" font-family="Hanken Grotesk" font-size="8.5" fill="#7A4254">Student Self-Cancel</text>

        <rect x="376" y="102" width="132" height="36" rx="8" fill="#FFFEE0" stroke="#D4B200" stroke-width="1.8"/>
        <text x="442" y="118" text-anchor="middle" font-family="IBM Plex Mono" font-size="11" font-weight="700" fill="#0A5F38">SKIPPED</text>
        <text x="442" y="131" text-anchor="middle" font-family="Hanken Grotesk" font-size="8.5" fill="#52665D">No-Show • Counter OPEN</text>

        <line x1="144" y1="46" x2="188" y2="46" stroke="#0A5F38" stroke-width="2" marker-end="url(#arrG)"/>
        <line x1="320" y1="46" x2="372" y2="46" stroke="#0A5F38" stroke-width="2" marker-end="url(#arrG)"/>
        <text x="346" y="38" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.5" fill="#0A5F38">/next</text>
        <line x1="508" y1="46" x2="564" y2="46" stroke="#0A5F38" stroke-width="2" marker-end="url(#arrG)"/>
        <text x="536" y="38" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.5" fill="#0A5F38">/complete</text>

        <line x1="256" y1="68" x2="256" y2="98" stroke="#D95D82" stroke-width="1.8" stroke-dasharray="4,3" marker-end="url(#arrR)"/>
        <text x="284" y="88" font-family="IBM Plex Mono" font-size="7.5" fill="#9E2A4D">/cancel</text>
        <line x1="442" y1="68" x2="442" y2="98" stroke="#0A5F38" stroke-width="1.8" stroke-dasharray="4,3" marker-end="url(#arrG)"/>
        <text x="466" y="88" font-family="IBM Plex Mono" font-size="7.5" fill="#0A5F38">/skip</text>
      </svg>
      <div style="font-size:7.4pt;color:#52665D;margin-top:3px;text-align:center;">
        <strong>Figure 1.1:</strong> Atomic QueueIQ ticket lifecycle state machine enforced in <code>backend/app/services.py</code> via SQLite <code>BEGIN IMMEDIATE</code> transactions.
      </div>
    </div>

    <div class="callout" style="margin-bottom:0;">
      <strong>Adaptive Capacity Formula:</strong> Estimated clearance time is computed continuously as
      <code>ceil(waiting_tickets / active_counters) × recent_mean_service_duration</code>. When this exceeds the configurable SLA threshold (default <code>30 minutes</code> via ConfigMap), QueueIQ raises an immediate <em>Additional Counter Recommended</em> alert on the Admin Dashboard.
    </div>
  </div>
  <div class="page-footer">
    <span>QueueIQ • CSC418 DevOps for Cloud Computing</span>
    <span class="mono">Page 2 of 10</span>
  </div>
</section>

<!-- ==================== PAGE 3: SYSTEM ARCHITECTURE ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>QueueIQ — Final DevOps Report</strong>
      <span>Section 02 • Cloud-Native System Architecture</span>
    </div>

    <span class="sec-tag">Section 02</span>
    <h2 class="sec-title">Cloud-Native Architecture &amp; Deployment Topology</h2>
    <p class="lead">
      QueueIQ runs on a production Microsoft Azure Ubuntu 22.04 LTS node (<code>queueiq-app.eastasia.cloudapp.azure.com</code> / <code>40.83.89.195</code>, East Asia) orchestrated by lightweight Kubernetes (<code>k3s v1.37.2+k3s1</code>). Traffic routes through Traefik HTTPS Ingress into isolated Kubernetes namespaces (<code>queueiq</code> and <code>monitoring</code>), while Jenkins automates delivery from GitHub and Docker Hub.
    </p>

    <!-- VECTOR SVG 2: SYSTEM ARCHITECTURE TOPOLOGY -->
    <div class="diagram-wrap" style="padding:10px;">
      <svg viewBox="0 0 740 415" width="100%" height="auto" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="arrowDark" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M0,1 L9,5 L0,9 z" fill="#0A5F38"/>
          </marker>
          <marker id="arrowRose" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M0,1 L9,5 L0,9 z" fill="#C94B72"/>
          </marker>
        </defs>

        <rect x="0" y="0" width="740" height="415" rx="10" fill="#FAF8F5"/>

        <!-- TOP ROW -->
        <rect x="18" y="14" width="215" height="58" rx="9" fill="#FFFFFF" stroke="#0A5F38" stroke-width="1.8"/>
        <text x="125" y="34" text-anchor="middle" font-family="Fraunces" font-size="11.2" font-weight="700" fill="#0A5F38">Browser &amp; Mobile Clients</text>
        <text x="125" y="49" text-anchor="middle" font-family="Hanken Grotesk" font-size="8.4" fill="#52665D">Student QR • TV Board • Operator • Admin</text>
        <text x="125" y="63" text-anchor="middle" font-family="IBM Plex Mono" font-size="6.5" fill="#0A5F38">HTTPS :443 → queueiq-app...azure.com</text>

        <rect x="278" y="14" width="198" height="58" rx="9" fill="#FFFFFF" stroke="#FC8EAC" stroke-width="1.8"/>
        <text x="377" y="34" text-anchor="middle" font-family="Fraunces" font-size="11.2" font-weight="700" fill="#0A5F38">GitHub Repository</text>
        <text x="377" y="49" text-anchor="middle" font-family="IBM Plex Mono" font-size="8" fill="#52665D">argentium0/QueueIQ (main)</text>
        <text x="377" y="63" text-anchor="middle" font-family="Hanken Grotesk" font-size="8.1" fill="#C94B72">Webhook Push Trigger → :8080</text>

        <rect x="518" y="14" width="204" height="58" rx="9" fill="#FFFFFF" stroke="#0A5F38" stroke-width="1.8"/>
        <text x="620" y="34" text-anchor="middle" font-family="Fraunces" font-size="11.2" font-weight="700" fill="#0A5F38">Docker Hub Registry</text>
        <text x="620" y="49" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.9" fill="#52665D">argentium0/queueiq-backend</text>
        <text x="620" y="63" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.9" fill="#52665D">argentium0/queueiq-frontend</text>

        <!-- AZURE VM BOUNDARY -->
        <rect x="18" y="96" width="704" height="304" rx="12" fill="#FFFFFF" stroke="#0A5F38" stroke-width="2" stroke-dasharray="6,3"/>
        <rect x="148" y="86" width="320" height="20" rx="10" fill="#0A5F38"/>
        <text x="308" y="99" text-anchor="middle" font-family="IBM Plex Mono" font-size="8.2" font-weight="700" fill="#FFFF99">AZURE VM (eastasia • 40.83.89.195 • NSG 22/80/8080)</text>

        <!-- JENKINS BOX -->
        <rect x="526" y="114" width="182" height="106" rx="9" fill="#FFF1F5" stroke="#FC8EAC" stroke-width="1.8"/>
        <text x="617" y="133" text-anchor="middle" font-family="Fraunces" font-size="11" font-weight="700" fill="#0A5F38">Jenkins LTS (:8080)</text>
        <text x="617" y="148" text-anchor="middle" font-family="Hanken Grotesk" font-size="8.2" fill="#52665D">Declarative Jenkinsfile</text>
        <text x="617" y="162" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.7" fill="#11221B">Pytest • Vite • Docker</text>
        <text x="617" y="176" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.7" fill="#11221B">kubectl set image (SHA)</text>
        <rect x="546" y="187" width="142" height="22" rx="6" fill="#0A5F38"/>
        <text x="617" y="201" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.6" font-weight="700" fill="#FFFF99">Auto-Rollback on Fail</text>

        <!-- K3S CLUSTER BOUNDARY -->
        <rect x="32" y="114" width="478" height="272" rx="10" fill="#FAF8F5" stroke="#0A5F38" stroke-width="1.6"/>
        <text x="122" y="130" font-family="IBM Plex Mono" font-size="8.3" font-weight="700" fill="#0A5F38">k3s Kubernetes Cluster (v1.37.2+k3s1)</text>

        <!-- TRAEFIK INGRESS -->
        <rect x="46" y="140" width="450" height="38" rx="8" fill="#0A5F38"/>
        <text x="271" y="156" text-anchor="middle" font-family="Fraunces" font-size="10.2" font-weight="700" fill="#FFFFFF">Traefik Ingress Controller (Port 80)</text>
        <text x="271" y="170" text-anchor="middle" font-family="IBM Plex Mono" font-size="6.9" fill="#FFFF99">/ → Frontend  |  /services, /tickets, /counters, /auth, /analytics, /metrics → Backend  |  /grafana → Grafana</text>

        <!-- NAMESPACE: QUEUEIQ -->
        <rect x="46" y="192" width="286" height="182" rx="9" fill="#FFFFFF" stroke="#0A5F38" stroke-width="1.4"/>
        <text x="56" y="207" font-family="IBM Plex Mono" font-size="8" font-weight="700" fill="#0A5F38">Namespace: queueiq</text>

        <!-- Frontend Pods -->
        <rect x="56" y="216" width="124" height="66" rx="8" fill="#ECF5F0" stroke="#0A5F38" stroke-width="1.3"/>
        <text x="118" y="233" text-anchor="middle" font-family="Hanken Grotesk" font-size="9" font-weight="800" fill="#0A5F38">Frontend (2 Replicas)</text>
        <text x="118" y="246" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.5" fill="#11221B">Nginx + React SPA</text>
        <text x="118" y="259" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.2" fill="#52665D">ClusterIP :80</text>
        <text x="118" y="272" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.2" fill="#0A5F38">RollingUpdate</text>

        <!-- Backend Pod -->
        <rect x="192" y="216" width="130" height="66" rx="8" fill="#0A5F38" stroke="#074428" stroke-width="1.3"/>
        <text x="257" y="233" text-anchor="middle" font-family="Hanken Grotesk" font-size="9" font-weight="800" fill="#FFFFFF">Backend (1 Replica)</text>
        <text x="257" y="246" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.5" fill="#FFFF99">FastAPI + Uvicorn :8000</text>
        <text x="257" y="259" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.2" fill="#FC8EAC">Non-Root UID 1000</text>
        <text x="257" y="272" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.2" fill="#ECF5F0">Strategy: Recreate</text>

        <!-- ConfigMap + Secret -->
        <rect x="56" y="298" width="124" height="64" rx="8" fill="#FFF1F5" stroke="#FC8EAC" stroke-width="1.3"/>
        <text x="118" y="316" text-anchor="middle" font-family="Hanken Grotesk" font-size="8.6" font-weight="800" fill="#0A5F38">Config &amp; Secrets</text>
        <text x="118" y="330" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.2" fill="#52665D">queueiq-config (CM)</text>
        <text x="118" y="343" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.2" fill="#52665D">queueiq-secrets (JWT)</text>
        <text x="118" y="355" text-anchor="middle" font-family="IBM Plex Mono" font-size="7" fill="#9E2A4D">Injected at Runtime</text>

        <!-- SQLite PVC -->
        <rect x="192" y="298" width="130" height="64" rx="8" fill="#FFFEE0" stroke="#0A5F38" stroke-width="1.5"/>
        <text x="257" y="315" text-anchor="middle" font-family="Hanken Grotesk" font-size="8.8" font-weight="800" fill="#0A5F38">PersistentVolumeClaim</text>
        <text x="257" y="328" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.4" fill="#11221B">queueiq-sqlite-pvc</text>
        <text x="257" y="341" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.2" fill="#52665D">2Gi RWO • local-path</text>
        <text x="257" y="354" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.2" fill="#0A5F38">/data/queueiq.db (WAL)</text>

        <!-- NAMESPACE: MONITORING -->
        <rect x="344" y="192" width="152" height="182" rx="9" fill="#FFFFFF" stroke="#0A5F38" stroke-width="1.4"/>
        <text x="354" y="207" font-family="IBM Plex Mono" font-size="8" font-weight="700" fill="#0A5F38">Namespace: monitoring</text>

        <rect x="354" y="216" width="132" height="68" rx="8" fill="#ECF5F0" stroke="#0A5F38" stroke-width="1.3"/>
        <text x="420" y="234" text-anchor="middle" font-family="Hanken Grotesk" font-size="9" font-weight="800" fill="#0A5F38">Prometheus Server</text>
        <text x="420" y="248" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.3" fill="#52665D">ServiceMonitor (10s)</text>
        <text x="420" y="261" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.3" fill="#11221B">Scrapes /metrics</text>
        <text x="420" y="274" text-anchor="middle" font-family="IBM Plex Mono" font-size="7" fill="#0A5F38">+ node-exporter</text>

        <rect x="354" y="298" width="132" height="64" rx="8" fill="#0A5F38"/>
        <text x="420" y="317" text-anchor="middle" font-family="Hanken Grotesk" font-size="9.2" font-weight="800" fill="#FFFFFF">Grafana 13.3.2</text>
        <text x="420" y="331" text-anchor="middle" font-family="IBM Plex Mono" font-size="7.3" fill="#FFFF99">/grafana Ingress</text>
        <text x="420" y="344" text-anchor="middle" font-family="Hanken Grotesk" font-size="7.4" fill="#FC8EAC">QueueIQ Live Telemetry</text>
        <text x="420" y="355" text-anchor="middle" font-family="Hanken Grotesk" font-size="7.2" fill="#ECF5F0">Auto-Provisioned CM</text>

        <!-- HOST SAFEGUARDS -->
        <rect x="526" y="236" width="182" height="150" rx="9" fill="#FAF8F5" stroke="#0A5F38" stroke-width="1.3"/>
        <text x="617" y="255" text-anchor="middle" font-family="Fraunces" font-size="10.2" font-weight="700" fill="#0A5F38">Host Safeguards</text>
        <text x="538" y="274" font-family="Hanken Grotesk" font-size="8" fill="#11221B">• SSH Key-Only Auth (Port 22)</text>
        <text x="538" y="291" font-family="Hanken Grotesk" font-size="8" fill="#11221B">• 2 GB Swapfile for CI Builds</text>
        <text x="538" y="308" font-family="Hanken Grotesk" font-size="8" fill="#11221B">• Jenkins JVM Capped -Xmx512m</text>
        <text x="538" y="325" font-family="Hanken Grotesk" font-size="8" fill="#11221B">• Prometheus Mem Limit 768Mi</text>
        <text x="538" y="342" font-family="Hanken Grotesk" font-size="8" fill="#11221B">• Local-Path PVC Persistence</text>
        <text x="538" y="359" font-family="Hanken Grotesk" font-size="8" fill="#11221B">• Least-Privilege Linux Users</text>
        <text x="538" y="376" font-family="Hanken Grotesk" font-size="8" fill="#0A5F38" font-weight="700">• 0 Restarts Across All Pods</text>

        <!-- CLEAN NON-OVERLAPPING ARROWS -->
        <line x1="80" y1="72" x2="80" y2="136" stroke="#0A5F38" stroke-width="2" marker-end="url(#arrowDark)"/>
        <path d="M377,72 L377,81 L572,81 L572,110" fill="none" stroke="#C94B72" stroke-width="1.8" marker-end="url(#arrowRose)"/>
        <line x1="615" y1="114" x2="615" y2="76" stroke="#0A5F38" stroke-width="1.8" marker-end="url(#arrowDark)"/>
        <line x1="650" y1="72" x2="650" y2="110" stroke="#0A5F38" stroke-width="1.5" stroke-dasharray="3,2" marker-end="url(#arrowDark)"/>
        <line x1="526" y1="160" x2="500" y2="160" stroke="#C94B72" stroke-width="1.8" marker-end="url(#arrowRose)"/>

        <!-- Internal K8s arrows -->
        <line x1="118" y1="178" x2="118" y2="212" stroke="#0A5F38" stroke-width="1.7" marker-end="url(#arrowDark)"/>
        <line x1="257" y1="178" x2="257" y2="212" stroke="#0A5F38" stroke-width="1.7" marker-end="url(#arrowDark)"/>
        <line x1="257" y1="282" x2="257" y2="294" stroke="#0A5F38" stroke-width="1.7" marker-end="url(#arrowDark)"/>
        <line x1="180" y1="322" x2="192" y2="262" stroke="#C94B72" stroke-width="1.3" stroke-dasharray="3,2"/>
        <line x1="354" y1="248" x2="326" y2="248" stroke="#0A5F38" stroke-width="1.7" marker-end="url(#arrowDark)"/>
        <line x1="420" y1="298" x2="420" y2="288" stroke="#0A5F38" stroke-width="1.7" marker-end="url(#arrowDark)"/>
      </svg>
      <div style="font-size:7.5pt;color:#52665D;margin-top:4px;text-align:center;">
        <strong>Figure 2.1:</strong> QueueIQ end-to-end production deployment topology on Microsoft Azure, k3s Kubernetes, Jenkins CI/CD, and Prometheus/Grafana observability.
      </div>
    </div>

    <h3 class="sub-title">Key Architectural Decisions &amp; Trade-Offs</h3>
    <div class="grid-2">
      <div class="card">
        <strong style="color:#0A5F38;">1. Single Backend Replica + Recreate Strategy</strong>
        <p style="font-size:8.3pt;margin-top:4px;margin-bottom:0;">
          Because SQLite uses file-level locking with WAL sidecar files (<code>-wal</code>, <code>-shm</code>), mounting the database onto two simultaneous pods would risk write corruption. We intentionally pin <code>replicas: 1</code> with <code>strategy.type: Recreate</code> and mount the entire <code>/data</code> directory to a <code>local-path</code> RWO PVC so old writers terminate cleanly before new pods start.
        </p>
      </div>
      <div class="card">
        <strong style="color:#0A5F38;">2. Decoupled Stateless Frontend Replicas (2×)</strong>
        <p style="font-size:8.3pt;margin-top:4px;margin-bottom:0;">
          The React SPA is compiled into static assets served by Nginx across <code>2</code> independent replicas with zero database coupling. This supports zero-downtime <code>RollingUpdate</code> deployments and instant browser rendering while Traefik Ingress cleanly separates static UI paths from backend REST routes.
        </p>
      </div>
    </div>
  </div>
  <div class="page-footer">
    <span>QueueIQ • CSC418 DevOps for Cloud Computing</span>
    <span class="mono">Page 3 of 10</span>
  </div>
</section>

<!-- ==================== PAGE 4: TOOLS USED AND WHY ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>QueueIQ — Final DevOps Report</strong>
      <span>Section 03 • Tools Used &amp; Engineering Justification</span>
    </div>

    <span class="sec-tag">Section 03</span>
    <h2 class="sec-title">Technology Stack — Tools Used &amp; Why</h2>
    <p class="lead">
      Every tool in the QueueIQ stack was selected deliberately to balance production realism, low resource footprint on a student Azure subscription (2 vCPU / 4 GB RAM), and strict adherence to modern Cloud-Native DevOps standards.
    </p>

    <table class="data-table">
      <thead>
        <tr>
          <th style="width:16%;">DevOps Layer</th>
          <th style="width:23%;">Tool / Technology</th>
          <th>Why Chosen &amp; Role in QueueIQ</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Frontend UI</strong></td>
          <td>React 18, Vite 6, Tailwind CSS, Lucide, QRCodeSVG</td>
          <td>Fast HMR development and tiny production bundles (~248 KB JS / 42 KB CSS). Custom editorial design tokens (<code>#FC8EAC</code>, <code>#0A5F38</code>, <code>#FFFF99</code>) with zero heavy UI frameworks, enabling instant kiosk check-in and smooth CSS motion on mobile phones.</td>
        </tr>
        <tr>
          <td><strong>Backend API</strong></td>
          <td>Python 3.11, FastAPI, Uvicorn, Pydantic v2</td>
          <td>High-throughput ASGI server with strict automatic request validation, auto-generated OpenAPI Swagger docs (<code>/docs</code>), native JWT/bcrypt RBAC auth, and clean Prometheus instrumentation middleware.</td>
        </tr>
        <tr>
          <td><strong>Database</strong></td>
          <td>SQLite 3 (WAL Mode + <code>BEGIN IMMEDIATE</code>)</td>
          <td>Eliminates the memory overhead of a separate database container while guaranteeing ACID durability, foreign keys, UTC timestamps, and zero duplicate ticket claims under concurrent writes. Persisted on a 2 GiB Kubernetes PVC.</td>
        </tr>
        <tr>
          <td><strong>Containerization</strong></td>
          <td>Docker, Docker Compose, Docker Hub</td>
          <td>Reproducible parity from local developer machines to Azure cloud. Separate lean Dockerfiles (<code>python:3.11-slim-bullseye</code> non-root UID 1000 for backend; Ubuntu/Nginx static container for frontend), strict <code>.dockerignore</code>, and immutable commit-SHA image publishing.</td>
        </tr>
        <tr>
          <td><strong>Cloud &amp; IaC</strong></td>
          <td>Microsoft Azure VM (Ubuntu 22.04), Azure CLI Bash Scripts</td>
          <td>Repeatable one-command provisioning (<code>infra/azure_setup.sh</code>) creating Resource Group, Network Security Group (ports 22/80/443/8080), SSH-key auth, and automatic multi-SKU fallback across student-allowed regions (<code>eastasia</code>).</td>
        </tr>
        <tr>
          <td><strong>Orchestration</strong></td>
          <td>Kubernetes (<code>k3s v1.37.2</code>) &amp; Traefik Ingress</td>
          <td>CNCF-certified lightweight Kubernetes consuming &lt;500 MB RAM, shipping out-of-the-box with Traefik Ingress and Rancher <code>local-path</code> storage provisioner for self-healing pods, rolling updates, rollbacks, and persistent SQLite volumes.</td>
        </tr>
        <tr>
          <td><strong>CI/CD Pipeline</strong></td>
          <td>GitHub + Webhooks + Jenkins LTS (Declarative <code>Jenkinsfile</code>)</td>
          <td>Industry-standard automated delivery pipeline. GitHub push webhooks automatically trigger checkout, Pytest quality gate, Vite build, Docker SHA build &amp; push, Kubernetes rollout, live smoke tests, and automated rollback on failure.</td>
        </tr>
        <tr>
          <td><strong>Observability</strong></td>
          <td>Helm 3, <code>kube-prometheus-stack</code>, Prometheus, Grafana 13.3</td>
          <td>Declarative Helm deployment with Kubernetes <code>ServiceMonitor</code> auto-scraping FastAPI <code>/metrics</code> every 10 seconds, feeding an auto-provisioned QueueIQ Grafana dashboard exposed via Traefik at <code>/grafana</code>.</td>
        </tr>
        <tr>
          <td><strong>Automated QA</strong></td>
          <td>Pytest, FastAPI TestClient, Locust</td>
          <td>Pytest validates FIFO order, RBAC auth, cancellation, and 10-thread concurrency against isolated temporary SQLite databases on every CI run. Locust simulates realistic concurrent student joins, status polling, and lobby traffic.</td>
        </tr>
        <tr>
          <td><strong>Security</strong></td>
          <td>Linux UID 1000, K8s <code>securityContext</code>, Secrets, SSH Keys</td>
          <td>Defense-in-depth: non-root containers with <code>allowPrivilegeEscalation: false</code>, bcrypt password hashing, JWT tokens, runtime K8s Secret injection for <code>SECRET_KEY</code>, SSH key-only VM access, and zero credentials in Git.</td>
        </tr>
      </tbody>
    </table>

    <div class="callout">
      <strong>Reproducible Infrastructure as Code:</strong> Every infrastructure component—Azure VM &amp; NSG (<code>infra/azure_setup.sh</code>), k3s bootstrap &amp; manifests (<code>infra/deploy_app.sh</code>, <code>k8s/*.yaml</code>), Helm monitoring stack + Grafana dashboard (<code>infra/helm_monitoring.sh</code>), and Jenkins CI server (<code>infra/jenkins_install.sh</code>)—is version-controlled in Git for single-command disaster recovery.
    </div>
  </div>
  <div class="page-footer">
    <span>QueueIQ • CSC418 DevOps for Cloud Computing</span>
    <span class="mono">Page 4 of 10</span>
  </div>
</section>

<!-- ==================== PAGE 5: CI/CD PIPELINE & SECURITY ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>QueueIQ — Final DevOps Report</strong>
      <span>Section 04 • CI/CD Pipeline &amp; Security Controls</span>
    </div>

    <span class="sec-tag">Section 04</span>
    <h2 class="sec-title">Automated CI/CD Pipeline Description &amp; Security</h2>
    <p class="lead">
      QueueIQ implements a fully automated <strong>7-stage declarative Jenkins pipeline</strong> (<code>Jenkinsfile</code>) triggered directly by a GitHub push webhook. No developer manually builds images or runs <code>kubectl</code> for production updates—every commit to <code>main</code> passes strict automated quality gates before touching Kubernetes.
    </p>

    <!-- VECTOR SVG 3: 7-STAGE CI/CD PIPELINE -->
    <div class="diagram-wrap" style="padding:8px;">
      <svg viewBox="0 0 740 192" width="100%" height="auto" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="pArr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
            <path d="M0,1 L9,5 L0,9 z" fill="#0A5F38"/>
          </marker>
          <marker id="pArrR" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
            <path d="M0,1 L9,5 L0,9 z" fill="#C94B72"/>
          </marker>
        </defs>
        <rect x="0" y="0" width="740" height="192" rx="8" fill="#FAF8F5"/>

        <rect x="14" y="16" width="154" height="56" rx="8" fill="#FFFFFF" stroke="#0A5F38" stroke-width="1.6"/>
        <text x="24" y="31" font-family="IBM Plex Mono" font-size="7.4" font-weight="700" fill="#C94B72">STAGE 01</text>
        <text x="24" y="46" font-family="Hanken Grotesk" font-size="9.4" font-weight="800" fill="#0A5F38">GitHub Checkout</text>
        <text x="24" y="60" font-family="IBM Plex Mono" font-size="7.2" fill="#52665D">Webhook Push → SHA</text>

        <rect x="196" y="16" width="154" height="56" rx="8" fill="#ECF5F0" stroke="#0A5F38" stroke-width="1.8"/>
        <text x="206" y="31" font-family="IBM Plex Mono" font-size="7.4" font-weight="700" fill="#C94B72">STAGE 02 • GATE</text>
        <text x="206" y="46" font-family="Hanken Grotesk" font-size="9.4" font-weight="800" fill="#0A5F38">Pytest Suite</text>
        <text x="206" y="60" font-family="IBM Plex Mono" font-size="7.2" fill="#52665D">Isolated Temp SQLite</text>

        <rect x="378" y="16" width="154" height="56" rx="8" fill="#FFFFFF" stroke="#0A5F38" stroke-width="1.6"/>
        <text x="388" y="31" font-family="IBM Plex Mono" font-size="7.4" font-weight="700" fill="#C94B72">STAGE 03</text>
        <text x="388" y="46" font-family="Hanken Grotesk" font-size="9.4" font-weight="800" fill="#0A5F38">Frontend Build</text>
        <text x="388" y="60" font-family="IBM Plex Mono" font-size="7.2" fill="#52665D">npm ci &amp;&amp; vite build</text>

        <rect x="560" y="16" width="164" height="56" rx="8" fill="#FFFFFF" stroke="#0A5F38" stroke-width="1.6"/>
        <text x="570" y="31" font-family="IBM Plex Mono" font-size="7.4" font-weight="700" fill="#C94B72">STAGE 04</text>
        <text x="570" y="46" font-family="Hanken Grotesk" font-size="9.4" font-weight="800" fill="#0A5F38">Docker Build</text>
        <text x="570" y="60" font-family="IBM Plex Mono" font-size="7.2" fill="#52665D">Tag :&lt;sha&gt; &amp; :latest</text>

        <line x1="168" y1="44" x2="192" y2="44" stroke="#0A5F38" stroke-width="1.8" marker-end="url(#pArr)"/>
        <line x1="350" y1="44" x2="374" y2="44" stroke="#0A5F38" stroke-width="1.8" marker-end="url(#pArr)"/>
        <line x1="532" y1="44" x2="556" y2="44" stroke="#0A5F38" stroke-width="1.8" marker-end="url(#pArr)"/>
        <path d="M642,72 L642,112" fill="none" stroke="#0A5F38" stroke-width="1.8" marker-end="url(#pArr)"/>

        <rect x="560" y="116" width="164" height="58" rx="8" fill="#FFFFFF" stroke="#0A5F38" stroke-width="1.6"/>
        <text x="570" y="131" font-family="IBM Plex Mono" font-size="7.4" font-weight="700" fill="#C94B72">STAGE 05</text>
        <text x="570" y="146" font-family="Hanken Grotesk" font-size="9.4" font-weight="800" fill="#0A5F38">Docker Hub Push</text>
        <text x="570" y="160" font-family="IBM Plex Mono" font-size="7.1" fill="#52665D">PAT Auth via Jenkins Creds</text>

        <rect x="378" y="116" width="154" height="58" rx="8" fill="#0A5F38"/>
        <text x="388" y="131" font-family="IBM Plex Mono" font-size="7.4" font-weight="700" fill="#FFFF99">STAGE 06</text>
        <text x="388" y="146" font-family="Hanken Grotesk" font-size="9.4" font-weight="800" fill="#FFFFFF">Deploy to k3s</text>
        <text x="388" y="160" font-family="IBM Plex Mono" font-size="7.1" fill="#FC8EAC">kubectl set image + rollout</text>

        <rect x="196" y="116" width="154" height="58" rx="8" fill="#0A5F38"/>
        <text x="206" y="131" font-family="IBM Plex Mono" font-size="7.4" font-weight="700" fill="#FFFF99">STAGE 07 • VERIFY</text>
        <text x="206" y="146" font-family="Hanken Grotesk" font-size="9.4" font-weight="800" fill="#FFFFFF">Live Smoke Test</text>
        <text x="206" y="160" font-family="IBM Plex Mono" font-size="7.1" fill="#ECF5F0">curl /services &amp; /metrics</text>

        <rect x="14" y="116" width="154" height="58" rx="8" fill="#FFF1F5" stroke="#FC8EAC" stroke-width="1.8"/>
        <text x="24" y="131" font-family="IBM Plex Mono" font-size="7.4" font-weight="700" fill="#9E2A4D">POST-FAILURE GUARD</text>
        <text x="24" y="146" font-family="Hanken Grotesk" font-size="9.4" font-weight="800" fill="#9E2A4D">Auto Rollback</text>
        <text x="24" y="160" font-family="IBM Plex Mono" font-size="7.1" fill="#7A4254">kubectl rollout undo</text>

        <line x1="560" y1="145" x2="536" y2="145" stroke="#0A5F38" stroke-width="1.8" marker-end="url(#pArr)"/>
        <line x1="378" y1="145" x2="354" y2="145" stroke="#0A5F38" stroke-width="1.8" marker-end="url(#pArr)"/>
        <line x1="196" y1="145" x2="172" y2="145" stroke="#C94B72" stroke-width="1.8" stroke-dasharray="4,3" marker-end="url(#pArrR)"/>
        <text x="184" y="137" text-anchor="middle" font-family="IBM Plex Mono" font-size="6.8" fill="#9E2A4D">Fail</text>
      </svg>
      <div style="font-size:7.4pt;color:#52665D;margin-top:3px;text-align:center;">
        <strong>Figure 4.1:</strong> Declarative 7-stage Jenkins CI/CD delivery pipeline with quality gating, immutable SHA tagging, and automated Kubernetes rollback.
      </div>
    </div>

    <h3 class="sub-title">Pipeline Stage Walkthrough</h3>
    <ul class="clean" style="font-size:8.35pt;">
      <li><strong>Stage 1 — Checkout:</strong> GitHub push webhook hits <code>http://40.83.89.195:8080/github-webhook/</code>; Jenkins checks out <code>origin/main</code> and extracts the 7-character Git commit SHA (<code>IMAGE_TAG</code>).</li>
      <li><strong>Stage 2 — Automated Quality Gate (Pytest):</strong> Creates an isolated Python virtual environment and runs <code>pytest tests -v</code> against a temporary file-backed SQLite DB. Any failing test immediately aborts the pipeline before containerization.</li>
      <li><strong>Stage 3 — Frontend Build:</strong> Executes <code>npm ci &amp;&amp; npm run build</code> inside <code>frontend/</code>, ensuring deterministic lockfile installs and fresh Vite production bundles in <code>frontend/dist</code>.</li>
      <li><strong>Stage 4 &amp; 5 — Container Build &amp; Registry Push:</strong> Builds both backend and frontend images tagged with <code>:&lt;commit-sha&gt;</code> and <code>:latest</code>, authenticates using Jenkins-masked Docker Hub Personal Access Token credentials (<code>dockerhub-credentials</code>), and pushes to Docker Hub.</li>
      <li><strong>Stage 6 &amp; 7 — Kubernetes Deployment, Smoke Test &amp; Rollback:</strong> Uses Jenkins secret-file kubeconfig (<code>k8s-kubeconfig</code>) to apply manifests, pins deployments via <code>kubectl set image</code>, waits for <code>kubectl rollout status</code>, and executes <code>curl --fail</code> smoke tests against <code>/services</code> and <code>/metrics</code>. Any failure triggers <code>post {{ failure }}</code> running <code>kubectl rollout undo</code> automatically.</li>
    </ul>

    <h3 class="sub-title">Security &amp; Privacy Controls Matrix</h3>
    <table class="data-table">
      <thead>
        <tr>
          <th style="width:23%;">Security Domain</th>
          <th style="width:37%;">Implemented Control</th>
          <th>Verification / Evidence</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Least-Privilege Runtime</strong></td>
          <td>Dedicated Linux user <code>appuser</code> (UID/GID 1000) + K8s <code>securityContext</code></td>
          <td><code>runAsNonRoot: true</code>, <code>allowPrivilegeEscalation: false</code> in <code>k8s/backend-deployment.yaml</code></td>
        </tr>
        <tr>
          <td><strong>Secrets Hygiene</strong></td>
          <td>Zero secrets/tokens/DBs in Git; K8s Secrets + Jenkins Credentials Store</td>
          <td><code>.gitignore</code> blocks <code>.env</code>, <code>k3s.yaml</code>, <code>*.db</code>, <code>secret.yaml</code>; JWT key injected via <code>queueiq-secrets</code></td>
        </tr>
        <tr>
          <td><strong>Cloud Perimeter &amp; SSH</strong></td>
          <td>RSA public-key SSH auth only; Azure NSG whitelisting</td>
          <td>Only ports 22, 80, 443, and 8080 exposed; password SSH disabled via <code>--generate-ssh-keys</code></td>
        </tr>
        <tr>
          <td><strong>Data Privacy (Zero PII)</strong></td>
          <td>Anonymized token display; hashed private references &amp; bcrypt staff passwords</td>
          <td><code>/display</code> and Prometheus <code>/metrics</code> expose zero student identifiers or ticket IDs</td>
        </tr>
      </tbody>
    </table>
  </div>
  <div class="page-footer">
    <span>QueueIQ • CSC418 DevOps for Cloud Computing</span>
    <span class="mono">Page 5 of 10</span>
  </div>
</section>

<!-- ==================== PAGE 6: LIVE APPLICATION SCREENSHOTS ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>QueueIQ — Final DevOps Report</strong>
      <span>Section 05 • Live Production Application Screenshots</span>
    </div>

    <span class="sec-tag">Section 05</span>
    <h2 class="sec-title">Live Production Web Application Showcase</h2>
    <p class="lead">
      Screenshots captured directly from the live Azure Kubernetes deployment (<code>https://queueiq-app.eastasia.cloudapp.azure.com</code>) following automated Jenkins Build <code>#5</code> rollout of our boutique editorial interface.
    </p>

    <div class="fig">
      <img src="{imgs['student_board']}" alt="Student Concierge Pass and Live Public Calling Board" style="max-height:66mm;" />
      <div class="fig-cap">
        <strong>Figure 5.1 — Public Landing (Student Digital Concierge Pass + Live Calling Board):</strong> Uncluttered upfront layout pairing the student check-in / digital pass (<code>DV-003</code>) with real-time zero-PII calling cards (<code>DV-004</code>, <code>FS-001</code>) and top-right <em>Staff Access</em> pills.
      </div>
    </div>

    <div class="fig">
      <img src="{imgs['operator_desk']}" alt="Authenticated Operator Desk Console" style="max-height:61mm;" />
      <div class="fig-cap">
        <strong>Figure 5.2 — Operator Desk Console (<code>/#operator</code>):</strong> Authenticated staff workspace showing Desk Status (<code>BUSY</code>), live service timer (<code>00:05</code>), campus waiting count, active token spotlight (<code>DV-006</code>), and Complete/Skip controls.
      </div>
    </div>

    <div class="fig" style="margin-bottom:0;">
      <img src="{imgs['admin_analytics']}" alt="Executive Admin Operations and Capacity Overview" style="max-height:68mm;" />
      <div class="fig-cap">
        <strong>Figure 5.3 — Executive Admin Operations &amp; Capacity Dashboard (<code>/#admin</code>):</strong> Live SLA utilization banner (30-min target), visitor throughput KPIs, average wait &amp; handling timings, Live Counter Fleet status, cancellation/skip outcome bars, and hourly peak arrivals chart.
      </div>
    </div>
  </div>
  <div class="page-footer">
    <span>QueueIQ • CSC418 DevOps for Cloud Computing</span>
    <span class="mono">Page 6 of 10</span>
  </div>
</section>

<!-- ==================== PAGE 7: INFRASTRUCTURE, CI/CD & MONITORING SCREENSHOTS ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>QueueIQ — Final DevOps Report</strong>
      <span>Section 06 • CI/CD, Kubernetes &amp; Observability Evidence</span>
    </div>

    <span class="sec-tag">Section 06</span>
    <h2 class="sec-title">DevOps Infrastructure, CI/CD &amp; Telemetry Evidence</h2>
    <p class="lead">
      End-to-end operational proof from our live Azure VM, k3s cluster, Jenkins automation server, Docker Hub registry, and Prometheus/Grafana observability stack.
    </p>

    <div class="grid-2">
      <div class="fig">
        <img src="{imgs['jenkins']}" alt="Jenkins Build #5 Green Triggered by GitHub Push" style="max-height:52mm;" />
        <div class="fig-cap">
          <strong>Figure 6.1 — Jenkins CI/CD Build #5 (Green):</strong> Auto-triggered by GitHub push webhook (<code>61f2773</code>), running tests, building images, pushing to Docker Hub, and deploying to k3s.
        </div>
      </div>
      <div class="fig">
        <img src="{imgs['dockerhub']}" alt="Docker Hub Repositories argentium0" style="max-height:52mm;" />
        <div class="fig-cap">
          <strong>Figure 6.2 — Docker Hub Registry:</strong> Published public repositories <code>argentium0/queueiq-frontend</code> (303 pulls) and <code>argentium0/queueiq-backend</code> (144 pulls).
        </div>
      </div>
    </div>

    <div class="fig">
      <img src="{imgs['k8s_cluster']}" alt="Kubernetes k3s Pods Services Ingress PVC and Monitoring" style="max-height:56mm;" />
      <div class="fig-cap">
        <strong>Figure 6.3 — Azure k3s Cluster State:</strong> All <code>queueiq</code> workloads (1 backend pod + 2 frontend replicas), ClusterIP services, Traefik Ingress, bound <code>2Gi local-path</code> SQLite PVC, and all 5 Prometheus/Grafana monitoring pods running with <strong>0 restarts</strong>.
      </div>
    </div>

    <div class="fig" style="margin-bottom:0;">
      <img src="{imgs['grafana']}" alt="Grafana QueueIQ Live Service and Telemetry Overview" style="max-height:66mm;" />
      <div class="fig-cap">
        <strong>Figure 6.4 — Grafana Live Telemetry Dashboard (<code>/grafana/d/queueiq-live-ops</code>):</strong> Live Prometheus scrapes displaying Active Open Counters (<code>3</code>), Waiting Tickets (<code>1</code>), Completed Tickets (<code>2</code>), HTTP Request Rate spikes (<code>1.5 req/s</code>), p95 latency (<code>9.6 ms</code>), and Backend Memory (<code>~86 MB</code>).
      </div>
    </div>
  </div>
  <div class="page-footer">
    <span>QueueIQ • CSC418 DevOps for Cloud Computing</span>
    <span class="mono">Page 7 of 10</span>
  </div>
</section>

<!-- ==================== PAGE 8: TESTING & LOCUST LOAD RESULTS ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>QueueIQ — Final DevOps Report</strong>
      <span>Section 07 • Automated Testing &amp; Load Verification</span>
    </div>

    <span class="sec-tag">Section 07</span>
    <h2 class="sec-title">Automated Testing &amp; Locust Load Benchmark</h2>
    <p class="lead">
      Quality assurance pairs deterministic Pytest unit/concurrency validation on every CI commit with bounded multi-user Locust stress testing to verify SQLite WAL throughput and latency under concurrent load.
    </p>

    <h3 class="sub-title">Automated Pytest Quality Gate (<code>tests/test_queue_flow.py</code>)</h3>
    <table class="data-table">
      <thead>
        <tr>
          <th style="width:32%;">Test Function</th>
          <th>Validated Behavior &amp; Invariant</th>
          <th style="width:11%;">Result</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td class="mono">test_health_and_ready</td>
          <td>Verifies <code>/health</code> liveness, <code>/ready</code> SQLite connectivity, and <code>/metrics</code> Prometheus export.</td>
          <td><span class="badge-pass">PASS</span></td>
        </tr>
        <tr>
          <td class="mono">test_auth_login</td>
          <td>Validates operator JWT login issuance (200) and rejects invalid credentials (401).</td>
          <td><span class="badge-pass">PASS</span></td>
        </tr>
        <tr>
          <td class="mono">test_ticket_lifecycle_fifo</td>
          <td>Full FIFO lifecycle: counter open → multi-ticket join → sequential claim → complete &amp; skip.</td>
          <td><span class="badge-pass">PASS</span></td>
        </tr>
        <tr>
          <td class="mono">test_ticket_cancellation</td>
          <td>Verifies student self-cancellation via private reference and terminal status persistence.</td>
          <td><span class="badge-pass">PASS</span></td>
        </tr>
        <tr>
          <td class="mono">test_concurrency_joins_and_calls</td>
          <td>Spawns 10 concurrent threads executing simultaneous joins; asserts 10/10 strictly unique tokens.</td>
          <td><span class="badge-pass">PASS</span></td>
        </tr>
        <tr>
          <td class="mono">test_analytics_and_congestion_alert</td>
          <td>Verifies admin JWT analytics aggregation and adaptive congestion threshold evaluation.</td>
          <td><span class="badge-pass">PASS</span></td>
        </tr>
      </tbody>
    </table>

    <h3 class="sub-title">Measured Locust Load Test Results (<code>tests/locustfile.py</code>)</h3>
    <div class="kpi-grid">
      <div class="kpi-box">
        <div class="kpi-num">3,379</div>
        <div class="kpi-lbl">Total Requests</div>
      </div>
      <div class="kpi-box rose">
        <div class="kpi-num">0 (0.0%)</div>
        <div class="kpi-lbl">Failure Rate</div>
      </div>
      <div class="kpi-box">
        <div class="kpi-num">19 ms</div>
        <div class="kpi-lbl">Median (p50)</div>
      </div>
      <div class="kpi-box rose">
        <div class="kpi-num">56 ms</div>
        <div class="kpi-lbl">95th Pct (p95)</div>
      </div>
    </div>

    <table class="data-table">
      <thead>
        <tr>
          <th>Endpoint / Workload</th>
          <th>Requests</th>
          <th>Failures</th>
          <th>Median (p50)</th>
          <th>Avg (ms)</th>
          <th>p95 (ms)</th>
          <th>Throughput</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td class="mono">GET /display (Lobby Polling)</td>
          <td class="mono">2,057</td>
          <td class="mono">0</td>
          <td class="mono">17 ms</td>
          <td class="mono">23.9 ms</td>
          <td class="mono">44 ms</td>
          <td class="mono">10.98 req/s</td>
        </tr>
        <tr>
          <td class="mono">POST /tickets (SQLite Write)</td>
          <td class="mono">73</td>
          <td class="mono">0</td>
          <td class="mono">70 ms</td>
          <td class="mono">73.1 ms</td>
          <td class="mono">110 ms</td>
          <td class="mono">0.39 req/s</td>
        </tr>
        <tr>
          <td class="mono">GET/POST /tickets/{{ref}} &amp; /cancel</td>
          <td class="mono">1,249</td>
          <td class="mono">0</td>
          <td class="mono">19–55 ms</td>
          <td class="mono">26.4 ms</td>
          <td class="mono">56–87 ms</td>
          <td class="mono">6.67 req/s</td>
        </tr>
        <tr style="font-weight:700;background:#ECF5F0;">
          <td>Aggregated Total</td>
          <td class="mono">3,379</td>
          <td class="mono">0 (0.00%)</td>
          <td class="mono">19 ms</td>
          <td class="mono">26.1 ms</td>
          <td class="mono">56 ms</td>
          <td class="mono">18.04 req/s</td>
        </tr>
      </tbody>
    </table>

    <div class="fig" style="margin-bottom:0;">
      <img src="{imgs['locust_charts']}" alt="Locust Throughput, Response Times and Active Users Charts" style="max-height:66mm;" />
      <div class="fig-cap">
        <strong>Figure 7.1 — Locust Load Test Telemetry Suite:</strong> Live Requests/sec (18.04 req/s, flat 0.0 failures/s), Response Time Percentiles (19 ms median / 56 ms p95), and Concurrent Simulated Users ramp-up proving zero SQLite lock contention under burst traffic.
      </div>
    </div>
  </div>
  <div class="page-footer">
    <span>QueueIQ • CSC418 DevOps for Cloud Computing</span>
    <span class="mono">Page 8 of 10</span>
  </div>
</section>

<!-- ==================== PAGE 9: CHALLENGES & LESSONS LEARNED ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>QueueIQ — Final DevOps Report</strong>
      <span>Section 08 • Engineering Challenges &amp; Lessons Learned</span>
    </div>

    <span class="sec-tag">Section 08</span>
    <h2 class="sec-title">Engineering Challenges &amp; Lessons Learned</h2>
    <p class="lead">
      Building and deploying a full cloud-native system end-to-end surfaced genuine infrastructure, container, networking, and resource-budget challenges. Below are the exact production issues encountered and how the team diagnosed and resolved them.
    </p>

    <h3 class="sub-title">Key Production Challenges &amp; Resolutions</h3>

    <div class="challenge-card">
      <div class="challenge-title">1. Host Disk Exhaustion &amp; Corrupted Zero-Byte Docker Layer (<code>exec format error</code>)</div>
      <p style="font-size:8.1pt;margin:0;">
        <strong>Root Cause:</strong> The local Windows <code>C:</code> drive dropped to 60 MB free space during early Docker builds, causing WSL2 virtual disk I/O errors and silently truncating <code>/usr/bin/python3.10</code> inside a cached image layer to 0 bytes (producing exit code 255 <code>exec format error</code>).<br/>
        <strong>Resolution:</strong> Relocated Docker Desktop&apos;s 2.9 GB <code>docker_data.vhdx</code> to <code>D:\\DockerWSL\\disk</code> via an NTFS Directory Junction, migrated the backend base image to <code>python:3.11-slim-bullseye</code> with numeric non-root UID <code>1000:1000</code>, and added a strict <code>.dockerignore</code> cutting build context from 37.5 MB to &lt;1 KB.
      </p>
    </div>

    <div class="challenge-card">
      <div class="challenge-title">2. Azure Student Subscription Region Policy &amp; VM SKU Capacity Restrictions</div>
      <p style="font-size:8.1pt;margin:0;">
        <strong>Root Cause:</strong> Provisioning initially failed with <code>RequestDisallowedByAzure</code> in <code>eastus</code> due to subscription location policies, followed by <code>SkuNotAvailable</code> for <code>Standard_B2s</code> in <code>uaenorth</code>.<br/>
        <strong>Resolution:</strong> Queried allowed subscription locations via <code>az policy assignment list</code> and hardened <code>infra/azure_setup.sh</code> to target <code>eastasia</code> with an automated multi-SKU fallback loop across candidate VM sizes.
      </p>
    </div>

    <div class="challenge-card">
      <div class="challenge-title">3. Cloud API <code>NetworkError</code> &amp; Nginx Upstream CrashLoop in Kubernetes</div>
      <p style="font-size:8.1pt;margin:0;">
        <strong>Root Cause:</strong> The initial frontend defaulted <code>API_BASE</code> to <code>http://localhost:8000</code>, failing in remote browsers; subsequently adding a Docker-Compose <code>proxy_pass http://backend:8000</code> rule caused Nginx to fail DNS startup inside k3s where Traefik handles routing.<br/>
        <strong>Resolution:</strong> Refactored <code>frontend/src/api.js</code> to use relative paths (<code>''</code>), stripped the Compose-only upstream block from <code>frontend/nginx.conf</code>, verified <code>nginx -t</code> cleanly, and rolled out immutable tag <code>v1.0.2</code>.
      </p>
    </div>

    <div class="challenge-card">
      <div class="challenge-title">4. Co-Locating k3s, Prometheus, Grafana &amp; Jenkins on a 4 GB RAM Azure Node</div>
      <p style="font-size:8.1pt;margin:0;">
        <strong>Root Cause:</strong> Running Kubernetes, kube-prometheus-stack, Jenkins JVM, npm Vite builds, and Docker builds concurrently risks OOM killer intervention on 4 GB RAM.<br/>
        <strong>Resolution:</strong> Automated a 2 GB host swapfile, capped Jenkins JVM heap to <code>-Xms256m -Xmx512m</code>, disabled redundant k3s control-plane scrape components in Helm values, and set explicit CPU/memory limits on Prometheus (<code>768Mi</code>) and Grafana (<code>384Mi</code>).
      </p>
    </div>

    <div class="challenge-card">
      <div class="challenge-title">5. Jenkins Credential Authentication &amp; Immutable Rollout Verification</div>
      <p style="font-size:8.1pt;margin:0;">
        <strong>Root Cause:</strong> Docker Hub rejected standard password login in CI, and mutable <code>:latest</code> tags allowed k3s to reuse cached images instead of pulling freshly pushed builds.<br/>
        <strong>Resolution:</strong> Configured a scoped Read/Write Docker Hub Personal Access Token in Jenkins Credentials, updated <code>Jenkinsfile</code> to tag every build with its 7-char Git commit SHA, and pinned live deployments with <code>kubectl set image</code> + automated smoke tests.
      </p>
    </div>

    <h3 class="sub-title">DevOps Lessons Learned</h3>
    <div class="grid-2">
      <div class="card" style="margin-bottom:0;">
        <ul class="clean" style="font-size:8.1pt;margin-bottom:0;">
          <li><strong>Immutable Tags Are Mandatory:</strong> Tagging images with Git commit SHAs eliminates cache-drift bugs and makes <code>kubectl rollout undo</code> deterministic.</li>
          <li><strong>Match Storage to Architecture:</strong> Embedded SQLite WAL performs remarkably well (19 ms median, 0 errors across 3,379 requests) when paired with <code>replicas: 1</code> and <code>Recreate</code> strategy on local PVC storage.</li>
          <li><strong>Automate Resource Guardrails Early:</strong> Swap files, JVM heap caps, and container limits turn a budget 4 GB VM into a stable multi-service DevOps node.</li>
        </ul>
      </div>
      <div class="card" style="margin-bottom:0;">
        <ul class="clean" style="font-size:8.1pt;margin-bottom:0;">
          <li><strong>Quality Gates Save Production:</strong> Wiring Pytest and live curl smoke checks into Jenkins prevents broken frontend or backend changes from reaching users.</li>
          <li><strong>Security Must Be Structural:</strong> Running containers as non-root UID 1000, injecting secrets outside Git, and hardening <code>.gitignore</code> proactively catches accidental leaks like <code>k3s.yaml</code>.</li>
          <li><strong>Observability Completes Delivery:</strong> Separating operational analytics (Admin Dashboard) from infrastructure telemetry (Prometheus/Grafana) gives clarity to both staff and DevOps engineers.</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="page-footer">
    <span>QueueIQ • CSC418 DevOps for Cloud Computing</span>
    <span class="mono">Page 9 of 10</span>
  </div>
</section>

<!-- ==================== PAGE 10: INDIVIDUAL CONTRIBUTIONS ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>QueueIQ — Final DevOps Report</strong>
      <span>Section 09 • Individual Team Contributions &amp; Git Audit</span>
    </div>

    <span class="sec-tag">Section 09</span>
    <h2 class="sec-title">Individual Contributions &amp; Commit Verification</h2>
    <p class="lead">
      All source code, Kubernetes manifests, CI/CD pipelines, and infrastructure scripts were developed collaboratively in <code>github.com/argentium0/QueueIQ</code> using feature branches, 4 merged Pull Requests (<code>#1</code>–<code>#4</code>), and over 38 meaningful commits.
    </p>

    <div class="grid-2" style="margin-bottom:8px;align-items:center;">
      <div class="fig" style="margin-bottom:0;">
        <img src="{imgs['github_contrib']}" alt="GitHub Top Committers Graph" style="max-height:34mm;" />
        <div class="fig-cap">
          <strong>Figure 9.1 — GitHub Contributor Activity:</strong> Verified multi-member commit distribution across the repository.
        </div>
      </div>
      <div class="card" style="margin-bottom:0;padding:8px 10px;">
        <div style="font-size:7.3pt;font-weight:800;letter-spacing:0.13em;text-transform:uppercase;color:#0A5F38;margin-bottom:4px;">Repository Collaboration Summary</div>
        <ul class="clean" style="font-size:8pt;margin-bottom:0;">
          <li><strong>PR #1 (<code>4fbe997</code>):</strong> Core Backend &amp; SQLite Queue Engine</li>
          <li><strong>PR #2 (<code>c652578</code>):</strong> Student Virtual Queue Portal &amp; QR Check-In</li>
          <li><strong>PR #3 (<code>de5083f</code>):</strong> Operator Console, Public Board &amp; Analytics</li>
          <li><strong>PR #4 (<code>b9544e8</code>):</strong> Docker, Azure k3s, Helm &amp; Jenkins CI/CD</li>
          <li><strong>Latest Production Build:</strong> Jenkins <code>#5</code> (<code>61f2773</code>)</li>
        </ul>
      </div>
    </div>

    <div class="contrib-card">
      <div class="contrib-head">
        <span class="contrib-name">1. Muhammad Abdullah (FA23-BCS-051) — <span class="mono" style="font-size:8.2pt;">argentium0</span></span>
        <span class="contrib-role">Lead Backend, Architecture &amp; Integration</span>
      </div>
      <p style="font-size:8pt;margin:0;">
        Designed the overall QueueIQ system architecture, repository structure, and FastAPI + SQLite WAL transactional engine (<code>backend/app/database.py</code>, <code>services.py</code>, <code>auth.py</code>, <code>main.py</code>). Implemented atomic FIFO ticket dispatch via <code>BEGIN IMMEDIATE</code> transactions, JWT/bcrypt authentication, Prometheus instrumentation (<code>/metrics</code>), and adaptive clearance forecasting. Led branch integration across PRs <code>#1</code>–<code>#4</code>, resolved WSL2 Docker compatibility, and finalized the editorial UI integration. <strong>Commits/PRs:</strong> <code>004a7bf</code>, <code>7e62a69</code>, <code>e91bf55</code>, <code>4fbe997</code> (PR #1), <code>1d51912</code>, <code>d23d1a3</code>, <code>61f2773</code>.
      </p>
    </div>

    <div class="contrib-card">
      <div class="contrib-head">
        <span class="contrib-name">2. Mahnoor Sardar (FA23-BCS-054) — <span class="mono" style="font-size:8.2pt;">mahnoor-sardar</span></span>
        <span class="contrib-role">Student Portal, QR Check-In &amp; UI/UX</span>
      </div>
      <p style="font-size:8pt;margin:0;">
        Scaffolded the React + Vite + Tailwind CSS frontend application and built the centralized REST client (<code>frontend/src/api.js</code>), top navigation shell (<code>Navbar.jsx</code>), and Student Virtual Queue Portal (<code>StudentPortal.jsx</code>). Implemented QR code generation and sharing modal, persistent <code>localStorage</code> ticket tracking, real-time 2.5s status polling, in-page turn alerts, relative cloud API routing to prevent cross-origin errors, and the Digital Concierge Pass visual system. <strong>Commits/PRs:</strong> <code>90e816a</code>, <code>3f1cfbd</code>, <code>1807a84</code>, <code>c652578</code> (PR #2), <code>4ebfae9</code>, <code>f7f0456</code>.
      </p>
    </div>

    <div class="contrib-card">
      <div class="contrib-head">
        <span class="contrib-name">3. Syed Hanzala Abid (FA23-BCS-112) — <span class="mono" style="font-size:8.2pt;">ghazi235</span></span>
        <span class="contrib-role">Operator Desk, Public Display &amp; Admin Analytics</span>
      </div>
      <p style="font-size:8pt;margin:0;">
        Built the three operational and executive frontend interfaces: the authenticated Operator Desk Console (<code>OperatorConsole.jsx</code>) with counter Open/Close controls, FIFO Call Next dispatch, live service chronometer, and Complete/Skip flows; the Zero-PII Public Calling Display (<code>PublicDisplay.jsx</code>) with waiting depth bars and TV fullscreen mode; and the Admin Operations &amp; Capacity Dashboard (<code>AdminDashboard.jsx</code>) featuring SLA congestion alerts, drop-off breakdowns, counter fleet monitoring, and hourly peak-traffic charts. <strong>Commits/PRs:</strong> <code>3667d02</code>, <code>c433732</code>, <code>c8a19f8</code>, <code>de5083f</code> (PR #3), <code>e22dfe7</code>.
      </p>
    </div>

    <div class="contrib-card">
      <div class="contrib-head">
        <span class="contrib-name">4. Abdul Ahad (FA23-BCS-005) — <span class="mono" style="font-size:8.2pt;">ksn21471-spec</span></span>
        <span class="contrib-role">DevOps, Docker, Azure k3s, Helm &amp; Jenkins CI/CD</span>
      </div>
      <p style="font-size:8pt;margin:0;">
        Engineered the cloud-native delivery and observability stack: authored production Dockerfiles and <code>compose.yaml</code>, published Docker Hub images, and created repeatable Azure VM &amp; k3s provisioning scripts (<code>infra/azure_setup.sh</code>, <code>deploy_app.sh</code>). Authored Kubernetes manifests (<code>k8s/*.yaml</code>) enforcing <code>Recreate</code> strategy, 2 GiB local PVC storage, Traefik Ingress, and non-root UID 1000 <code>securityContext</code>. Deployed Prometheus &amp; Grafana via Helm (<code>infra/helm_monitoring.sh</code>) and built the 7-stage Jenkins CI/CD server and <code>Jenkinsfile</code> with automated rollback. <strong>Commits/PRs:</strong> <code>ee32376</code>, <code>6c0038a</code>, <code>e161a7a</code>, <code>b9544e8</code> (PR #4), <code>893d53e</code>, <code>cc00ab0</code>, <code>3b8c4b7</code>, <code>fefae5a</code>, <code>0abca1c</code>, <code>33b09e3</code>, <code>260a2c9</code>.
      </p>
    </div>

    <div class="contrib-card" style="margin-bottom:0;">
      <div class="contrib-head">
        <span class="contrib-name">5. Abdur Rehman Jadoon (FA23-BCS-006)</span>
        <span class="contrib-role">QA Testing, Locust Load Verification, Security Audit &amp; Docs</span>
      </div>
      <p style="font-size:8pt;margin:0;">
        Led quality assurance, reliability validation, security auditing, and final deliverable documentation. Designed and verified the Pytest integration and 10-thread concurrency suite (<code>tests/test_queue_flow.py</code>, <code>tests/conftest.py</code>) and executed the Locust load testing campaign (<code>tests/locustfile.py</code>), measuring 3,379 requests at 18.04 req/s with 0.00% failures and 19 ms median latency. Audited least-privilege security controls, zero-PII compliance, secret exclusion in <code>.gitignore</code>, and compiled the final technical report, presentation deck, and contribution evidence. <strong>Related Artifacts &amp; Commits:</strong> <code>d931f63</code>, <code>116342e</code>, <code>260a2c9</code>, <code>tests/</code>, <code>locust/</code>, and <code>docs/</code>.
      </p>
    </div>
  </div>
  <div class="page-footer">
    <span>QueueIQ • CSC418 DevOps for Cloud Computing</span>
    <span class="mono">Page 10 of 10</span>
  </div>
</section>

</body>
</html>
"""

OUT_HTML.write_text(HTML, encoding="utf-8")
print(f"Generated {OUT_HTML} ({len(HTML):,} bytes)")
