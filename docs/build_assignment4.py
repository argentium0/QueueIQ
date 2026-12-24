import base64
import mimetypes
import subprocess
from pathlib import Path

ROOT = Path(r"d:\assignments\sem 7\DEVOPS\project")
SHOTS = ROOT / "docs" / "screenshots"
OUT_HTML = ROOT / "docs" / "assignment4_source.html"
OUT_PDF = ROOT / "Assignment_4_QueueIQ_CSC418.pdf"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TMP_PROFILE = Path(r"C:\Users\Global Computers\AppData\Local\Temp\chrome_assign4_pdf")


def img_data_uri(path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(path))
    mime = mime or "image/png"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


imgs = {
    "student_board": img_data_uri(SHOTS / "01_student_and_public_board.png"),
    "grafana": img_data_uri(SHOTS / "04_grafana_dashboard.png"),
    "dockerhub": img_data_uri(SHOTS / "05_dockerhub_repos.png"),
    "github_contrib": img_data_uri(SHOTS / "06_github_contributors.png"),
    "k8s_cluster": img_data_uri(SHOTS / "07_k8s_cluster.jpg"),
    "jenkins": img_data_uri(SHOTS / "08_jenkins_build.png"),
}

HTML = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Assignment 4 — CSC418 DevOps for Cloud Computing (QueueIQ)</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Hanken+Grotesk:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600;700&display=swap" rel="stylesheet" />
<style>
  @page {{ size: A4; margin: 12mm 13mm 12mm 13mm; }}
  @page :first {{ margin: 0; }}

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
    line-height: 1.45;
  }}

  h1, h2, h3 {{ font-family: 'Fraunces', Georgia, serif; margin: 0; color: var(--emerald); }}
  .mono, code {{ font-family: 'IBM Plex Mono', Consolas, monospace; }}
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
    page-break-after: always;
    overflow: hidden;
  }}

  .cover-hero {{
    background: linear-gradient(145deg, #074428 0%, #0A5F38 64%, #0E7043 100%);
    color: #FFFFFF;
    padding: 16mm 16mm 14mm 16mm;
    position: relative;
  }}
  .cover-hero::after {{
    content: "";
    position: absolute;
    left: 0; right: 0; bottom: 0;
    height: 5px;
    background: linear-gradient(90deg, var(--rose) 0%, var(--canary) 55%, var(--rose) 100%);
  }}

  .cover-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10mm;
  }}
  .uni-block {{
    font-size: 9.5pt;
    font-weight: 700;
    color: #FFFFFF;
    line-height: 1.35;
  }}
  .uni-sub {{
    font-size: 8.2pt;
    font-weight: 500;
    color: rgba(255,255,255,0.82);
  }}
  .clo-pill {{
    background: var(--canary);
    color: var(--emerald-dark);
    font-size: 7.8pt;
    font-weight: 800;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    padding: 6px 13px;
    border-radius: 999px;
  }}

  .cover-eyebrow {{
    color: var(--rose);
    font-size: 8.5pt;
    font-weight: 800;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin-bottom: 6px;
  }}
  .cover-title {{
    font-family: 'Fraunces', Georgia, serif;
    font-size: 28pt;
    line-height: 1.09;
    font-weight: 700;
    color: #FFFFFF;
    margin: 0 0 10px 0;
  }}
  .cover-sub {{
    font-size: 10.5pt;
    color: rgba(255,255,255,0.88);
    max-width: 160mm;
    margin: 0;
    line-height: 1.48;
  }}

  .cover-body {{
    padding: 10mm 16mm 8mm 16mm;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .meta-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin-bottom: 8mm;
  }}
  .meta-box {{
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 9px;
    padding: 8.5px 10px;
  }}
  .meta-lbl {{
    font-size: 6.9pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.13em;
    color: var(--muted);
    margin-bottom: 3px;
  }}
  .meta-val {{
    font-size: 8.2pt;
    font-weight: 700;
    color: var(--emerald-dark);
  }}

  .sec-bar {{
    font-size: 7.7pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.16em;
    color: var(--emerald);
    margin-bottom: 7px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .sec-bar::before {{
    content: "";
    width: 16px;
    height: 3px;
    background: var(--rose);
    border-radius: 2px;
  }}

  table.roster {{
    width: 100%;
    border-collapse: collapse;
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 9px;
    overflow: hidden;
    font-size: 8.6pt;
  }}
  table.roster th {{
    background: var(--emerald);
    color: #FFFFFF;
    text-align: left;
    padding: 7.5px 10px;
    font-size: 7.4pt;
    letter-spacing: 0.1em;
    text-transform: uppercase;
  }}
  table.roster td {{
    padding: 7.5px 10px;
    border-bottom: 1px solid var(--line);
  }}
  table.roster tr:last-child td {{ border-bottom: none; }}

  .toc-box {{
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-left: 4px solid var(--emerald);
    border-radius: 0 9px 9px 0;
    padding: 9px 13px;
    font-size: 8.3pt;
  }}

  .cover-footer {{
    border-top: 1px solid var(--line);
    padding: 6.5mm 16mm;
    display: flex;
    justify-content: space-between;
    background: #FFFFFF;
    font-size: 8pt;
    color: var(--muted);
  }}

  /* ---------- CONTENT PAGES ---------- */
  .page {{
    page-break-after: always;
    min-height: 271mm;
    display: flex;
    flex-direction: column;
  }}
  .page:last-child {{ page-break-after: auto; }}
  .page-content {{ flex: 1; }}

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
  .running-header strong {{ color: var(--emerald); font-weight: 800; }}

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
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--emerald);
    background: var(--rose-soft);
    border: 1px solid rgba(252, 142, 172, 0.55);
    padding: 2px 8px;
    border-radius: 999px;
    margin-bottom: 4px;
  }}

  h2.sec-title {{
    font-size: 16pt;
    line-height: 1.15;
    margin-bottom: 6px;
    letter-spacing: -0.02em;
  }}

  h3.sub-title {{
    font-size: 10.5pt;
    margin: 9px 0 4px 0;
    color: var(--emerald-dark);
  }}

  p {{ margin: 0 0 6px 0; }}
  .lead {{ font-size: 9.1pt; color: #263B32; margin-bottom: 7px; }}

  .card {{
    background: var(--ivory);
    border: 1px solid var(--line);
    border-radius: 9px;
    padding: 8.5px 11px;
    margin-bottom: 8px;
  }}

  .callout {{
    background: var(--emerald-soft);
    border-left: 4px solid var(--emerald);
    border-radius: 0 8px 8px 0;
    padding: 7.5px 11px;
    margin: 7px 0;
    font-size: 8.3pt;
  }}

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
  table.data-table tr:nth-child(even) td {{ background: #FAFBF9; }}

  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 9px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 7px 0; }}
  .kpi-box {{
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-top: 3px solid var(--emerald);
    border-radius: 8px;
    padding: 6.5px 9px;
  }}
  .kpi-box.rose {{ border-top-color: var(--rose); }}
  .kpi-num {{ font-family: 'IBM Plex Mono', monospace; font-size: 13pt; font-weight: 700; color: var(--emerald); }}
  .kpi-lbl {{ font-size: 6.9pt; text-transform: uppercase; letter-spacing: 0.09em; color: var(--muted); font-weight: 700; }}

  .fig {{
    border: 1px solid var(--line);
    border-radius: 9px;
    background: #FFFFFF;
    overflow: hidden;
    margin-bottom: 8px;
    page-break-inside: avoid;
  }}
  .fig img {{ display: block; width: 100%; height: auto; object-fit: contain; background: #F6F8F7; }}
  .fig-cap {{
    background: var(--ivory);
    border-top: 1px solid var(--line);
    padding: 4.5px 9px;
    font-size: 7.5pt;
    color: var(--muted);
  }}
  .fig-cap strong {{ color: var(--emerald-dark); }}

  .diagram-wrap {{
    border: 1px solid var(--line);
    border-radius: 10px;
    background: #FFFFFF;
    padding: 8px;
    margin: 6px 0 8px 0;
  }}

  .badge-done {{
    display: inline-block;
    background: var(--emerald-soft);
    color: var(--emerald-dark);
    font-weight: 800;
    font-size: 7pt;
    padding: 1.5px 6px;
    border-radius: 999px;
    text-transform: uppercase;
  }}

  .member-card {{
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-left: 4px solid var(--emerald);
    border-radius: 8px;
    padding: 7.5px 11px;
    margin-bottom: 7.5px;
  }}
  .member-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 3px;
  }}
  .member-name {{ font-family: 'Fraunces', Georgia, serif; font-size: 9.8pt; font-weight: 700; color: var(--emerald-dark); }}
  .member-role {{
    font-size: 7.2pt;
    font-weight: 700;
    color: var(--emerald);
    background: var(--rose-soft);
    padding: 1.5px 8px;
    border-radius: 999px;
  }}

  ul.clean {{ margin: 3px 0 6px 15px; padding: 0; }}
  ul.clean li {{ margin-bottom: 3px; }}
</style>
</head>
<body>

<!-- ==================== PAGE 1: COVER PAGE ==================== -->
<section class="cover">
  <div class="cover-hero">
    <div class="cover-top">
      <div class="uni-block">
        COMSATS University Islamabad, Abbottabad Campus
        <div class="uni-sub">Department of Computer Science • CSC418 — DevOps for Cloud Computing</div>
      </div>
      <span class="clo-pill">CLO3 – Analyzing (10 Marks)</span>
    </div>

    <div class="cover-eyebrow">Assignment 4 • Semester Project Report</div>
    <h1 class="cover-title">QueueIQ: Cloud-Native Virtual Queue Management &amp; Service Analytics System</h1>
    <p class="cover-sub">
      Comprehensive analysis of project idea, engineering progress, Git source control management, Docker containerization, Jenkins CI/CD pipeline, Microsoft Azure &amp; k3s cloud services, and group member responsibilities.
    </p>
  </div>

  <div class="cover-body">
    <div>
      <div class="sec-bar">Submission &amp; Project Information</div>
      <div class="meta-grid">
        <div class="meta-box">
          <div class="meta-lbl">Course &amp; Assignment</div>
          <div class="meta-val">CSC418 • Assignment 4</div>
        </div>
        <div class="meta-box">
          <div class="meta-lbl">Course Instructor</div>
          <div class="meta-val">Sr. Ahmed Ali</div>
        </div>
        <div class="meta-box">
          <div class="meta-lbl">Submission Deadline</div>
          <div class="meta-val">December 20, 2026</div>
        </div>
        <div class="meta-box">
          <div class="meta-lbl">Live HTTPS Deployment</div>
          <div class="meta-val mono" style="font-size:6.7pt;">queueiq-app.eastasia.cloudapp.azure.com</div>
        </div>
        <div class="meta-box">
          <div class="meta-lbl">GitHub Repository</div>
          <div class="meta-val mono" style="font-size:7.6pt;">github.com/argentium0/QueueIQ</div>
        </div>
        <div class="meta-box">
          <div class="meta-lbl">Docker Hub Registry</div>
          <div class="meta-val mono" style="font-size:7.5pt;">docker.io/argentium0/queueiq-*</div>
        </div>
      </div>

      <div class="sec-bar">Group Members (Full Names &amp; Registration Numbers)</div>
      <table class="roster">
        <thead>
          <tr>
            <th style="width:7%;">#</th>
            <th style="width:27%;">Full Name</th>
            <th style="width:20%;">Registration No.</th>
            <th style="width:18%;">GitHub Handle</th>
            <th>Assigned Project Role</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td class="mono">01</td>
            <td><strong>Muhammad Abdullah</strong></td>
            <td class="mono"><strong>FA23-BCS-051</strong></td>
            <td class="mono">argentium0</td>
            <td>Lead Backend, Architecture &amp; Integration</td>
          </tr>
          <tr>
            <td class="mono">02</td>
            <td><strong>Mahnoor Sardar</strong></td>
            <td class="mono"><strong>FA23-BCS-054</strong></td>
            <td class="mono">mahnoor-sardar</td>
            <td>Student Portal, QR Check-In &amp; UI/UX</td>
          </tr>
          <tr>
            <td class="mono">03</td>
            <td><strong>Syed Hanzala Abid</strong></td>
            <td class="mono"><strong>FA23-BCS-112</strong></td>
            <td class="mono">ghazi235</td>
            <td>Operator Desk, Public Display &amp; Admin Analytics</td>
          </tr>
          <tr>
            <td class="mono">04</td>
            <td><strong>Abdul Ahad</strong></td>
            <td class="mono"><strong>FA23-BCS-005</strong></td>
            <td class="mono">ksn21471-spec</td>
            <td>DevOps, Docker, Azure k3s, Helm &amp; Jenkins CI/CD</td>
          </tr>
          <tr>
            <td class="mono">05</td>
            <td><strong>Abdur Rehman Jadoon</strong></td>
            <td class="mono"><strong>FA23-BCS-006</strong></td>
            <td class="mono">QA &amp; Docs Lead</td>
            <td>Pytest, Locust Load Testing, Security &amp; Docs</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="toc-box">
      <strong style="color:#0A5F38;">Report Contents (Mapped to Assignment 4 Rubric):</strong>
      1. Introduction to Project Idea &nbsp;•&nbsp;
      2. Details about Project Progress &nbsp;•&nbsp;
      3. Details about Source Control Management &nbsp;•&nbsp;
      4. Details about Containerization &nbsp;•&nbsp;
      5. Details about CI/CD Pipeline &nbsp;•&nbsp;
      6. Details about Cloud Services (Used &amp; Planned) &nbsp;•&nbsp;
      7. Details about Responsibilities of Group Members
    </div>
  </div>

  <div class="cover-footer">
    <div><strong>COMSATS University Islamabad, Abbottabad Campus</strong> • Department of Computer Science</div>
    <div class="mono">CSC418 Assignment 4 • QueueIQ</div>
  </div>
</section>

<!-- ==================== PAGE 2: SECTIONS 1 & 2 ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>CSC418 Assignment 4 — QueueIQ</strong>
      <span>Sections 1 &amp; 2 • Project Idea &amp; Progress</span>
    </div>

    <span class="sec-tag">Section 01</span>
    <h2 class="sec-title" style="margin-bottom:4px;">1. Introduction to Project Idea</h2>
    <p class="lead" style="font-size:8.6pt;line-height:1.45;margin-bottom:7px;">
      <strong>QueueIQ</strong> is a cloud-native virtual queue management and service analytics system designed for university administrative service counters (such as Document Verification and Fee Submission). Physical campus queues create crowded hallways, unpredictable waiting times, and uneven counter workloads. QueueIQ eliminates physical lines by letting students scan a QR code to obtain a digital token, track their live position and estimated wait time, and receive an in-page turn alert when summoned.
    </p>

    <div class="grid-2" style="margin-bottom:8px;">
      <div class="card" style="padding:7px 10px;">
        <strong style="color:#0A5F38;font-size:8.3pt;">Core Functional Modules</strong>
        <ul class="clean" style="font-size:7.8pt;line-height:1.38;margin:3px 0 0 13px;">
          <li style="margin-bottom:2px;"><strong>Student Check-In &amp; Digital Pass:</strong> Service selection, unique token generation (<code>DV-001</code>, <code>FS-001</code>), private reference persistence, QR sharing, and self-cancellation.</li>
          <li style="margin-bottom:2px;"><strong>Zero-PII Public Calling Board:</strong> Lobby display announcing called tokens and assigned counters without exposing personal student data.</li>
          <li style="margin-bottom:2px;"><strong>Operator Desk Console:</strong> JWT-authenticated counter Open/Close, atomic FIFO Call Next dispatch, service stopwatch, Complete, and Skip controls.</li>
          <li style="margin-bottom:0;"><strong>Admin Capacity Analytics:</strong> Live wait/handling averages, drop-off rates, peak hours, and automated congestion alerts recommending extra counters.</li>
        </ul>
      </div>
      <div class="card" style="padding:7px 10px;">
        <strong style="color:#0A5F38;font-size:8.3pt;">Technical Architecture &amp; Concurrency Model</strong>
        <ul class="clean" style="font-size:7.8pt;line-height:1.38;margin:3px 0 0 13px;">
          <li style="margin-bottom:2px;"><strong>Frontend:</strong> React 18, Vite 6, Tailwind CSS boutique editorial UI polling REST endpoints every 2.5 seconds.</li>
          <li style="margin-bottom:2px;"><strong>Backend:</strong> Python 3.11 + FastAPI + Uvicorn exposing REST APIs, JWT/bcrypt RBAC, <code>/health</code>, <code>/ready</code>, and Prometheus <code>/metrics</code>.</li>
          <li style="margin-bottom:2px;"><strong>Database:</strong> Embedded SQLite 3 with WAL mode (<code>PRAGMA journal_mode=WAL</code>) and <code>BEGIN IMMEDIATE</code> transactions preventing duplicate token claims under concurrency.</li>
          <li style="margin-bottom:0;"><strong>Adaptive Formula:</strong> Clearance time = <code>ceil(waiting / active_counters) × recent_mean_duration</code> (30-min SLA threshold).</li>
        </ul>
      </div>
    </div>

    <span class="sec-tag" style="margin-top:2px;">Section 02</span>
    <h2 class="sec-title" style="margin-bottom:4px;">2. Details about Project Progress</h2>
    <p class="lead" style="font-size:8.6pt;line-height:1.45;margin-bottom:6px;">
      All planned development, testing, containerization, cloud deployment, CI/CD, HTTPS, and observability milestones have been completed and verified live at <code>https://queueiq-app.eastasia.cloudapp.azure.com</code>.
    </p>

    <table class="data-table" style="font-size:8pt;margin-bottom:8px;">
      <thead>
        <tr>
          <th style="width:26%;padding:5px 8px;">Milestone / Phase</th>
          <th style="padding:5px 8px;">Completed Deliverables &amp; Verification Proof</th>
          <th style="width:13%;padding:5px 8px;">Status</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td style="padding:4.5px 8px;"><strong>1. Backend &amp; SQLite Engine</strong></td>
          <td style="padding:4.5px 8px;">FastAPI REST API, WAL concurrency, JWT/bcrypt auth, Prometheus metrics, 6/6 Pytest tests passing.</td>
          <td style="padding:4.5px 8px;"><span class="badge-done">100% Done</span></td>
        </tr>
        <tr>
          <td style="padding:4.5px 8px;"><strong>2. Four Browser Interfaces</strong></td>
          <td style="padding:4.5px 8px;">Student Digital Concierge Pass, Zero-PII Calling Board, Operator Desk, and Admin Analytics UI live.</td>
          <td style="padding:4.5px 8px;"><span class="badge-done">100% Done</span></td>
        </tr>
        <tr>
          <td style="padding:4.5px 8px;"><strong>3. Containerization &amp; Registry</strong></td>
          <td style="padding:4.5px 8px;">Non-root Dockerfiles, <code>compose.yaml</code>, images published to Docker Hub (<code>argentium0/queueiq-*</code>).</td>
          <td style="padding:4.5px 8px;"><span class="badge-done">100% Done</span></td>
        </tr>
        <tr>
          <td style="padding:4.5px 8px;"><strong>4. Azure VM, k3s &amp; HTTPS</strong></td>
          <td style="padding:4.5px 8px;">Ubuntu 22.04 VM in <code>eastasia</code>, k3s v1.37.2, 2 GiB PVC, Traefik Ingress + Let&apos;s Encrypt TLS active.</td>
          <td style="padding:4.5px 8px;"><span class="badge-done">100% Done</span></td>
        </tr>
        <tr>
          <td style="padding:4.5px 8px;"><strong>5. Jenkins CI/CD &amp; Monitoring</strong></td>
          <td style="padding:4.5px 8px;">7-stage Jenkinsfile with GitHub push webhook (Build #5 green) + Helm Prometheus &amp; Grafana live.</td>
          <td style="padding:4.5px 8px;"><span class="badge-done">100% Done</span></td>
        </tr>
        <tr>
          <td style="padding:4.5px 8px;"><strong>6. Load &amp; Reliability Testing</strong></td>
          <td style="padding:4.5px 8px;">Locust benchmark verified <strong>3,379 requests, 0 failures (0.00%), 19 ms median, 56 ms p95</strong> at 18.04 req/s.</td>
          <td style="padding:4.5px 8px;"><span class="badge-done">100% Done</span></td>
        </tr>
      </tbody>
    </table>

    <div class="fig" style="margin-top:6px;margin-bottom:0;">
      <img src="{imgs['student_board']}" alt="Live QueueIQ Student Concierge Pass and Calling Board" style="max-height:48mm;" />
      <div class="fig-cap" style="padding:5px 9px;font-size:7.6pt;">
        <strong>Figure 2.1 — Live Deployed Application:</strong> Student Digital Concierge Pass (<code>DV-003</code>) alongside the real-time Zero-PII Calling Board (<code>DV-004</code>, <code>FS-001</code>) and top-right <em>Staff Access</em> pills.
      </div>
    </div>
  </div>
  <div class="page-footer">
    <span>COMSATS Abbottabad • CSC418 Assignment 4 (QueueIQ)</span>
    <span class="mono">Page 2 of 7</span>
  </div>
</section>

<!-- ==================== PAGE 3: SECTION 3 (SCM) ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>CSC418 Assignment 4 — QueueIQ</strong>
      <span>Section 3 • Source Control Management</span>
    </div>

    <span class="sec-tag">Section 03</span>
    <h2 class="sec-title">3. Details about Source Control Management (SCM)</h2>
    <p class="lead">
      All application source code, automated tests, Dockerfiles, Kubernetes manifests, Helm monitoring scripts, and CI/CD pipelines are managed inside a single structured GitHub monorepo: <code>https://github.com/argentium0/QueueIQ.git</code>.
    </p>

    <h3 class="sub-title">Monorepo Structure &amp; Version-Controlled Artifacts</h3>
    <table class="data-table">
      <thead>
        <tr>
          <th style="width:22%;">Directory / File</th>
          <th>Purpose &amp; Tracked Assets</th>
        </tr>
      </thead>
      <tbody>
        <tr><td class="mono">backend/</td><td>FastAPI application (<code>app/main.py</code>, <code>database.py</code>, <code>services.py</code>, <code>routers/</code>, <code>metrics.py</code>) &amp; backend <code>Dockerfile</code>.</td></tr>
        <tr><td class="mono">frontend/</td><td>React 18 + Vite + Tailwind CSS portals (<code>StudentPortal</code>, <code>PublicDisplay</code>, <code>OperatorConsole</code>, <code>AdminDashboard</code>) &amp; Nginx <code>Dockerfile</code>.</td></tr>
        <tr><td class="mono">tests/</td><td>Automated Pytest unit/concurrency suite (<code>test_queue_flow.py</code>, <code>conftest.py</code>) and Locust load script (<code>locustfile.py</code>).</td></tr>
        <tr><td class="mono">k8s/</td><td>Declarative Kubernetes YAML manifests (<code>namespace</code>, <code>configmap</code>, <code>pvc</code>, deployments, services, TLS <code>ingress</code>, <code>secret.yaml.example</code>).</td></tr>
        <tr><td class="mono">infra/</td><td>Repeatable IaC scripts: <code>azure_setup.sh</code>, <code>deploy_app.sh</code>, <code>helm_monitoring.sh</code>, <code>jenkins_install.sh</code>, and <code>enable_https.sh</code>.</td></tr>
        <tr><td class="mono">Jenkinsfile, compose.yaml</td><td>Declarative 7-stage CI/CD pipeline, local Compose orchestration, hardened <code>.gitignore</code>, and <code>.env.example</code>.</td></tr>
      </tbody>
    </table>

    <h3 class="sub-title">Branching Strategy, Pull Requests &amp; Commit Hygiene</h3>
    <p style="font-size:8.5pt;">
      Development followed a structured feature-branch workflow isolating each subsystem before merging reviewed Pull Requests into <code>main</code>. Commits follow Conventional Commit prefixes (<code>feat(...)</code>, <code>fix(...)</code>, <code>ci(...)</code>, <code>sec(...)</code>, <code>docs(...)</code>) with over <strong>40 commits</strong> across contributors.
    </p>

    <div class="grid-2" style="align-items:center;">
      <div class="fig" style="margin-bottom:0;">
        <img src="{imgs['github_contrib']}" alt="GitHub Top Committers Activity Graph" style="max-height:48mm;" />
        <div class="fig-cap">
          <strong>Figure 3.1 — GitHub Contributor Activity:</strong> Multi-member commit history on <code>argentium0/QueueIQ</code>.
        </div>
      </div>
      <div class="card" style="margin-bottom:0;">
        <strong style="color:#0A5F38;">Merged Feature Pull Requests</strong>
        <ul class="clean" style="font-size:8.2pt;margin-bottom:0;">
          <li><strong>PR #1 (<code>4fbe997</code>) — <code>feat/backend-core</code>:</strong> FastAPI REST API, SQLite WAL engine, JWT auth &amp; Pytest suite.</li>
          <li><strong>PR #2 (<code>c652578</code>) — <code>feat/frontend-student-portal</code>:</strong> React scaffold, API client, Student Portal &amp; QR modal.</li>
          <li><strong>PR #3 (<code>de5083f</code>) — <code>feat/operator-admin-dashboards</code>:</strong> Operator Desk, Zero-PII Calling Board &amp; Admin Analytics.</li>
          <li><strong>PR #4 (<code>b9544e8</code>) — <code>feat/devops-k8s-cicd</code>:</strong> Dockerfiles, Compose, k3s YAML, Azure IaC, Helm &amp; Jenkinsfile.</li>
        </ul>
      </div>
    </div>

    <div class="callout" style="margin-top:9px;">
      <strong>Security &amp; Secret Exclusion Policy (<code>.gitignore</code>):</strong> Sensitive files are strictly blocked from version control: <code>.env</code>, <code>*.pem</code>, <code>*.key</code>, <code>k3s.yaml</code>, <code>*kubeconfig*</code>, <code>k8s/secret.yaml</code>, SQLite databases (<code>*.db</code>, <code>*.db-wal</code>, <code>*.db-shm</code>), <code>node_modules/</code>, and course documents (<code>*.pdf</code>, <code>*.pptx</code>). Only safe templates (<code>.env.example</code>, <code>k8s/secret.yaml.example</code>) are committed.
    </div>
  </div>
  <div class="page-footer">
    <span>COMSATS Abbottabad • CSC418 Assignment 4 (QueueIQ)</span>
    <span class="mono">Page 3 of 7</span>
  </div>
</section>

<!-- ==================== PAGE 4: SECTION 4 (CONTAINERIZATION) ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>CSC418 Assignment 4 — QueueIQ</strong>
      <span>Section 4 • Containerization</span>
    </div>

    <span class="sec-tag">Section 04</span>
    <h2 class="sec-title">4. Details about Containerization</h2>
    <p class="lead">
      QueueIQ is fully containerized using separate, purpose-built Docker images for the FastAPI backend and the React/Nginx frontend, ensuring identical runtime behavior across local developer machines, Jenkins CI agents, and Azure Kubernetes.
    </p>

    <h3 class="sub-title">Container Architecture &amp; Security Hardening</h3>
    <table class="data-table">
      <thead>
        <tr>
          <th style="width:18%;">Service</th>
          <th style="width:24%;">Base Image &amp; Tag</th>
          <th style="width:20%;">Runtime &amp; Port</th>
          <th>Key Optimizations &amp; Security Controls</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Backend</strong><br/><code>backend/Dockerfile</code></td>
          <td class="mono">python:3.11-slim-bullseye</td>
          <td>Uvicorn ASGI<br/>Port <code>8000</code></td>
          <td>Installs pinned dependencies via <code>pip --no-cache-dir</code>; creates dedicated non-root user <code>appuser</code> (<code>UID/GID 1000:1000</code>); mounts persistent SQLite volume at <code>/data</code>; native Python <code>/ready</code> health check.</td>
        </tr>
        <tr>
          <td><strong>Frontend</strong><br/><code>frontend/Dockerfile</code></td>
          <td class="mono">ubuntu:22.04 + nginx</td>
          <td>Nginx Static SPA<br/>Port <code>80</code></td>
          <td>Serves pre-compiled Vite production assets from <code>/var/www/html</code>; custom <code>nginx.conf</code> with SPA <code>try_files</code> routing and lightweight <code>/health</code> endpoint; verified cleanly via <code>nginx -t</code>.</td>
        </tr>
      </tbody>
    </table>

    <div class="grid-2">
      <div class="card">
        <strong style="color:#0A5F38;">Local Orchestration (<code>compose.yaml</code>)</strong>
        <ul class="clean" style="font-size:8.2pt;margin-bottom:0;">
          <li>Defines isolated bridge network <code>queueiq-net</code> connecting <code>queueiq-backend</code> (:8000) and <code>queueiq-frontend</code> (:3000 → :80).</li>
          <li>Uses named persistent Docker volume <code>queueiq-sqlite-storage</code> mounted at <code>/data</code> so tickets survive container restarts (no separate DB container needed).</li>
          <li>Enforces startup ordering via <code>depends_on: condition: service_healthy</code> backed by native health checks.</li>
        </ul>
      </div>
      <div class="card">
        <strong style="color:#0A5F38;">Build Context &amp; Immutable Tagging</strong>
        <ul class="clean" style="font-size:8.2pt;margin-bottom:0;">
          <li>Root <code>.dockerignore</code> excludes <code>node_modules/</code>, <code>.venv/</code>, <code>.git/</code>, and local databases, shrinking transfer context from <strong>37.5 MB → &lt;1 KB</strong>.</li>
          <li>Every Jenkins build tags images with both the 7-char Git commit SHA (e.g., <code>:61f2773</code>) and <code>:latest</code> to eliminate cache-drift bugs in Kubernetes.</li>
          <li>Published to Docker Hub under <code>argentium0/queueiq-backend</code> and <code>argentium0/queueiq-frontend</code>.</li>
        </ul>
      </div>
    </div>

    <div class="fig" style="margin-top:4px;margin-bottom:0;">
      <img src="{imgs['dockerhub']}" alt="Docker Hub Published Repositories for QueueIQ" style="max-height:74mm;" />
      <div class="fig-cap">
        <strong>Figure 4.1 — Docker Hub Container Registry:</strong> Published production repositories <code>argentium0/queueiq-frontend</code> (303 pulls) and <code>argentium0/queueiq-backend</code> (144 pulls) pulled automatically by Azure k3s nodes.
      </div>
    </div>
  </div>
  <div class="page-footer">
    <span>COMSATS Abbottabad • CSC418 Assignment 4 (QueueIQ)</span>
    <span class="mono">Page 4 of 7</span>
  </div>
</section>

<!-- ==================== PAGE 5: SECTION 5 (CI/CD PIPELINE) ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>CSC418 Assignment 4 — QueueIQ</strong>
      <span>Section 5 • CI/CD Pipeline</span>
    </div>

    <span class="sec-tag">Section 05</span>
    <h2 class="sec-title">5. Details about CI/CD Pipeline</h2>
    <p class="lead">
      Continuous Integration and Continuous Deployment are automated via a <strong>7-stage declarative Jenkins pipeline</strong> (<code>Jenkinsfile</code>) running on Jenkins LTS (port <code>8080</code>) and triggered automatically by a GitHub Push Webhook on every push to <code>main</code>.
    </p>

    <!-- VECTOR SVG: 7-STAGE CI/CD PIPELINE -->
    <div class="diagram-wrap" style="padding:8px;">
      <svg viewBox="0 0 740 185" width="100%" height="auto" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="pArr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
            <path d="M0,1 L9,5 L0,9 z" fill="#0A5F38"/>
          </marker>
          <marker id="pArrR" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
            <path d="M0,1 L9,5 L0,9 z" fill="#C94B72"/>
          </marker>
        </defs>
        <rect x="0" y="0" width="740" height="185" rx="8" fill="#FAF8F5"/>

        <rect x="14" y="14" width="154" height="54" rx="8" fill="#FFFFFF" stroke="#0A5F38" stroke-width="1.6"/>
        <text x="24" y="29" font-family="IBM Plex Mono" font-size="7.3" font-weight="700" fill="#C94B72">STAGE 01</text>
        <text x="24" y="44" font-family="Hanken Grotesk" font-size="9.3" font-weight="800" fill="#0A5F38">GitHub Checkout</text>
        <text x="24" y="57" font-family="IBM Plex Mono" font-size="7.1" fill="#52665D">Webhook Push → SHA</text>

        <rect x="196" y="14" width="154" height="54" rx="8" fill="#ECF5F0" stroke="#0A5F38" stroke-width="1.8"/>
        <text x="206" y="29" font-family="IBM Plex Mono" font-size="7.3" font-weight="700" fill="#C94B72">STAGE 02 • GATE</text>
        <text x="206" y="44" font-family="Hanken Grotesk" font-size="9.3" font-weight="800" fill="#0A5F38">Pytest Suite</text>
        <text x="206" y="57" font-family="IBM Plex Mono" font-size="7.1" fill="#52665D">Isolated Temp SQLite</text>

        <rect x="378" y="14" width="154" height="54" rx="8" fill="#FFFFFF" stroke="#0A5F38" stroke-width="1.6"/>
        <text x="388" y="29" font-family="IBM Plex Mono" font-size="7.3" font-weight="700" fill="#C94B72">STAGE 03</text>
        <text x="388" y="44" font-family="Hanken Grotesk" font-size="9.3" font-weight="800" fill="#0A5F38">Frontend Build</text>
        <text x="388" y="57" font-family="IBM Plex Mono" font-size="7.1" fill="#52665D">npm ci &amp;&amp; vite build</text>

        <rect x="560" y="14" width="164" height="54" rx="8" fill="#FFFFFF" stroke="#0A5F38" stroke-width="1.6"/>
        <text x="570" y="29" font-family="IBM Plex Mono" font-size="7.3" font-weight="700" fill="#C94B72">STAGE 04</text>
        <text x="570" y="44" font-family="Hanken Grotesk" font-size="9.3" font-weight="800" fill="#0A5F38">Docker Build</text>
        <text x="570" y="57" font-family="IBM Plex Mono" font-size="7.1" fill="#52665D">Tag :&lt;sha&gt; &amp; :latest</text>

        <line x1="168" y1="41" x2="192" y2="41" stroke="#0A5F38" stroke-width="1.8" marker-end="url(#pArr)"/>
        <line x1="350" y1="41" x2="374" y2="41" stroke="#0A5F38" stroke-width="1.8" marker-end="url(#pArr)"/>
        <line x1="532" y1="41" x2="556" y2="41" stroke="#0A5F38" stroke-width="1.8" marker-end="url(#pArr)"/>
        <path d="M642,68 L642,108" fill="none" stroke="#0A5F38" stroke-width="1.8" marker-end="url(#pArr)"/>

        <rect x="560" y="112" width="164" height="56" rx="8" fill="#FFFFFF" stroke="#0A5F38" stroke-width="1.6"/>
        <text x="570" y="127" font-family="IBM Plex Mono" font-size="7.3" font-weight="700" fill="#C94B72">STAGE 05</text>
        <text x="570" y="142" font-family="Hanken Grotesk" font-size="9.3" font-weight="800" fill="#0A5F38">Docker Hub Push</text>
        <text x="570" y="155" font-family="IBM Plex Mono" font-size="7" fill="#52665D">PAT Auth via Jenkins Creds</text>

        <rect x="378" y="112" width="154" height="56" rx="8" fill="#0A5F38"/>
        <text x="388" y="127" font-family="IBM Plex Mono" font-size="7.3" font-weight="700" fill="#FFFF99">STAGE 06</text>
        <text x="388" y="142" font-family="Hanken Grotesk" font-size="9.3" font-weight="800" fill="#FFFFFF">Deploy to k3s</text>
        <text x="388" y="155" font-family="IBM Plex Mono" font-size="7" fill="#FC8EAC">kubectl set image + rollout</text>

        <rect x="196" y="112" width="154" height="56" rx="8" fill="#0A5F38"/>
        <text x="206" y="127" font-family="IBM Plex Mono" font-size="7.3" font-weight="700" fill="#FFFF99">STAGE 07 • VERIFY</text>
        <text x="206" y="142" font-family="Hanken Grotesk" font-size="9.3" font-weight="800" fill="#FFFFFF">Live Smoke Test</text>
        <text x="206" y="155" font-family="IBM Plex Mono" font-size="7" fill="#ECF5F0">curl /services &amp; /metrics</text>

        <rect x="14" y="112" width="154" height="56" rx="8" fill="#FFF1F5" stroke="#FC8EAC" stroke-width="1.8"/>
        <text x="24" y="127" font-family="IBM Plex Mono" font-size="7.3" font-weight="700" fill="#9E2A4D">POST-FAILURE GUARD</text>
        <text x="24" y="142" font-family="Hanken Grotesk" font-size="9.3" font-weight="800" fill="#9E2A4D">Auto Rollback</text>
        <text x="24" y="155" font-family="IBM Plex Mono" font-size="7" fill="#7A4254">kubectl rollout undo</text>

        <line x1="560" y1="140" x2="536" y2="140" stroke="#0A5F38" stroke-width="1.8" marker-end="url(#pArr)"/>
        <line x1="378" y1="140" x2="354" y2="140" stroke="#0A5F38" stroke-width="1.8" marker-end="url(#pArr)"/>
        <line x1="196" y1="140" x2="172" y2="140" stroke="#C94B72" stroke-width="1.8" stroke-dasharray="4,3" marker-end="url(#pArrR)"/>
        <text x="184" y="132" text-anchor="middle" font-family="IBM Plex Mono" font-size="6.8" fill="#9E2A4D">Fail</text>
      </svg>
      <div style="font-size:7.4pt;color:#52665D;margin-top:3px;text-align:center;">
        <strong>Figure 5.1:</strong> Automated 7-stage declarative Jenkins CI/CD pipeline with quality gates and rollback protection.
      </div>
    </div>

    <ul class="clean" style="font-size:8.3pt;">
      <li><strong>Trigger &amp; Credentials Security:</strong> GitHub push webhook automatically initiates builds; Docker Hub Personal Access Token (<code>dockerhub-credentials</code>) and cluster <code>kubeconfig</code> (<code>k8s-kubeconfig</code>) are stored exclusively in Jenkins Credentials Store (masked in logs).</li>
      <li><strong>Quality Gate &amp; Frontend Build:</strong> Stage 2 runs <code>pytest tests -v</code> against an isolated temporary SQLite file (blocking bad commits from ever reaching Docker Hub), while Stage 3 runs deterministic <code>npm ci &amp;&amp; npm run build</code>.</li>
      <li><strong>Immutable Deployment &amp; Rollback:</strong> Stage 6 updates deployments via <code>kubectl set image</code> using the exact 7-character commit SHA and waits for <code>kubectl rollout status</code>. Stage 7 runs live <code>curl --fail</code> smoke tests against <code>/services</code> and <code>/metrics</code>; any failure triggers <code>post {{ failure }}</code> executing <code>kubectl rollout undo</code> automatically.</li>
    </ul>

    <div class="fig" style="margin-bottom:0;">
      <img src="{imgs['jenkins']}" alt="Jenkins Build #5 Green Auto-Triggered by GitHub Push" style="max-height:66mm;" />
      <div class="fig-cap">
        <strong>Figure 5.2 — Jenkins Build #5 (Green):</strong> Automatically triggered by GitHub push webhook (<code>61f2773</code>), validating tests, building and pushing images, and deploying live to Azure k3s.
      </div>
    </div>
  </div>
  <div class="page-footer">
    <span>COMSATS Abbottabad • CSC418 Assignment 4 (QueueIQ)</span>
    <span class="mono">Page 5 of 7</span>
  </div>
</section>

<!-- ==================== PAGE 6: SECTION 6 (CLOUD SERVICES) ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>CSC418 Assignment 4 — QueueIQ</strong>
      <span>Section 6 • Cloud Services (Used &amp; Planned)</span>
    </div>

    <span class="sec-tag">Section 06</span>
    <h2 class="sec-title">6. Details about Cloud Services (Being Used &amp; Planned)</h2>
    <p class="lead">
      QueueIQ is hosted in production on <strong>Microsoft Azure</strong> using reproducible Azure CLI Infrastructure-as-Code scripts (<code>infra/azure_setup.sh</code>), lightweight Kubernetes (<code>k3s</code>), automatic Let&apos;s Encrypt HTTPS, and Helm-managed Prometheus/Grafana observability.
    </p>

    <h3 class="sub-title">Cloud Services Currently Active in Production</h3>
    <table class="data-table">
      <thead>
        <tr>
          <th style="width:24%;">Cloud Service / Layer</th>
          <th style="width:26%;">Configuration</th>
          <th>Operational Role in QueueIQ</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Azure Virtual Machine</strong></td>
          <td>Ubuntu 22.04 LTS • <code>eastasia</code><br/><code>vm-queueiq-node</code> (2 vCPU / 4 GB)</td>
          <td>Hosts k3s cluster, Jenkins CI/CD server (<code>-Xmx512m</code> + 2 GB swap), and monitoring stack under student Azure budget.</td>
        </tr>
        <tr>
          <td><strong>Azure Networking &amp; DNS</strong></td>
          <td>NSG <code>nsg-queueiq</code> • Static IP<br/><code>queueiq-app.eastasia.cloudapp.azure.com</code></td>
          <td>Whitelists strictly ports <code>22</code> (SSH key-only), <code>80</code> (HTTP), <code>443</code> (HTTPS), and <code>8080</code> (Jenkins); provides public FQDN for TLS.</td>
        </tr>
        <tr>
          <td><strong>Kubernetes (<code>k3s</code>) + PVC</strong></td>
          <td><code>k3s v1.37.2</code> • Traefik Ingress<br/>2 GiB <code>local-path</code> RWO PVC</td>
          <td>Runs 2× stateless Frontend pods (<code>RollingUpdate</code>) and 1× non-root Backend pod (<code>Recreate</code>) with persistent SQLite <code>/data</code> storage.</td>
        </tr>
        <tr>
          <td><strong>TLS / HTTPS Automation</strong></td>
          <td><code>cert-manager</code> (Helm) +<br/>Let&apos;s Encrypt <code>letsencrypt-prod</code></td>
          <td>Automatically issues and renews trusted TLS certificates for both QueueIQ (<code>https://...</code>) and Grafana (<code>/grafana</code>).</td>
        </tr>
        <tr>
          <td><strong>Cloud Observability</strong></td>
          <td>Helm <code>kube-prometheus-stack</code><br/>Prometheus + Grafana 13.3.2</td>
          <td><code>ServiceMonitor</code> scrapes FastAPI <code>/metrics</code> every 10s; custom auto-provisioned Grafana dashboard monitors RPS, p95 latency, memory &amp; queues.</td>
        </tr>
      </tbody>
    </table>

    <div class="grid-2">
      <div class="fig" style="margin-bottom:0;">
        <img src="{imgs['k8s_cluster']}" alt="Azure k3s Pods Services Ingress PVC and Monitoring" style="max-height:54mm;" />
        <div class="fig-cap">
          <strong>Figure 6.1 — Azure k3s Cluster:</strong> All <code>queueiq</code> &amp; <code>monitoring</code> pods healthy (0 restarts) with bound 2 GiB SQLite PVC.
        </div>
      </div>
      <div class="fig" style="margin-bottom:0;">
        <img src="{imgs['grafana']}" alt="Grafana Live QueueIQ Telemetry Dashboard" style="max-height:54mm;" />
        <div class="fig-cap">
          <strong>Figure 6.2 — Grafana Live Telemetry:</strong> Real-time RPS spikes (1.5 req/s), 9.6 ms p95 latency, ~86 MB memory &amp; counter counts.
        </div>
      </div>
    </div>

    <div class="callout" style="margin-top:8px;margin-bottom:0;">
      <strong>Planned Future Cloud Enhancements (Scale-Out Roadmap):</strong>
      (1) Migrate embedded SQLite to <strong>Azure Database for PostgreSQL Flexible Server</strong> to enable horizontal backend autoscaling (HPA) across multi-node <strong>Azure Kubernetes Service (AKS)</strong>;
      (2) Integrate <strong>Azure Key Vault</strong> CSI driver for centralized secret rotation;
      (3) Automate off-VM SQLite/DB snapshots to <strong>Azure Blob Storage</strong> for disaster recovery beyond local VM disks.
    </div>
  </div>
  <div class="page-footer">
    <span>COMSATS Abbottabad • CSC418 Assignment 4 (QueueIQ)</span>
    <span class="mono">Page 6 of 7</span>
  </div>
</section>

<!-- ==================== PAGE 7: SECTION 7 (RESPONSIBILITIES) ==================== -->
<section class="page">
  <div class="page-content">
    <div class="running-header">
      <strong>CSC418 Assignment 4 — QueueIQ</strong>
      <span>Section 7 • Responsibilities of Group Members</span>
    </div>

    <span class="sec-tag">Section 07</span>
    <h2 class="sec-title">7. Details about Responsibilities of Group Members</h2>
    <p class="lead">
      Work across QueueIQ was divided cleanly by DevOps domain so every member owned concrete, verifiable engineering deliverables reflected in repository commits, Pull Requests, and live cloud infrastructure.
    </p>

    <div class="member-card">
      <div class="member-head">
        <span class="member-name">1. Muhammad Abdullah (FA23-BCS-051) — <span class="mono" style="font-size:8.3pt;">argentium0</span></span>
        <span class="member-role">Lead Backend, System Architecture &amp; Integration</span>
      </div>
      <p style="font-size:8.2pt;margin:0;">
        Architected the monorepo, database schema, and FastAPI + SQLite WAL transactional backend (<code>backend/app/database.py</code>, <code>services.py</code>, <code>auth.py</code>, <code>main.py</code>). Implemented atomic FIFO ticket claims (<code>BEGIN IMMEDIATE</code>), JWT/bcrypt RBAC, Prometheus <code>/metrics</code> instrumentation, and adaptive clearance forecasting. Managed PR merges (<code>#1–#4</code>) and final editorial UI integration. <strong>Verified Evidence:</strong> PR #1 (<code>4fbe997</code>), commits <code>004a7bf</code>, <code>7e62a69</code>, <code>e91bf55</code>, <code>1d51912</code>, <code>d23d1a3</code>, <code>61f2773</code>, <code>d2d222b</code>.
      </p>
    </div>

    <div class="member-card">
      <div class="member-head">
        <span class="member-name">2. Mahnoor Sardar (FA23-BCS-054) — <span class="mono" style="font-size:8.3pt;">mahnoor-sardar</span></span>
        <span class="member-role">Student Portal, QR Check-In &amp; UI/UX Design</span>
      </div>
      <p style="font-size:8.2pt;margin:0;">
        Scaffolded the React 18 + Vite + Tailwind CSS frontend, built the resilient REST API client (<code>frontend/src/api.js</code>), top navigation with Staff Access pills (<code>Navbar.jsx</code>), global React <code>ErrorBoundary</code>, and the Student Virtual Queue Portal (<code>StudentPortal.jsx</code>). Implemented QR sharing modal, <code>localStorage</code> ticket tracking, 2.5s live polling, turn alerts, and the Digital Concierge Pass UI. <strong>Verified Evidence:</strong> PR #2 (<code>c652578</code>), commits <code>90e816a</code>, <code>3f1cfbd</code>, <code>1807a84</code>, <code>4ebfae9</code>, <code>f7f0456</code>, <code>a46a593</code>.
      </p>
    </div>

    <div class="member-card">
      <div class="member-head">
        <span class="member-name">3. Syed Hanzala Abid (FA23-BCS-112) — <span class="mono" style="font-size:8.3pt;">ghazi235</span></span>
        <span class="member-role">Operator Desk, Public Calling Board &amp; Admin Analytics</span>
      </div>
      <p style="font-size:8.2pt;margin:0;">
        Developed the three staff and lobby interfaces: the authenticated Operator Desk Console (<code>OperatorConsole.jsx</code>) with counter Open/Close, FIFO Call Next dispatch, service stopwatch, and Complete/Skip controls; the Zero-PII Public Calling Board (<code>PublicDisplay.jsx</code>) with Fullscreen TV mode and queue-depth bars; and the Admin Capacity Dashboard (<code>AdminDashboard.jsx</code>) with SLA alerts, drop-off bars, counter fleet status, and peak-hour charts. <strong>Verified Evidence:</strong> PR #3 (<code>de5083f</code>), commits <code>3667d02</code>, <code>c433732</code>, <code>c8a19f8</code>, <code>e22dfe7</code>.
      </p>
    </div>

    <div class="member-card">
      <div class="member-head">
        <span class="member-name">4. Abdul Ahad (FA23-BCS-005) — <span class="mono" style="font-size:8.3pt;">ksn21471-spec</span></span>
        <span class="member-role">DevOps, Docker, Azure k3s, HTTPS, Helm &amp; Jenkins CI/CD</span>
      </div>
      <p style="font-size:8.2pt;margin:0;">
        Built the entire cloud-native delivery and observability stack: non-root Dockerfiles, <code>compose.yaml</code>, Docker Hub publishing, Azure VM IaC (<code>infra/azure_setup.sh</code>, <code>deploy_app.sh</code>), Kubernetes manifests (<code>k8s/*.yaml</code>) with PVC, <code>Recreate</code> strategy, and non-root <code>securityContext</code>, Let&apos;s Encrypt HTTPS via <code>cert-manager</code> (<code>infra/enable_https.sh</code>), Helm Prometheus/Grafana monitoring (<code>infra/helm_monitoring.sh</code>), and the 7-stage Jenkins CI/CD pipeline with rollback. <strong>Verified Evidence:</strong> PR #4 (<code>b9544e8</code>), commits <code>ee32376</code>, <code>6c0038a</code>, <code>e161a7a</code>, <code>893d53e</code>, <code>cc00ab0</code>, <code>fefae5a</code>, <code>0abca1c</code>, <code>33b09e3</code>, <code>d9f1b0c</code>.
      </p>
    </div>

    <div class="member-card" style="margin-bottom:0;">
      <div class="member-head">
        <span class="member-name">5. Abdur Rehman Jadoon (FA23-BCS-006)</span>
        <span class="member-role">QA Testing, Locust Load Verification, Security Audit &amp; Docs</span>
      </div>
      <p style="font-size:8.2pt;margin:0;">
        Owned quality assurance, reliability benchmarking, security verification, and academic documentation. Validated the 6-test Pytest integration and 10-thread concurrency suite (<code>tests/test_queue_flow.py</code>), executed and documented the Locust load test campaign (3,379 requests, 0.00% failures, 19 ms median, 56 ms p95), audited least-privilege security and <code>.gitignore</code> secret protection, and compiled Assignment 4, the final technical report, presentation deck, and contribution statements. <strong>Verified Evidence:</strong> Commits <code>d931f63</code>, <code>116342e</code>, <code>260a2c9</code>, <code>tests/</code>, <code>locust/</code>, and <code>docs/</code>.
      </p>
    </div>
  </div>
  <div class="page-footer">
    <span>COMSATS Abbottabad • CSC418 Assignment 4 (QueueIQ)</span>
    <span class="mono">Page 7 of 7</span>
  </div>
</section>

</body>
</html>
"""

OUT_HTML.write_text(HTML, encoding="utf-8")
cmd = [
    CHROME,
    "--headless=new",
    "--disable-gpu",
    f"--user-data-dir={TMP_PROFILE}",
    f"--print-to-pdf={OUT_PDF}",
    "--no-pdf-header-footer",
    "--virtual-time-budget=10000",
    OUT_HTML.resolve().as_uri(),
]
subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"Generated {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")
