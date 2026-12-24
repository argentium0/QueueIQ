import subprocess
from pathlib import Path

ROOT = Path(r"d:\assignments\sem 7\DEVOPS\project")
OUT_BASE = ROOT / "deliverables" / "contribution_statements"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TMP_PROFILE = Path(r"C:\Users\Global Computers\AppData\Local\Temp\chrome_contrib_pdf")

MEMBERS = [
    {
        "folder": "Muhammad_Abdullah_FA23-BCS-051",
        "filename": "Contribution_Statement_FA23-BCS-051.pdf",
        "name": "Muhammad Abdullah",
        "reg": "FA23-BCS-051",
        "github": "argentium0",
        "role": "Lead Backend Engineer, System Architecture & Repository Integration",
        "paragraph": (
            "As Lead Backend Engineer and Project Integrator for QueueIQ, I designed the overall monorepo architecture, "
            "database schema, and FastAPI + SQLite WAL transactional backend (backend/app/database.py, services.py, auth.py, "
            "and main.py). I implemented deterministic FIFO ticket allocation and counter dispatch using short BEGIN IMMEDIATE "
            "transactions, JWT/bcrypt role-based authentication, Prometheus metrics instrumentation (/metrics), liveness/readiness "
            "probes (/health, /ready), and adaptive capacity clearance forecasting. In addition, I managed repository integration "
            "and branch merges across all four core feature Pull Requests (#1–#4), resolved local WSL2 Docker runtime compatibility, "
            "modernized repository documentation, and finalized the boutique editorial UI release deployed via Jenkins Build #5. "
            "These contributions are demonstrated in commits 004a7bf, 3919a44, 7e62a69, e91bf55, 1d51912, 2222ef9, d23d1a3, and "
            "61f2773, as well as merged Pull Requests #1 (4fbe997), #2 (c652578), #3 (de5083f), and #4 (b9544e8)."
        ),
        "evidence": [
            ("4fbe997 (PR #1)", "Merge feat/backend-core: Core Backend & SQLite Queue Engine"),
            ("7e62a69", "Implement SQLite WAL engine, BEGIN IMMEDIATE transactions & auth schemas"),
            ("e91bf55", "Implement queue lifecycle, FIFO claim next, turn alerts & Prometheus metrics"),
            ("1d51912 / d23d1a3", "Modernize README, harden repo exclusions & resolve Docker runtime issues"),
            ("61f2773", "Integrate boutique editorial frontend redesign deployed in Jenkins Build #5"),
        ],
    },
    {
        "folder": "Mahnoor_Sardar_FA23-BCS-054",
        "filename": "Contribution_Statement_FA23-BCS-054.pdf",
        "name": "Mahnoor Sardar",
        "reg": "FA23-BCS-054",
        "github": "mahnoor-sardar",
        "role": "Frontend Lead — Student Portal, QR Check-In & UI/UX Design",
        "paragraph": (
            "As Frontend Lead for the student experience in QueueIQ, I scaffolded the React 18 + Vite + Tailwind CSS application "
            "(frontend/package.json, vite.config.js, tailwind.config.js), built the centralized REST API client (frontend/src/api.js), "
            "designed the responsive navigation shell (Navbar.jsx), and implemented the Student Virtual Queue Portal (StudentPortal.jsx). "
            "I engineered real-time 2.5-second ticket status polling, persistent localStorage tracking of private unguessable ticket "
            "references across browser refreshes, live position and wait-time estimates, in-page turn alert banners with audio cues, "
            "self-cancellation workflows, and an interactive QR code sharing modal for contactless kiosk check-in. I also resolved "
            "cloud deployment cross-origin connectivity by migrating the frontend API client to relative Ingress paths and designed "
            "the Digital Concierge Pass UI system. These contributions are verified by commits 90e816a, 3f1cfbd, 1807a84, 4ebfae9, "
            "and f7f0456, along with merged Pull Request #2 (c652578)."
        ),
        "evidence": [
            ("c652578 (PR #2)", "Merge feat/frontend-student-portal: Student Virtual Queue Portal & QR Check-in"),
            ("90e816a", "Scaffold React + Vite application with Tailwind CSS design tokens"),
            ("3f1cfbd", "Build centralized REST API client and top navigation shell"),
            ("1807a84", "Implement Student Portal, QR sharing modal, polling & live turn alerts"),
            ("4ebfae9 / f7f0456", "Refactor API_BASE for cloud Ingress routing & Digital Concierge Pass redesign"),
        ],
    },
    {
        "folder": "Syed_Hanzala_Abid_FA23-BCS-112",
        "filename": "Contribution_Statement_FA23-BCS-112.pdf",
        "name": "Syed Hanzala Abid",
        "reg": "FA23-BCS-112",
        "github": "ghazi235",
        "role": "Frontend Operations Engineer — Operator Desk, Public Board & Admin Analytics",
        "paragraph": (
            "As Frontend Operations Engineer for QueueIQ, I developed the three staff-facing and public-display browser interfaces: "
            "the authenticated Operator Desk Console (OperatorConsole.jsx), the Zero-PII Public Calling Board (PublicDisplay.jsx), "
            "and the Executive Admin Capacity Analytics Dashboard (AdminDashboard.jsx). In the Operator Console, I implemented JWT "
            "staff authentication, counter Open/Close state controls, FIFO Call Next Visitor dispatch, a live tabular service duration "
            "chronometer, and Complete/Skip ticket handling. On the Public Calling Board, I delivered high-contrast calling cards showing "
            "only anonymized token numbers and target counters with a one-click Fullscreen TV display mode and per-service waiting bars. "
            "In the Admin Dashboard, I implemented live KPI cards, SLA congestion alerts recommending additional counters, separate "
            "cancellation and skip rate visualizers, live counter fleet status, and hourly peak-traffic arrival charts. These "
            "contributions are demonstrated in commits 3667d02, c433732, c8a19f8, and e22dfe7, and merged Pull Request #3 (de5083f)."
        ),
        "evidence": [
            ("de5083f (PR #3)", "Merge feat/operator-admin-dashboards: Operator, Public Board & Analytics"),
            ("3667d02", "Implement Operator Desk Console with JWT login, service timer & call-next actions"),
            ("c433732", "Build Zero-PII Public Calling Board with waiting depth summary & live clock"),
            ("c8a19f8", "Build Admin Capacity Planning Dashboard with congestion alerts & peak hours"),
            ("e22dfe7", "Upgrade Operator Mission Control, Fullscreen TV Display & Admin Analytics Suite"),
        ],
    },
    {
        "folder": "Abdul_Ahad_FA23-BCS-005",
        "filename": "Contribution_Statement_FA23-BCS-005.pdf",
        "name": "Abdul Ahad",
        "reg": "FA23-BCS-005",
        "github": "ksn21471-spec",
        "role": "DevOps & Cloud Infrastructure Engineer — Docker, Azure k3s, Helm & Jenkins CI/CD",
        "paragraph": (
            "As DevOps and Cloud Infrastructure Engineer for QueueIQ, I built and deployed the complete containerization, cloud "
            "orchestration, CI/CD automation, and observability pipeline. I authored non-root production Dockerfiles (UID/GID 1000), "
            "compose.yaml, and Docker Hub image publishing workflows (argentium0/queueiq-backend and queueiq-frontend). I engineered "
            "repeatable Azure CLI provisioning scripts with region and multi-SKU fallback (infra/azure_setup.sh, infra/deploy_app.sh), "
            "authored all Kubernetes manifests (k8s/*.yaml) with a 2 GiB local-path PVC, Recreate backend strategy, Traefik Ingress, "
            "and hardened Pod securityContext (allowPrivilegeEscalation: false). I deployed Prometheus and Grafana via Helm "
            "(infra/helm_monitoring.sh) with a ServiceMonitor and auto-provisioned QueueIQ telemetry dashboard at /grafana, and built "
            "the 7-stage declarative Jenkins pipeline (Jenkinsfile, infra/jenkins_install.sh) featuring GitHub push triggers, Pytest "
            "gating, commit-SHA image tagging, live smoke checks, and automatic rollback. These deliverables are evidenced by PR #4 "
            "(b9544e8) and commits ee32376, 6c0038a, e161a7a, 116342e, 893d53e, 6ab27aa, cc00ab0, 3b8c4b7, e3711bb, fefae5a, 0abca1c, "
            "33b09e3, and 260a2c9."
        ),
        "evidence": [
            ("b9544e8 (PR #4)", "Merge feat/devops-k8s-cicd: Docker, Kubernetes, Jenkins CI/CD & IaC"),
            ("ee32376 / 893d53e", "Author production Dockerfiles (non-root UID 1000), compose.yaml & Docker Hub links"),
            ("cc00ab0 / 3b8c4b7", "Provision Azure VM (eastasia multi-SKU fallback) & automated k3s deployment"),
            ("fefae5a / 260a2c9", "Enforce non-root K8s securityContext, Secret templates & .gitignore secret protection"),
            ("0abca1c / 33b09e3", "Deploy Helm Prometheus/Grafana stack + Jenkins LTS & 7-stage rollback pipeline"),
        ],
    },
    {
        "folder": "Abdur_Rehman_Jadoon_FA23-BCS-006",
        "filename": "Contribution_Statement_FA23-BCS-006.pdf",
        "name": "Abdur Rehman Jadoon",
        "reg": "FA23-BCS-006",
        "github": "QA, Load Testing & Documentation Lead",
        "role": "QA Engineer — Pytest Concurrency, Locust Load Testing, Security Audit & Docs",
        "paragraph": (
            "As Quality Assurance, Load Testing, Security Audit, and Documentation Lead for QueueIQ, I verified system correctness, "
            "concurrency safety, performance under load, and compliance with every CSC418 deliverable rubric requirement. I designed "
            "and validated the automated Pytest integration and 10-thread concurrency test suite (tests/test_queue_flow.py and "
            "tests/conftest.py) executing against isolated temporary SQLite databases to confirm unique token allocation, FIFO order, "
            "RBAC authorization, cancellation, and analytics calculations. I executed and analyzed the multi-user Locust load test "
            "campaign (tests/locustfile.py, locust/*.csv & charts), verifying 3,379 requests at 18.04 req/s with 0.00% failures, "
            "19 ms median latency, 56 ms p95 latency, and zero SQLite lock contention. Finally, I audited least-privilege security "
            "controls, secret exclusion rules (.gitignore), and Zero-PII displays, and compiled the final technical project report, "
            "architecture documentation, and live demonstration presentation deck. This work is reflected across commits d931f63, "
            "116342e, and 260a2c9, as well as the verified testing and documentation artifacts in tests/, locust/, and docs/."
        ),
        "evidence": [
            ("d931f63", "Pytest integration & 10-thread concurrency test suite (tests/test_queue_flow.py)"),
            ("116342e", "Locust multi-user load testing scenarios (tests/locustfile.py)"),
            ("locust/ CSV & PNGs", "Measured benchmark evidence: 3,379 reqs, 0 failures, 19 ms p50, 56 ms p95"),
            ("260a2c9", "Security audit verifying zero secrets/kubeconfig in Git & non-root compliance"),
            ("docs/ & Report Pack", "Final Technical Project Report PDF, Demo Presentation & Contribution Pack"),
        ],
    },
]


def render_html(m: dict) -> str:
    rows = "\n".join(
        f"<tr><td class='mono' style='font-weight:600;color:#074428;white-space:nowrap;'>{c}</td><td>{d}</td></tr>"
        for c, d in m["evidence"]
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Contribution Statement — {m['name']} ({m['reg']})</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Hanken+Grotesk:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@500;600;700&display=swap" rel="stylesheet" />
<style>
  @page {{ size: A4; margin: 16mm 16mm 15mm 16mm; }}
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
  body {{
    margin: 0;
    font-family: 'Hanken Grotesk', 'Segoe UI', sans-serif;
    color: #11221B;
    background: #FFFFFF;
    font-size: 10pt;
    line-height: 1.58;
  }}
  .mono {{ font-family: 'IBM Plex Mono', Consolas, monospace; }}
  .serif {{ font-family: 'Fraunces', Georgia, serif; }}

  .banner {{
    background: linear-gradient(135deg, #074428 0%, #0A5F38 70%, #0E6E42 100%);
    color: #FFFFFF;
    border-radius: 12px;
    padding: 18px 22px;
    position: relative;
    overflow: hidden;
    margin-bottom: 18px;
  }}
  .banner::after {{
    content: "";
    position: absolute;
    left: 0; right: 0; bottom: 0;
    height: 4px;
    background: linear-gradient(90deg, #FC8EAC 0%, #FFFF99 55%, #FC8EAC 100%);
  }}
  .banner-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
  }}
  .brand {{
    font-family: 'Fraunces', Georgia, serif;
    font-size: 16pt;
    font-weight: 700;
    letter-spacing: -0.02em;
  }}
  .pill {{
    background: #FFFF99;
    color: #074428;
    font-size: 7.6pt;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    padding: 4px 10px;
    border-radius: 999px;
  }}
  .doc-title {{
    font-family: 'Fraunces', Georgia, serif;
    font-size: 21pt;
    font-weight: 700;
    margin: 0 0 4px 0;
    line-height: 1.15;
  }}
  .doc-sub {{
    font-size: 9pt;
    color: rgba(255, 255, 255, 0.85);
    margin: 0;
  }}

  .meta-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-bottom: 18px;
  }}
  .meta-box {{
    background: #FAF8F5;
    border: 1px solid rgba(10, 95, 56, 0.16);
    border-radius: 9px;
    padding: 10px 13px;
  }}
  .meta-lbl {{
    font-size: 7.2pt;
    font-weight: 800;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #52665D;
    margin-bottom: 2px;
  }}
  .meta-val {{
    font-size: 10pt;
    font-weight: 700;
    color: #074428;
  }}

  .sec-label {{
    font-size: 8pt;
    font-weight: 800;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #0A5F38;
    margin: 0 0 8px 0;
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .sec-label::before {{
    content: "";
    width: 16px;
    height: 3px;
    background: #FC8EAC;
    border-radius: 2px;
  }}

  .statement-box {{
    background: #FFFFFF;
    border: 1px solid rgba(10, 95, 56, 0.18);
    border-left: 4.5px solid #0A5F38;
    border-radius: 0 10px 10px 0;
    padding: 15px 18px;
    margin-bottom: 18px;
    text-align: justify;
    font-size: 9.8pt;
    line-height: 1.62;
  }}

  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.7pt;
    margin-bottom: 20px;
  }}
  th {{
    background: #0A5F38;
    color: #FFFFFF;
    text-align: left;
    padding: 7px 10px;
    font-size: 7.4pt;
    letter-spacing: 0.1em;
    text-transform: uppercase;
  }}
  td {{
    padding: 7px 10px;
    border-bottom: 1px solid rgba(10, 95, 56, 0.14);
    vertical-align: top;
  }}
  tr:nth-child(even) td {{
    background: #FAF8F5;
  }}

  .sig-row {{
    display: grid;
    grid-template-columns: 1.2fr 1fr;
    gap: 24px;
    margin-top: 26px;
    padding-top: 14px;
    border-top: 1px solid rgba(10, 95, 56, 0.16);
  }}
  .sig-line {{
    border-bottom: 1.2px solid #0A5F38;
    height: 24px;
    margin-bottom: 5px;
  }}
  .sig-cap {{
    font-size: 8.2pt;
    color: #52665D;
  }}
  .footer {{
    margin-top: 22px;
    font-size: 7.8pt;
    color: #52665D;
    display: flex;
    justify-content: space-between;
  }}
</style>
</head>
<body>
  <div class="banner">
    <div class="banner-top">
      <span class="brand">QueueIQ</span>
      <span class="pill">CSC418 • Individual Contribution Statement</span>
    </div>
    <h1 class="doc-title">{m['name']}</h1>
    <p class="doc-sub">COMSATS University Islamabad, Abbottabad Campus • Department of Computer Science • Instructor: Sr. Ahmed Ali</p>
  </div>

  <div class="meta-grid">
    <div class="meta-box">
      <div class="meta-lbl">Registration Number</div>
      <div class="meta-val mono">{m['reg']}</div>
    </div>
    <div class="meta-box">
      <div class="meta-lbl">GitHub Handle / Role Tag</div>
      <div class="meta-val mono">{m['github']}</div>
    </div>
    <div class="meta-box">
      <div class="meta-lbl">Primary Project Ownership</div>
      <div class="meta-val">{m['role']}</div>
    </div>
    <div class="meta-box">
      <div class="meta-lbl">Repository &amp; Live Deployment</div>
      <div class="meta-val mono" style="font-size:7.6pt;">queueiq-app.eastasia.cloudapp.azure.com</div>
    </div>
  </div>

  <div class="sec-label">Individual Contribution Statement</div>
  <div class="statement-box">
    {m['paragraph']}
  </div>

  <div class="sec-label">Verified Git Commits, Pull Requests &amp; Artifacts</div>
  <table>
    <thead>
      <tr>
        <th style="width:28%;">Commit / PR / Artifact</th>
        <th>Summary of Verified Engineering Work</th>
      </tr>
    </thead>
    <tbody>
      {rows}
    </tbody>
  </table>

  <div class="sig-row">
    <div>
      <div class="sig-line"></div>
      <div class="sig-cap"><strong>{m['name']}</strong> ({m['reg']}) — Student Signature</div>
    </div>
    <div>
      <div class="sig-line"></div>
      <div class="sig-cap"><strong>Date:</strong> December 2026 &nbsp;|&nbsp; <strong>Instructor:</strong> Sr. Ahmed Ali</div>
    </div>
  </div>

  <div class="footer">
    <span>QueueIQ — Cloud-Native Virtual Queue Management &amp; Service Analytics System</span>
    <span class="mono">CSC418 DevOps for Cloud Computing</span>
  </div>
</body>
</html>
"""


OUT_BASE.mkdir(parents=True, exist_ok=True)
for m in MEMBERS:
    folder = OUT_BASE / m["folder"]
    folder.mkdir(parents=True, exist_ok=True)
    html_path = folder / "_source.html"
    pdf_path = folder / m["filename"]
    html_path.write_text(render_html(m), encoding="utf-8")

    html_uri = html_path.resolve().as_uri()
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        f"--user-data-dir={TMP_PROFILE}",
        f"--print-to-pdf={pdf_path}",
        "--no-pdf-header-footer",
        "--virtual-time-budget=8000",
        html_uri,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    html_path.unlink(missing_ok=True)
    print(f"Created: {pdf_path} ({pdf_path.stat().st_size:,} bytes)")
