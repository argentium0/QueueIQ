from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(r"d:\assignments\sem 7\DEVOPS\project")
SHOTS = ROOT / "docs" / "screenshots"
LOCUST = ROOT / "locust"
OUT_PPTX = ROOT / "QueueIQ_Demo_Presentation.pptx"

# Brand Palette
EMERALD = RGBColor(0x0A, 0x5F, 0x38)
EMERALD_DARK = RGBColor(0x07, 0x44, 0x28)
EMERALD_SOFT = RGBColor(0xEC, 0xF5, 0xF0)
ROSE = RGBColor(0xFC, 0x8E, 0xAC)
ROSE_SOFT = RGBColor(0xFF, 0xF1, 0xF5)
CANARY = RGBColor(0xFF, 0xFF, 0x99)
IVORY = RGBColor(0xFA, 0xF8, 0xF5)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x11, 0x22, 0x1B)
MUTED = RGBColor(0x52, 0x66, 0x5D)
LINE = RGBColor(0xCF, 0xDF, 0xD7)

FONT_SERIF = "Georgia"
FONT_SANS = "Calibri"
FONT_MONO = "Consolas"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color=WHITE, border_color=None, border_pt=1.0, radius=0.04):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius > 0 else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius > 0:
        s.adjustments[0] = radius
    s.fill.solid()
    s.fill.fore_color.rgb = fill_color
    if border_color:
        s.line.color.rgb = border_color
        s.line.width = Pt(border_pt)
    else:
        s.line.fill.background()
    return s


def add_text(slide, x, y, w, h, text, size=14, color=INK, bold=False, font=FONT_SANS, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=12.5, color=INK, space_after=6):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.04)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        r0 = p.add_run()
        r0.text = "▪  "
        r0.font.name = FONT_SANS
        r0.font.size = Pt(size)
        r0.font.bold = True
        r0.font.color.rgb = ROSE
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name = FONT_SANS
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = EMERALD_DARK
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT_SANS
        r2.font.size = Pt(size)
        r2.font.color.rgb = color
    return tb


def add_picture_fit(slide, img_path, x, y, max_w, max_h, border=True):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = max_w / max_h
    if ratio > box_ratio:
        w = max_w
        h = max_w / ratio
    else:
        h = max_h
        w = max_h * ratio
    px = x + (max_w - w) / 2
    py = y + (max_h - h) / 2
    if border:
        add_rect(slide, x, y, max_w, max_h, fill_color=WHITE, border_color=LINE, border_pt=1.0, radius=0.03)
        pad = 0.06
        if ratio > box_ratio:
            w = max_w - 2 * pad
            h = w / ratio
        else:
            h = max_h - 2 * pad
            w = h * ratio
        px = x + (max_w - w) / 2
        py = y + (max_h - h) / 2
    slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(w), height=Inches(h))


def add_chrome(slide, tag, title, page_num, total=9):
    set_bg(slide, IVORY)
    # Top accent hairline
    add_rect(slide, 0, 0, 13.333, 0.08, fill_color=EMERALD, radius=0)
    add_rect(slide, 0, 0.08, 3.2, 0.04, fill_color=ROSE, radius=0)
    # Pill tag
    pill = add_rect(slide, 0.65, 0.38, 1.95, 0.30, fill_color=ROSE_SOFT, border_color=ROSE, border_pt=1.0, radius=0.5)
    add_text(slide, 0.65, 0.38, 1.95, 0.30, tag.upper(), size=9.5, color=EMERALD, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    # Title
    add_text(slide, 0.65, 0.72, 10.5, 0.58, title, size=26, color=EMERALD, bold=True, font=FONT_SERIF)
    # Brand right
    add_text(slide, 10.8, 0.44, 1.9, 0.35, "QueueIQ", size=15, color=EMERALD, bold=True, font=FONT_SERIF, align=PP_ALIGN.RIGHT)
    # Divider
    add_rect(slide, 0.65, 1.32, 12.03, 0.015, fill_color=LINE, radius=0)
    # Footer
    add_rect(slide, 0.65, 7.05, 12.03, 0.012, fill_color=LINE, radius=0)
    add_text(slide, 0.65, 7.10, 8.0, 0.28, "QueueIQ • Cloud-Native Virtual Queue & Service Analytics • CSC418 DevOps", size=9, color=MUTED)
    add_text(slide, 10.5, 7.10, 2.18, 0.28, f"{page_num} / {total}", size=9.5, color=EMERALD, bold=True, font=FONT_MONO, align=PP_ALIGN.RIGHT)


# ==============================================================================
# SLIDE 1: COVER SLIDE
# ==============================================================================
s1 = prs.slides.add_slide(BLANK)
set_bg(s1, EMERALD)
add_rect(s1, 0, 6.95, 13.333, 0.12, fill_color=ROSE, radius=0)
add_rect(s1, 4.5, 6.95, 4.3, 0.12, fill_color=CANARY, radius=0)
add_rect(s1, 0, 7.07, 13.333, 0.43, fill_color=EMERALD_DARK, radius=0)

# Brand badge
add_rect(s1, 0.8, 0.65, 0.62, 0.62, fill_color=EMERALD_DARK, border_color=ROSE, border_pt=1.5, radius=0.2)
add_text(s1, 0.8, 0.65, 0.62, 0.62, "Q", size=24, color=WHITE, bold=True, font=FONT_SERIF, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
add_text(s1, 1.55, 0.72, 3.0, 0.50, "QueueIQ", size=24, color=WHITE, bold=True, font=FONT_SERIF)

# Course pill
add_rect(s1, 8.6, 0.74, 3.95, 0.42, fill_color=CANARY, radius=0.5)
add_text(s1, 8.6, 0.74, 3.95, 0.42, "CSC418 • DEVOPS FOR CLOUD COMPUTING", size=10.5, color=EMERALD_DARK, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

# Hero headline
add_text(s1, 0.8, 1.72, 11.5, 0.35, "FINAL PROJECT LIVE DEMONSTRATION", size=11.5, color=ROSE, bold=True, font=FONT_MONO)
add_text(s1, 0.8, 2.08, 11.6, 1.65, "Cloud-Native Virtual Queue\nManagement & Service Analytics", size=40, color=WHITE, bold=True, font=FONT_SERIF)
add_text(s1, 0.8, 3.85, 10.2, 0.75, "FastAPI + SQLite WAL  •  React Editorial UI  •  Docker & Docker Hub  •  Jenkins CI/CD  •  Azure k3s  •  Prometheus & Grafana", size=14.5, color=RGBColor(0xD7, 0xEB, 0xE1))

# Live endpoint strip
add_rect(s1, 0.8, 4.78, 11.73, 0.68, fill_color=EMERALD_DARK, border_color=RGBColor(0x1E, 0x7A, 0x4E), border_pt=1.0, radius=0.15)
add_text(s1, 1.00, 4.92, 4.75, 0.4, "https://queueiq-app.eastasia.cloudapp.azure.com", size=10.5, color=CANARY, bold=True, font=FONT_MONO)
add_text(s1, 5.85, 4.92, 3.65, 0.4, "github.com/argentium0/QueueIQ", size=10.5, color=WHITE, font=FONT_MONO)
add_text(s1, 9.55, 4.92, 2.75, 0.4, "INSTRUCTOR: Sr. Ahmed Ali", size=11, color=ROSE, bold=True, align=PP_ALIGN.RIGHT)

# Team strip
members = [
    ("Muhammad Abdullah", "FA23-BCS-051 • Backend Lead"),
    ("Mahnoor Sardar", "FA23-BCS-054 • Student UI/UX"),
    ("Syed Hanzala Abid", "FA23-BCS-112 • Ops & Admin"),
    ("Abdul Ahad", "FA23-BCS-005 • DevOps & k3s"),
    ("Abdur Rehman Jadoon", "FA23-BCS-006 • QA & Docs"),
]
for i, (name, sub) in enumerate(members):
    bx = 0.8 + i * 2.38
    add_rect(s1, bx, 5.72, 2.24, 0.96, fill_color=RGBColor(0x0E, 0x6D, 0x42), border_color=RGBColor(0x2B, 0x86, 0x5B), border_pt=0.8, radius=0.12)
    add_text(s1, bx + 0.1, 5.82, 2.04, 0.40, name, size=11, color=WHITE, bold=True)
    add_text(s1, bx + 0.1, 6.24, 2.04, 0.36, sub, size=8.8, color=RGBColor(0xD0, 0xE6, 0xDC))

add_text(s1, 0.8, 7.13, 11.73, 0.25, "COMSATS University Islamabad, Abbottabad Campus  •  Department of Computer Science  •  December 2026", size=9.5, color=RGBColor(0xB8, 0xD6, 0xC8), align=PP_ALIGN.CENTER)


# ==============================================================================
# SLIDE 2: PROBLEM & SOLUTION
# ==============================================================================
s2 = prs.slides.add_slide(BLANK)
add_chrome(s2, "01 • Overview", "Solving Campus Queue Congestion with Cloud-Native DevOps", 2)

# Left: Problem
add_rect(s2, 0.65, 1.55, 5.85, 2.85, fill_color=WHITE, border_color=ROSE, border_pt=1.5, radius=0.06)
add_text(s2, 0.9, 1.74, 5.3, 0.35, "THE CAMPUS PROBLEM", size=10.5, color=ROSE, bold=True, font=FONT_MONO)
add_text(s2, 0.9, 2.08, 5.3, 0.42, "Physical Lines & Blind Operations", size=18, color=EMERALD, bold=True, font=FONT_SERIF)
add_bullets(s2, 0.9, 2.58, 5.35, 1.65, [
    ("Hallway Crowding:", "Students stand in long physical queues for Document Verification and Fee Submission."),
    ("Zero Visibility:", "No live wait estimate, position tracking, or turn alerts."),
    ("Static Staffing:", "Administrators cannot see rising congestion or when to open Counter 2/3."),
], size=11.8, space_after=7)

# Right: Solution
add_rect(s2, 6.83, 1.55, 5.85, 2.85, fill_color=EMERALD, border_color=EMERALD_DARK, border_pt=1.5, radius=0.06)
add_text(s2, 7.08, 1.74, 5.3, 0.35, "THE QUEUEIQ SOLUTION", size=10.5, color=CANARY, bold=True, font=FONT_MONO)
add_text(s2, 7.08, 2.08, 5.3, 0.42, "Virtual Tokens & Adaptive Capacity", size=18, color=WHITE, bold=True, font=FONT_SERIF)
tb = s2.shapes.add_textbox(Inches(7.08), Inches(2.58), Inches(5.35), Inches(1.65))
tf = tb.text_frame
tf.word_wrap = True
for idx, (lead, body) in enumerate([
    ("QR Digital Check-In:", "Scan & receive a unique token + live concierge pass."),
    ("Atomic FIFO Dispatch:", "SQLite WAL + BEGIN IMMEDIATE guarantees zero duplicate claims."),
    ("Adaptive SLA Alerts:", "Auto-recommends opening extra desks when clearance > 30 mins."),
]):
    p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
    p.space_after = Pt(7)
    for txt, col, bld in [("▪  ", CANARY, True), (lead + " ", ROSE, True), (body, WHITE, False)]:
        r = p.add_run()
        r.text = txt
        r.font.name = FONT_SANS
        r.font.size = Pt(11.8)
        r.font.bold = bld
        r.font.color.rgb = col

# Bottom 4 interface cards
cards = [
    ("01 • Student Portal", "Upfront Public Check-In", "Service selection, live queue depth, Digital Concierge Pass, QR modal, Web Audio chime."),
    ("02 • Calling Board", "Zero-PII Lobby Display", "High-contrast calling cards, live clock, service waiting bars, 1-click Fullscreen TV mode."),
    ("03 • Operator Desk", "JWT Role-Protected", "Desk Open/Close toggle, atomic Call Next Visitor, service stopwatch, Complete & Skip."),
    ("04 • Admin Suite", "Capacity Intelligence", "Throughput KPIs, avg wait/handling timings, drop-off rates, peak hours & SLA alerts."),
]
for i, (t1, t2, desc) in enumerate(cards):
    cx = 0.65 + i * 3.06
    add_rect(s2, cx, 4.65, 2.86, 2.15, fill_color=WHITE, border_color=LINE, border_pt=1.0, radius=0.06)
    add_rect(s2, cx, 4.65, 2.86, 0.08, fill_color=EMERALD if i % 2 == 0 else ROSE, radius=0)
    add_text(s2, cx + 0.16, 4.84, 2.54, 0.28, t1, size=10.5, color=EMERALD, bold=True, font=FONT_MONO)
    add_text(s2, cx + 0.16, 5.14, 2.54, 0.34, t2, size=13.5, color=INK, bold=True, font=FONT_SERIF)
    add_text(s2, cx + 0.16, 5.55, 2.54, 1.15, desc, size=10.5, color=MUTED)


# ==============================================================================
# SLIDE 3: LIVE APPLICATION SHOWCASE
# ==============================================================================
s3 = prs.slides.add_slide(BLANK)
add_chrome(s3, "02 • Product UI", "Live Production Portals (queueiq-app.eastasia.cloudapp.azure.com)", 3)

# Left big screenshot: Student + Public Board
add_picture_fit(s3, SHOTS / "01_student_and_public_board.png", 0.65, 1.52, 6.25, 4.88)
add_rect(s3, 0.65, 6.45, 6.25, 0.44, fill_color=EMERALD, radius=0.1)
add_text(s3, 0.80, 6.51, 5.95, 0.32, "Upfront Public Landing: Digital Concierge Pass + Live Zero-PII Calling Board", size=10.5, color=WHITE, bold=True)

# Right top: Operator Desk
add_picture_fit(s3, SHOTS / "02_operator_desk.png", 7.12, 1.52, 5.56, 2.25)
add_text(s3, 7.18, 3.80, 5.45, 0.28, "Operator Desk (/#operator) — Live Chronometer & Active Token Spotlight", size=9.8, color=EMERALD, bold=True)

# Right bottom: Admin Analytics
add_picture_fit(s3, SHOTS / "03_admin_analytics.png", 7.12, 4.14, 5.56, 2.42)
add_text(s3, 7.18, 6.60, 5.45, 0.28, "Admin Suite (/#admin) — SLA Utilization, Counter Fleet & Peak Arrivals", size=9.8, color=EMERALD, bold=True)


# ==============================================================================
# SLIDE 4: CLOUD-NATIVE ARCHITECTURE
# ==============================================================================
s4 = prs.slides.add_slide(BLANK)
add_chrome(s4, "03 • Architecture", "Azure Kubernetes (k3s) Cloud-Native Topology", 4)

# Main topology box
add_rect(s4, 0.65, 1.52, 8.25, 5.32, fill_color=WHITE, border_color=EMERALD, border_pt=1.5, radius=0.04)
add_rect(s4, 0.85, 1.66, 7.85, 0.36, fill_color=EMERALD, radius=0.2)
add_text(s4, 0.85, 1.66, 7.85, 0.36, "AZURE VM (eastasia • 40.83.89.195 • NSG Ports 22 / 80 / 8080) — k3s v1.37.2", size=10, color=CANARY, bold=True, font=FONT_MONO, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

# Traefik Ingress bar
add_rect(s4, 0.95, 2.20, 7.65, 0.66, fill_color=EMERALD_SOFT, border_color=EMERALD, border_pt=1.2, radius=0.12)
add_text(s4, 1.1, 2.26, 7.35, 0.28, "Traefik Ingress Controller (Port 80)", size=12, color=EMERALD, bold=True, align=PP_ALIGN.CENTER)
add_text(s4, 1.1, 2.54, 7.35, 0.26, "/ → Frontend  |  /services, /tickets, /counters, /auth, /analytics, /metrics → Backend  |  /grafana → Grafana", size=8.8, color=INK, font=FONT_MONO, align=PP_ALIGN.CENTER)

# Namespace queueiq
add_rect(s4, 0.95, 3.06, 4.95, 3.55, fill_color=IVORY, border_color=LINE, border_pt=1.2, radius=0.05)
add_text(s4, 1.12, 3.14, 3.0, 0.26, "Namespace: queueiq", size=10, color=EMERALD, bold=True, font=FONT_MONO)

add_rect(s4, 1.12, 3.48, 2.22, 1.38, fill_color=WHITE, border_color=EMERALD, border_pt=1.2, radius=0.08)
add_text(s4, 1.22, 3.58, 2.02, 0.30, "Frontend (2× Pods)", size=11, color=EMERALD, bold=True)
add_text(s4, 1.22, 3.90, 2.02, 0.85, "Nginx + React SPA\nClusterIP :80\nRollingUpdate\nStateless", size=9.5, color=MUTED, font=FONT_MONO)

add_rect(s4, 3.50, 3.48, 2.24, 1.38, fill_color=EMERALD, border_color=EMERALD_DARK, border_pt=1.2, radius=0.08)
add_text(s4, 3.60, 3.58, 2.04, 0.30, "Backend (1× Pod)", size=11, color=WHITE, bold=True)
add_text(s4, 3.60, 3.90, 2.04, 0.85, "FastAPI + Uvicorn\nNon-Root UID 1000\nStrategy: Recreate\n/health /ready /metrics", size=9.2, color=CANARY, font=FONT_MONO)

add_rect(s4, 1.12, 5.05, 2.22, 1.38, fill_color=ROSE_SOFT, border_color=ROSE, border_pt=1.2, radius=0.08)
add_text(s4, 1.22, 5.15, 2.02, 0.30, "ConfigMap & Secret", size=11, color=EMERALD, bold=True)
add_text(s4, 1.22, 5.47, 2.02, 0.85, "queueiq-config\nqueueiq-secrets\nJWT Runtime Injection\nZero Secrets in Git", size=9.2, color=INK, font=FONT_MONO)

add_rect(s4, 3.50, 5.05, 2.24, 1.38, fill_color=CANARY, border_color=EMERALD, border_pt=1.4, radius=0.08)
add_text(s4, 3.60, 5.15, 2.04, 0.30, "SQLite PVC (2 GiB)", size=11, color=EMERALD_DARK, bold=True)
add_text(s4, 3.60, 5.47, 2.04, 0.85, "queueiq-sqlite-pvc\nlocal-path RWO\n/data/queueiq.db\nWAL + Busy Timeout", size=9.2, color=INK, font=FONT_MONO)

# Namespace monitoring
add_rect(s4, 6.08, 3.06, 2.52, 3.55, fill_color=IVORY, border_color=LINE, border_pt=1.2, radius=0.05)
add_text(s4, 6.22, 3.14, 2.3, 0.26, "Namespace: monitoring", size=10, color=EMERALD, bold=True, font=FONT_MONO)

add_rect(s4, 6.22, 3.48, 2.24, 1.38, fill_color=EMERALD_SOFT, border_color=EMERALD, border_pt=1.2, radius=0.08)
add_text(s4, 6.32, 3.58, 2.04, 0.30, "Prometheus Server", size=11, color=EMERALD, bold=True)
add_text(s4, 6.32, 3.90, 2.04, 0.85, "Helm Stack\nServiceMonitor (10s)\nScrapes /metrics\n+ node-exporter", size=9.2, color=INK, font=FONT_MONO)

add_rect(s4, 6.22, 5.05, 2.24, 1.38, fill_color=EMERALD, border_color=EMERALD_DARK, border_pt=1.2, radius=0.08)
add_text(s4, 6.32, 5.15, 2.04, 0.30, "Grafana 13.3.2", size=11, color=WHITE, bold=True)
add_text(s4, 6.32, 5.47, 2.04, 0.85, "Ingress /grafana\nAuto-Provisioned CM\nQueueIQ Live Ops\nCPU/RAM + Latency", size=9.2, color=ROSE, font=FONT_MONO)

# Right column: Key Architectural Choices
add_rect(s4, 9.12, 1.52, 3.56, 5.32, fill_color=WHITE, border_color=LINE, border_pt=1.2, radius=0.05)
add_text(s4, 9.34, 1.72, 3.12, 0.36, "Design Decisions", size=16, color=EMERALD, bold=True, font=FONT_SERIF)
add_bullets(s4, 9.32, 2.18, 3.18, 4.45, [
    ("Recreate Backend:", "Prevents overlapping SQLite writers during upgrades while retaining 100% of tickets on PVC."),
    ("2× Stateless UI:", "Zero-downtime rolling updates for React/Nginx independently of the DB."),
    ("Helm Monitoring:", "Declarative kube-prometheus-stack tuned to fit smoothly within 4 GB RAM."),
    ("Reproducible IaC:", "Every VM, k3s cluster, Helm stack, and Jenkins setup scripted in infra/."),
], size=11.3, space_after=11)


# ==============================================================================
# SLIDE 5: 7-STAGE JENKINS CI/CD PIPELINE
# ==============================================================================
s5 = prs.slides.add_slide(BLANK)
add_chrome(s5, "04 • CI/CD Automation", "Automated 7-Stage Jenkins Delivery Pipeline", 5)

stages = [
    ("01", "Checkout", "GitHub Webhook"),
    ("02", "Pytest Gate", "Isolated SQLite"),
    ("03", "Vite Build", "npm ci + build"),
    ("04", "Docker Build", "Tag :<sha>"),
    ("05", "Registry Push", "Docker Hub PAT"),
    ("06", "k3s Deploy", "kubectl set image"),
    ("07", "Smoke Test", "Auto Rollback"),
]
for i, (num, title, sub) in enumerate(stages):
    sx = 0.65 + i * 1.74
    is_dark = i in (1, 5, 6)
    add_rect(s5, sx, 1.55, 1.60, 1.18, fill_color=EMERALD if is_dark else WHITE, border_color=EMERALD if is_dark else LINE, border_pt=1.3, radius=0.10)
    add_text(s5, sx + 0.1, 1.65, 1.40, 0.25, f"STAGE {num}", size=8.5, color=CANARY if is_dark else ROSE, bold=True, font=FONT_MONO)
    add_text(s5, sx + 0.1, 1.92, 1.40, 0.34, title, size=12, color=WHITE if is_dark else EMERALD, bold=True)
    add_text(s5, sx + 0.1, 2.28, 1.40, 0.34, sub, size=9, color=RGBColor(0xD8, 0xEC, 0xE2) if is_dark else MUTED, font=FONT_MONO)

# Bottom screenshots: Jenkins #5 + Docker Hub
add_picture_fit(s5, SHOTS / "08_jenkins_build.png", 0.65, 2.98, 6.25, 3.42)
add_text(s5, 0.72, 6.46, 6.1, 0.42, "Jenkins Build #5 (Green) — Auto-triggered by GitHub push webhook (commit 61f2773) with automatic kubectl rollout undo safety net.", size=9.8, color=INK, bold=True)

add_picture_fit(s5, SHOTS / "05_dockerhub_repos.png", 7.12, 2.98, 5.56, 3.42)
add_text(s5, 7.18, 6.46, 5.45, 0.42, "Docker Hub Registry (argentium0) — Published immutable commit-SHA & latest images (303 frontend pulls • 144 backend pulls).", size=9.8, color=INK, bold=True)


# ==============================================================================
# SLIDE 6: LIVE K8S CLUSTER & GRAFANA MONITORING
# ==============================================================================
s6 = prs.slides.add_slide(BLANK)
add_chrome(s6, "05 • Operations", "Live Kubernetes Cluster Health & Grafana Telemetry", 6)

add_picture_fit(s6, SHOTS / "07_k8s_cluster.jpg", 0.65, 1.55, 5.95, 4.55)
add_rect(s6, 0.65, 6.18, 5.95, 0.68, fill_color=WHITE, border_color=LINE, border_pt=1.0, radius=0.08)
add_text(s6, 0.80, 6.26, 5.65, 0.54, "Azure k3s Cluster: 1 Backend + 2 Frontend pods, Traefik Ingress, 2 GiB local-path PVC Bound, and 5 Monitoring pods — all Running with 0 restarts.", size=10, color=INK)

add_picture_fit(s6, SHOTS / "04_grafana_dashboard.png", 6.82, 1.55, 5.86, 4.55)
add_rect(s6, 6.82, 6.18, 5.86, 0.68, fill_color=EMERALD, radius=0.08)
add_text(s6, 6.97, 6.26, 5.56, 0.54, "Grafana 13.3 (/grafana): Live Prometheus scrapes — 3 open counters, 1.5 req/s spike, 9.6 ms p95 API latency, ~86 MB resident memory.", size=10, color=WHITE)


# ==============================================================================
# SLIDE 7: TESTING & LOCUST BENCHMARK
# ==============================================================================
s7 = prs.slides.add_slide(BLANK)
add_chrome(s7, "06 • Reliability & QA", "Automated Pytest Suite & Measured Locust Load Benchmark", 7)

kpis = [
    ("3,379", "TOTAL REQUESTS", EMERALD),
    ("0.00%", "FAILURE RATE (0 ERRORS)", ROSE),
    ("19 ms", "MEDIAN LATENCY (P50)", EMERALD),
    ("56 ms", "95TH PERCENTILE (P95)", ROSE),
]
for i, (num, lbl, acc) in enumerate(kpis):
    kx = 0.65 + i * 3.06
    add_rect(s7, kx, 1.55, 2.86, 1.18, fill_color=WHITE, border_color=LINE, border_pt=1.0, radius=0.08)
    add_rect(s7, kx, 1.55, 2.86, 0.08, fill_color=acc, radius=0)
    add_text(s7, kx + 0.18, 1.72, 2.50, 0.55, num, size=27, color=EMERALD, bold=True, font=FONT_MONO)
    add_text(s7, kx + 0.18, 2.32, 2.50, 0.28, lbl, size=9, color=MUTED, bold=True)

# Left: Locust chart
add_picture_fit(s7, LOCUST / "total_requests_per_second_1796061595.412.png", 0.65, 2.95, 7.20, 3.88)

# Right: Pytest + Endpoint summary
add_rect(s7, 8.08, 2.95, 4.60, 3.88, fill_color=WHITE, border_color=LINE, border_pt=1.0, radius=0.06)
add_text(s7, 8.28, 3.12, 4.2, 0.35, "Verified Quality Gates (6/6 PASS)", size=14, color=EMERALD, bold=True, font=FONT_SERIF)
add_bullets(s7, 8.26, 3.55, 4.24, 3.15, [
    ("10-Thread Concurrency:", "10/10 unique tokens under simultaneous SQLite joins."),
    ("Strict FIFO & RBAC:", "Verified sequential claiming, JWT roles, cancel & skip."),
    ("Sustained Load:", "18.04 req/s across /display (2,057 reqs) and /tickets writes (73 reqs)."),
    ("Zero Lock Contention:", "0 SQLITE_BUSY or 5xx failures across entire stress test."),
], size=11, space_after=8)


# ==============================================================================
# SLIDE 8: SECURITY, CHALLENGES & LIVE DEMO PLAN
# ==============================================================================
s8 = prs.slides.add_slide(BLANK)
add_chrome(s8, "07 • Security & Demo", "Security Hardening, Challenges Solved & Live Demo Flow", 8)

# Left: Security + Challenges
add_rect(s8, 0.65, 1.55, 6.20, 2.50, fill_color=WHITE, border_color=LINE, border_pt=1.0, radius=0.06)
add_text(s8, 0.88, 1.70, 5.8, 0.34, "Security & Privacy Controls", size=15, color=EMERALD, bold=True, font=FONT_SERIF)
add_bullets(s8, 0.86, 2.10, 5.8, 1.85, [
    ("Least-Privilege Pods:", "Non-root UID 1000 + allowPrivilegeEscalation: false."),
    ("Zero Secrets in Git:", "K8s Secrets, Jenkins PAT credentials, hardened .gitignore."),
    ("Perimeter & Privacy:", "SSH key-only VM auth, Azure NSG rules, Zero-PII /display."),
], size=11, space_after=6)

add_rect(s8, 0.65, 4.25, 6.20, 2.58, fill_color=WHITE, border_color=ROSE, border_pt=1.2, radius=0.06)
add_text(s8, 0.88, 4.40, 5.8, 0.34, "Production Challenges Conquered", size=15, color=EMERALD, bold=True, font=FONT_SERIF)
add_bullets(s8, 0.86, 4.80, 5.8, 1.92, [
    ("WSL2 Disk & Layer Fix:", "Moved 2.9 GB VHDX to D: + python:3.11-slim-bullseye."),
    ("Azure Policy & SKU:", "Dynamic eastasia provisioning with multi-SKU fallback."),
    ("4 GB VM Co-Location:", "2 GB swap + Jenkins -Xmx512m + Prometheus memory caps."),
], size=11, space_after=6)

# Right: Live Demo Script
add_rect(s8, 7.12, 1.55, 5.56, 5.28, fill_color=EMERALD, border_color=EMERALD_DARK, border_pt=1.5, radius=0.06)
add_text(s8, 7.40, 1.78, 5.0, 0.32, "LIVE VIVA DEMONSTRATION", size=10, color=CANARY, bold=True, font=FONT_MONO)
add_text(s8, 7.40, 2.12, 5.0, 0.44, "4-Step Live Walkthrough", size=20, color=WHITE, bold=True, font=FONT_SERIF)

demo_steps = [
    ("1. Multi-Device QR Check-In", "Open https://queueiq-app.eastasia.cloudapp.azure.com on 2 phones → generate tokens & observe live queue depth."),
    ("2. Operator Call & Turn Alert", "Log in at /#operator → Call Next → watch Calling Board & student turn alert trigger live."),
    ("3. Admin SLA & Grafana Sync", "Open /#admin & /grafana → inspect live clearance forecast, RPS spikes & 9.6 ms latency."),
    ("4. DevOps Self-Healing & CI/CD", "Delete backend pod (tickets survive via PVC) + show Jenkins Build #5 GitHub push trigger."),
]
for i, (st, sd) in enumerate(demo_steps):
    sy = 2.74 + i * 0.96
    add_rect(s8, 7.38, sy, 5.04, 0.82, fill_color=EMERALD_DARK, border_color=RGBColor(0x2B, 0x86, 0x5B), border_pt=0.8, radius=0.12)
    add_text(s8, 7.54, sy + 0.08, 4.72, 0.28, st, size=11.5, color=CANARY, bold=True)
    add_text(s8, 7.54, sy + 0.36, 4.72, 0.42, sd, size=9.8, color=WHITE)


# ==============================================================================
# SLIDE 9: TEAM CONTRIBUTIONS & Q&A
# ==============================================================================
s9 = prs.slides.add_slide(BLANK)
add_chrome(s9, "08 • Team & Q&A", "Individual Contributions & Thank You", 9)

team_rows = [
    ("Muhammad Abdullah (FA23-BCS-051)", "argentium0", "Backend FastAPI/SQLite WAL engine, atomic FIFO dispatch, Prometheus metrics, PR integration (#1–#4)."),
    ("Mahnoor Sardar (FA23-BCS-054)", "mahnoor-sardar", "React/Vite scaffold, REST client, Student Portal, QR Check-In, Digital Concierge Pass & UI/UX."),
    ("Syed Hanzala Abid (FA23-BCS-112)", "ghazi235", "Operator Desk Console, live timer, Zero-PII Public Calling Board & Admin Capacity Dashboard."),
    ("Abdul Ahad (FA23-BCS-005)", "ksn21471-spec", "Dockerfiles, Azure VM IaC, k3s manifests & PVC, Helm Prometheus/Grafana & Jenkins CI/CD."),
    ("Abdur Rehman Jadoon (FA23-BCS-006)", "QA & Docs Lead", "Pytest 10-thread concurrency suite, Locust load benchmark (3,379 reqs), security audit & report."),
]
for i, (name, handle, work) in enumerate(team_rows):
    ry = 1.54 + i * 0.86
    add_rect(s9, 0.65, ry, 12.03, 0.74, fill_color=WHITE, border_color=LINE, border_pt=1.0, radius=0.08)
    add_rect(s9, 0.65, ry, 0.10, 0.74, fill_color=EMERALD if i % 2 == 0 else ROSE, radius=0)
    add_text(s9, 0.90, ry + 0.08, 4.2, 0.30, name, size=12, color=EMERALD_DARK, bold=True, font=FONT_SERIF)
    add_text(s9, 0.90, ry + 0.39, 4.2, 0.25, handle, size=9.5, color=MUTED, font=FONT_MONO)
    add_text(s9, 5.20, ry + 0.14, 7.30, 0.48, work, size=11, color=INK)

# Bottom Q&A banner
add_rect(s9, 0.65, 5.98, 12.03, 0.88, fill_color=EMERALD, radius=0.12)
add_text(s9, 0.95, 6.14, 6.0, 0.52, "Thank You — Questions & Live Demo", size=21, color=WHITE, bold=True, font=FONT_SERIF)
add_text(s9, 6.2, 6.14, 6.2, 0.52, "https://queueiq-app.eastasia.cloudapp.azure.com  •  github.com/argentium0/QueueIQ", size=10.2, color=CANARY, bold=True, font=FONT_MONO, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)

prs.save(str(OUT_PPTX))
print(f"Saved {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes)")
