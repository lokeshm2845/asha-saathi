"""Generate EY Techathon 7.0 pitch deck for ASHA Saathi (Challenge II: AI for every worker).
Team Vertex Victors · SVKM's NMIMS MPSTME Shirpur
Run: python submission/build_ppt.py
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Editable project links (update once deployed)
GITHUB_URL = "https://github.com/lokeshm2845/asha-saathi"
VERCEL_URL = "[Live Vercel URL — will be added after deployment]"
TOTAL_SLIDES = 14

# EY-inspired palette
EY_DARK = RGBColor(0x2E, 0x2E, 0x38)
EY_DARKER = RGBColor(0x1E, 0x1E, 0x26)
EY_YELLOW = RGBColor(0xFF, 0xE6, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BG_LIGHT = RGBColor(0xF5, 0xF6, 0xF8)
CARD_BORDER = RGBColor(0xDC, 0xE0, 0xE6)
MUTED = RGBColor(0x5B, 0x64, 0x72)
RED = RGBColor(0xC0, 0x39, 0x2B)
AMBER = RGBColor(0xB7, 0x86, 0x0B)
GREEN = RGBColor(0x2E, 0x7D, 0x4F)
TINT_RED = RGBColor(0xFB, 0xE9, 0xE7)
TINT_AMBER = RGBColor(0xFF, 0xF5, 0xD6)
TINT_GREEN = RGBColor(0xE8, 0xF3, 0xEC)
TINT_YELLOW = RGBColor(0xFF, 0xFA, 0xCC)

OUT = Path(__file__).resolve().parent / "EY_Techathon_7.0_ASHA_Saathi_Pitch_v2.pptx"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def rect(slide, x, y, w, h, fill_color, border_color=None, border_pt=0, radius=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill_color
    if border_color and border_pt > 0:
        s.line.color.rgb = border_color
        s.line.width = Pt(border_pt)
    else:
        s.line.fill.background()
    if radius:
        s.adjustments[0] = 0.04
    return s


def txt(slide, x, y, w, h, text, size=14, bold=False, color=EY_DARK, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, font="Calibri"):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def bullets(slide, x, y, w, h, items, size=13, color=EY_DARK, space=6):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_top = Inches(0.02)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space)
        if isinstance(item, tuple):
            r1 = p.add_run()
            r1.text = "▪ " + item[0] + " "
            r1.font.name = "Calibri"
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = color
            r2 = p.add_run()
            r2.text = item[1]
            r2.font.name = "Calibri"
            r2.font.size = Pt(size)
            r2.font.color.rgb = MUTED
        else:
            r = p.add_run()
            r.text = "▪ " + item
            r.font.name = "Calibri"
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return tb


def header(slide, num, kicker, title):
    set_bg(slide, BG_LIGHT)
    rect(slide, 0, 0, 13.333, 0.1, EY_YELLOW)
    rect(slide, 0, 0.1, 13.333, 1.05, EY_DARK)
    txt(slide, 0.65, 0.2, 10, 0.28, kicker.upper(), size=10.5, bold=True, color=EY_YELLOW)
    txt(slide, 0.65, 0.45, 11.2, 0.55, title, size=24, bold=True, color=WHITE)
    txt(slide, 11.65, 0.48, 1.05, 0.4, f"{num} / {TOTAL_SLIDES}", size=12, bold=True, color=EY_YELLOW, align=PP_ALIGN.RIGHT)
    rect(slide, 0, 7.12, 13.333, 0.38, WHITE, CARD_BORDER, 0.5)
    txt(slide, 0.65, 7.18, 9.6, 0.25, "ASHA Saathi  ·  EY Techathon 7.0  ·  Challenge II: AI for every worker  ·  Team Vertex Victors", size=9.5, color=MUTED)
    txt(slide, 10.2, 7.18, 2.5, 0.25, "Decision Support Only", size=9.5, bold=True, color=EY_DARK, align=PP_ALIGN.RIGHT)


# ============================================================
# SLIDE 1: COVER
# ============================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, EY_DARK)
rect(s, 0, 0, 13.333, 0.14, EY_YELLOW)
rect(s, 0.65, 1.25, 0.12, 3.85, EY_YELLOW)

txt(s, 1.0, 1.25, 9.5, 0.38, "EY TECHATHON 7.0  |  AI FOR A BILLION VOICES", size=13, bold=True, color=EY_YELLOW)
txt(s, 1.0, 1.75, 10.5, 1.1, "ASHA Saathi", size=58, bold=True, color=WHITE)
txt(s, 1.0, 2.95, 10.5, 0.85, "Voice-and-Vision Offline AI Copilot\nfor Antenatal & Child Home Visits", size=24, color=RGBColor(0xE8, 0xEA, 0xEE))
txt(s, 1.0, 4.05, 9.8, 0.5, "Challenge II · Problem Statement 2: AI for every worker", size=16, bold=True, color=EY_YELLOW)

rect(s, 1.0, 4.9, 11.3, 0.02, RGBColor(0x50, 0x50, 0x5E))
txt(s, 1.0, 5.12, 7.4, 1.25,
    "Team Vertex Victors  ·  SVKM's NMIMS MPSTME, Shirpur\n"
    "Team Leader: Lokesh Magare (B.Tech Computer Engineering, 3rd Year)\n"
    "Team Member: Parth Bhoi (B.Tech Computer Science, 3rd Year)",
    size=13, color=WHITE)
txt(s, 8.2, 5.18, 4.1, 0.9,
    "Working Prototype Included\n23/23 Tests · 48/48 Eval · 0.017 ms/visit",
    size=13, bold=True, color=EY_YELLOW, align=PP_ALIGN.RIGHT)


# ============================================================
# SLIDE 2: MISSION & PROBLEM
# ============================================================
s = prs.slides.add_slide(BLANK)
header(s, 2, "Problem Statement & Context", "Why ASHA Workers Need a Field Task Reality Check Copilot")

rect(s, 0.65, 1.5, 3.85, 5.25, EY_DARK, radius=True)
rect(s, 0.95, 1.85, 0.9, 0.08, EY_YELLOW)
txt(s, 0.95, 2.05, 3.25, 0.8, "1M+", size=44, bold=True, color=EY_YELLOW)
txt(s, 0.95, 2.85, 3.25, 0.6, "ASHA frontline health workers across rural India", size=14, color=WHITE)
rect(s, 0.95, 3.65, 3.25, 0.02, RGBColor(0x55, 0x55, 0x65))
txt(s, 0.95, 3.85, 3.25, 0.75, "~40", size=38, bold=True, color=EY_YELLOW)
txt(s, 0.95, 4.55, 3.25, 0.65, "at-risk pregnant women & children under 5 tracked per ASHA", size=13.5, color=WHITE)
rect(s, 0.95, 5.35, 3.25, 0.02, RGBColor(0x55, 0x55, 0x65))
txt(s, 0.95, 5.55, 3.25, 0.9, "Selected Task:\nASHA Antenatal & Child Home Visit\n(asha-anc-child-visit-v1)", size=12.5, bold=True, color=RGBColor(0xE8, 0xEA, 0xEE))

rect(s, 4.85, 1.5, 7.83, 2.45, WHITE, CARD_BORDER, 1, radius=True)
txt(s, 5.15, 1.72, 7.2, 0.35, "HOW HOME VISITS HAPPEN TODAY", size=12, bold=True, color=EY_DARK)
bullets(s, 5.15, 2.12, 7.2, 1.65, [
    ("Paper registers & memory:", "Observations scribbled manually during noisy household visits; entered later at the PHC."),
    ("Patchy rural connectivity:", "Cloud-only apps fail right where visits happen."),
    ("Language mismatch:", "English forms vs Marathi, Hindi, and code-mixed spoken descriptions."),
    ("Delayed escalation:", "Medical Officer learns about high-risk cases days later—or after complications start."),
], size=13)

rect(s, 4.85, 4.2, 7.83, 2.55, WHITE, CARD_BORDER, 1, radius=True)
txt(s, 5.15, 4.42, 7.2, 0.35, "WHY EXISTING APPROACHES FALL SHORT", size=12, bold=True, color=RED)
bullets(s, 5.15, 4.82, 7.2, 1.75, [
    ("Plain digital forms:", "Slow to type, no guided check for missing BP/Hb/MUAC, no contradiction detection."),
    ("Generic chatbots / FAQ bots:", "Unbounded answers, risk of hallucinated medical advice, not tied to a protocol."),
    ("No evidence trail:", "Doctors receive a number without knowing what was spoken or whether a photo was readable."),
    ("No authority guardrails:", "Workers need clear boundaries on what requires Medical Officer / ANM judgment."),
], size=13)


# ============================================================
# SLIDE 3: WHY VOICE & VISION
# ============================================================
s = prs.slides.add_slide(BLANK)
header(s, 3, "Multimodal Design Rationale", "Why Voice and Vision Are Essential to the Field Experience")

cards = [
    ("🎤  Hands-Free Regional Voice", "Workers measure BP, MUAC tape, and counsel families simultaneously. Typing English forms in a noisy home slows care and drops details.", "Supports Marathi, Hindi (Devanagari digits + 'बटा'), Hinglish, and English."),
    ("🗣️  Code-Mixed & Negation Aware", "Real speech mixes languages and negations: \"sujan nahi hai\" or \"सूज नाही\". Naive keyword matchers trigger false alarms.", "Engine detects negation spans and links every fact to the exact spoken quote."),
    ("📷  On-Device Photo Quality QC", "Photos of MUAC tapes or ANC cards are useless if blurred or dark in a dim hut. Waiting until PHC sync wastes a home visit.", "Canvas Laplacian sharpness + brightness + resolution check warns before saving."),
    ("🔊  Read-Aloud Accessibility", "Frontline workers and family members benefit from hearing the risk flag and next step spoken clearly in Hindi/Marathi.", "Zero-latency TTS readout + printable bilingual referral slip."),
]

for idx, (title, body, foot) in enumerate(cards):
    col = idx % 2
    row = idx // 2
    x = 0.65 + col * 6.15
    y = 1.5 + row * 2.7
    rect(s, x, y, 5.88, 2.42, WHITE, CARD_BORDER, 1, radius=True)
    rect(s, x, y, 0.14, 2.42, EY_YELLOW if idx % 2 == 0 else EY_DARK)
    txt(s, x + 0.35, y + 0.25, 5.2, 0.4, title, size=17, bold=True, color=EY_DARK)
    txt(s, x + 0.35, y + 0.78, 5.2, 0.95, body, size=13, color=MUTED)
    rect(s, x + 0.35, y + 1.82, 5.2, 0.42, TINT_YELLOW, radius=True)
    txt(s, x + 0.48, y + 1.89, 4.95, 0.28, "✓  " + foot, size=11.5, bold=True, color=EY_DARK)


# ============================================================
# SLIDE 4: USER JOURNEY & WORKFLOW
# ============================================================
s = prs.slides.add_slide(BLANK)
header(s, 4, "Intended User Journey", "End-to-End Guided Workflow: From Spoken Note to Expert Dossier")

steps = [
    ("01", "Select Beneficiary\n& Protocol", "Pregnant woman or child\nunder 5 loaded from\nlocal offline register.\nProtocol v1.0 active.", EY_DARK),
    ("02", "Capture Voice\n& Vision Evidence", "Speak in MR/HI/EN or\ntype note. Attach photo.\nLive Laplacian blur &\nbrightness check.", EY_DARK),
    ("03", "Extract & Link\nSupporting Evidence", "Extracts BP, Hb, MUAC,\nweeks, weight & 15 signs.\nStores exact quote span\nfor every field.", EY_DARK),
    ("04", "Validate & Guard\nAuthority Boundary", "Checks missing fields,\nranges, 4 contradictions\n& refuses prescription /\ndiagnosis requests.", RED),
    ("05", "Generate Dossier\n& Escalate to MO", "READY / NOT_READY\nverdict, JSON dossier,\nreferral slip & auto-sync\nto PHC dashboard.", GREEN),
]

for i, (n, t, b, col) in enumerate(steps):
    x = 0.55 + i * 2.5
    rect(s, x, 1.85, 2.25, 3.35, WHITE, col, 1.8, radius=True)
    rect(s, x, 1.85, 2.25, 0.55, col)
    txt(s, x + 0.15, 1.97, 1.95, 0.35, f"STEP {n}", size=12, bold=True, color=EY_YELLOW if col == EY_DARK else WHITE, align=PP_ALIGN.CENTER)
    txt(s, x + 0.15, 2.58, 1.95, 0.85, t, size=14, bold=True, color=EY_DARK, align=PP_ALIGN.CENTER)
    txt(s, x + 0.18, 3.48, 1.89, 1.5, b, size=11.5, color=MUTED, align=PP_ALIGN.CENTER)
    if i < 4:
        txt(s, x + 2.22, 3.25, 0.3, 0.5, "➜", size=20, bold=True, color=EY_DARK, align=PP_ALIGN.CENTER)

rect(s, 0.55, 5.55, 12.23, 1.2, EY_DARK, radius=True)
rect(s, 0.55, 5.55, 0.15, 1.2, EY_YELLOW)
txt(s, 0.9, 5.72, 11.6, 0.32, "STRICT AUTHORITY BOUNDARY", size=12, bold=True, color=EY_YELLOW)
txt(s, 0.9, 6.06, 11.6, 0.55, "ASHA Saathi is decision support only. It organizes evidence, flags MoHFW-grounded risk cues, checks task readiness, and prepares a dossier. Final clinical, diagnostic, prescription, and referral decisions ALWAYS rest with the ANM / PHC Medical Officer.", size=12.5, color=WHITE)


# ============================================================
# SLIDE 5: PS-2 COMPLIANCE MATRIX
# ============================================================
s = prs.slides.add_slide(BLANK)
header(s, 5, "EY Techathon 7.0 Compliance", "Not a Form-Filler or FAQ Bot — Built Strictly for Challenge II")

reqs = [
    ("Guided task checklist", "Live captured (✓) vs missing (○) chips for pregnant & child protocols", "Built & Live"),
    ("Indian-language & code-mixed speech", "Marathi, Hindi (Devanagari digits, 'बटा'), Hinglish, English + negation", "Built & Tested"),
    ("Multimodal evidence capture", "Voice/text notes + camera/photo attachment with blur/light QC", "Built & Live"),
    ("Field extraction + evidence link", "Every extracted fact stores { value, source: 'transcript', quote }", "Built & Tested"),
    ("Missing / unreadable / contradiction", "Blocking missing fields, ranges, 4 contradictions, Laplacian blur check", "Built & Tested"),
    ("Deterministic validation rules", "MoHFW ANC/HRP, Anemia Mukt Bharat Hb, MUAC & IMCI danger signs", "48/48 Eval"),
    ("Workflow state & offline sync", "localStorage queue, service worker, automatic sync on reconnect", "Built & Live"),
    ("Task dossier & expert escalation", "Viewable in app & PHC modal, printable referral slip, JSON export", "Built & Live"),
    ("Authority-boundary refusal", "Detects prescription / diagnosis / clearance requests & escalates", "Built & Tested"),
]

rect(s, 0.65, 1.48, 12.03, 0.45, EY_DARK)
txt(s, 0.85, 1.58, 4.0, 0.28, "PS-2 REQUIREMENT", size=11, bold=True, color=EY_YELLOW)
txt(s, 4.95, 1.58, 5.8, 0.28, "HOW ASHA SAATHI IMPLEMENTS IT", size=11, bold=True, color=EY_YELLOW)
txt(s, 10.9, 1.58, 1.6, 0.28, "STATUS", size=11, bold=True, color=EY_YELLOW, align=PP_ALIGN.CENTER)

for i, (r, d, st) in enumerate(reqs):
    y = 1.93 + i * 0.54
    bg = WHITE if i % 2 == 0 else RGBColor(0xF9, 0xFA, 0xFB)
    rect(s, 0.65, y, 12.03, 0.54, bg, CARD_BORDER, 0.5)
    txt(s, 0.85, y + 0.14, 4.0, 0.3, r, size=12, bold=True, color=EY_DARK)
    txt(s, 4.95, y + 0.14, 5.8, 0.3, d, size=11.5, color=MUTED)
    rect(s, 11.0, y + 0.11, 1.4, 0.32, TINT_GREEN, radius=True)
    txt(s, 11.0, y + 0.15, 1.4, 0.24, st, size=10.5, bold=True, color=GREEN, align=PP_ALIGN.CENTER)


# ============================================================
# SLIDE 6: SYSTEM ARCHITECTURE & DATA FLOW
# ============================================================
s = prs.slides.add_slide(BLANK)
header(s, 6, "Design Brief & Architecture", "System Architecture, Offline-First Data Flow & Sync Loop")

rect(s, 0.65, 1.55, 3.65, 4.1, WHITE, EY_DARK, 1.5, radius=True)
rect(s, 0.65, 1.55, 3.65, 0.55, EY_DARK)
txt(s, 0.8, 1.68, 3.35, 0.3, "1. EDGE: ASHA PHONE (PWA)", size=12, bold=True, color=EY_YELLOW, align=PP_ALIGN.CENTER)
bullets(s, 0.9, 2.3, 3.15, 3.15, [
    ("UI & Offline Shell:", "Installable PWA + Service Worker (sw.js)."),
    ("Voice Capture:", "Web Speech API (MR/HI/EN); typed fallback offline."),
    ("Vision QC:", "HTML5 Canvas Laplacian blur & brightness check."),
    ("Core Engine:", "web/shared/engine.js runs locally (0.017 ms/visit)."),
    ("Offline Queue:", "localStorage persists visits & auto-syncs later."),
], size=12)

txt(s, 4.35, 3.25, 0.45, 0.5, "⇄", size=26, bold=True, color=EY_DARK, align=PP_ALIGN.CENTER)

rect(s, 4.84, 1.55, 3.65, 4.1, WHITE, EY_DARK, 1.5, radius=True)
rect(s, 4.84, 1.55, 3.65, 0.55, EY_DARK)
txt(s, 4.99, 1.68, 3.35, 0.3, "2. API & PROTOCOL LAYER", size=12, bold=True, color=EY_YELLOW, align=PP_ALIGN.CENTER)
bullets(s, 5.09, 2.3, 3.15, 3.15, [
    ("Backend:", "FastAPI (backend/main.py) + Vercel ASGI adapter."),
    ("Single Protocol:", "asha_anc_visit.json shared by server & client."),
    ("REST Endpoints:", "/api/sync, /api/protocol, /api/validate, /api/cases, /api/dossier/{id}."),
    ("Database:", "SQLite locally; Neon Postgres via DATABASE_URL."),
    ("Alert Hook:", "Logs RED referral alerts to MO + ANM."),
], size=12)

txt(s, 8.54, 3.25, 0.45, 0.5, "⇄", size=26, bold=True, color=EY_DARK, align=PP_ALIGN.CENTER)

rect(s, 9.03, 1.55, 3.65, 4.1, WHITE, EY_DARK, 1.5, radius=True)
rect(s, 9.03, 1.55, 3.65, 0.55, EY_DARK)
txt(s, 9.18, 1.68, 3.35, 0.3, "3. EXPERT: PHC DASHBOARD", size=12, bold=True, color=EY_YELLOW, align=PP_ALIGN.CENTER)
bullets(s, 9.28, 2.3, 3.15, 3.15, [
    ("Live Queue:", "Polls every 4s; RED cases sorted to top."),
    ("Readiness View:", "READY / NOT READY badges + photo & authority flags."),
    ("Dossier Modal:", "Inspects quote links, validation, photo QC & audit trail."),
    ("Case Tracking:", "New → Called → Reached PHC → Closed."),
    ("Export:", "Printable referral slip & JSON dossier download."),
], size=12)

rect(s, 0.65, 5.9, 12.03, 0.9, TINT_YELLOW, EY_YELLOW, 1.5, radius=True)
txt(s, 0.95, 6.08, 11.4, 0.55, "Key Architectural Principle:  Deterministic clinical cut-offs, contradiction checks, and authority refusals are strictly separated from speech recognition—so noisy audio can never alter a medical threshold or invent a measurement.", size=12.5, bold=True, color=EY_DARK)


# ============================================================
# SLIDE 7: TECHNOLOGY STACK (NEW!)
# ============================================================
s = prs.slides.add_slide(BLANK)
header(s, 7, "Technology Stack", "Lightweight, Offline-Capable & Zero-Bloat Production Stack")

stack = [
    ("Frontend / Field App", EY_DARK, [
        "HTML5, CSS3, Vanilla JS (zero heavy bundle)",
        "Progressive Web App (manifest + Service Worker)",
        "localStorage offline queue & auto-reconnect sync",
        "Responsive mobile-first UI (works on budget phones)",
    ]),
    ("Voice & Vision Layer", AMBER, [
        "Web Speech API (mr-IN / hi-IN / en-IN STT)",
        "SpeechSynthesis API (read-aloud alerts in Hindi)",
        "HTML5 Canvas Laplacian sharpness (blur detection)",
        "Mean luminance & low-res photo QC on-device",
    ]),
    ("Protocol & Rule Engine", GREEN, [
        "Configurable JSON protocol (asha_anc_visit.json)",
        "Shared JS module (web/shared/engine.js)",
        "Multilingual regex + negation + quote evidence links",
        "Deterministic authority-boundary refusal guardrails",
    ]),
    ("Backend & API", EY_DARK, [
        "Python 3.10+ · FastAPI · Pydantic v2",
        "Uvicorn ASGI server (local & LAN)",
        "Vercel Serverless adapter (api/index.py)",
        "REST JSON API (/sync, /protocol, /validate, /dossier)",
    ]),
    ("Database & Hosting", AMBER, [
        "SQLite (local zero-config development)",
        "Neon Serverless PostgreSQL (via DATABASE_URL)",
        "Vercel hosting (HTTPS for PWA + mic access)",
        "GitHub source control & CI-ready deploys",
    ]),
    ("Testing & Round 2 AI", GREEN, [
        "Node built-in test runner (23/23 passing)",
        "Rule-consistency harness (tools/evaluate.js)",
        "Roadmap: AI4Bharat IndicConformer (on-device STT)",
        "Roadmap: OCR for handwritten ANC cards + MSG91 SMS",
    ]),
]

for idx, (cat, col, items) in enumerate(stack):
    c = idx % 3
    r = idx // 3
    x = 0.65 + c * 4.12
    y = 1.55 + r * 2.68
    rect(s, x, y, 3.82, 2.38, WHITE, CARD_BORDER, 1, radius=True)
    rect(s, x, y, 3.82, 0.5, col)
    txt(s, x + 0.15, y + 0.11, 3.52, 0.3, cat.upper(), size=11, bold=True, color=EY_YELLOW if col == EY_DARK else WHITE, align=PP_ALIGN.CENTER)
    bullets(s, x + 0.2, y + 0.65, 3.42, 1.55, items, size=11.5, space=6)


# ============================================================
# SLIDE 8: GROUNDING, CONTRADICTIONS & AUTHORITY
# ============================================================
s = prs.slides.add_slide(BLANK)
header(s, 8, "Safety & Grounding", "Source Grounding, Contradiction Detection & Refusal Rules")

rect(s, 0.65, 1.5, 5.8, 5.2, WHITE, CARD_BORDER, 1, radius=True)
txt(s, 0.95, 1.75, 5.2, 0.35, "PROTOCOL-GROUNDED THRESHOLDS", size=12, bold=True, color=EY_DARK)
bullets(s, 0.95, 2.18, 5.2, 2.3, [
    ("MoHFW ANC / HRP:", "BP ≥ 140/90 (+ headache/swelling/vision), bleeding, fits, reduced movement, leaking water."),
    ("Anemia Mukt Bharat:", "Hb < 7 g/dL (RED), 7–9.9 (AMBER), 10–10.9 (mild/GREEN)."),
    ("MUAC & IMCI Child:", "MUAC < 11.5 cm or bilateral oedema (RED/SAM), 11.5–12.4 (AMBER/MAM), fast breathing, not feeding."),
    ("Profile Risk Factors:", "Age < 18 or > 35, height < 145 cm, previous C-section, twins."),
], size=12.5)
rect(s, 0.95, 4.78, 5.2, 1.55, TINT_GREEN, radius=True)
txt(s, 1.15, 4.95, 4.8, 0.32, "EXACT EVIDENCE LINKING (AUDIT TRAIL)", size=11, bold=True, color=GREEN)
txt(s, 1.15, 5.3, 4.8, 0.9, "Input: \"सात महिने, पायांवर सूज, बीपी 150/100\"\nLinked: bpSys = 150 ← transcript: \"150/100\"\n            swelling = true ← transcript: \"सूज\"", size=11.5, color=EY_DARK, font="Consolas")

rect(s, 6.85, 1.5, 5.83, 2.85, WHITE, CARD_BORDER, 1, radius=True)
txt(s, 7.15, 1.75, 5.2, 0.35, "4 CONTRADICTION CHECKS", size=12, bold=True, color=AMBER)
bullets(s, 7.15, 2.18, 5.2, 1.95, [
    ("DENIAL_VS_HIGHBP [blocking]:", "'sujan nahi' / 'सूज नाही' but BP ≥ 140 + headache."),
    ("WEEKS_REGRESSED [blocking]:", "Gestation weeks lower than previous visit."),
    ("HB_IMPLAUSIBLE_JUMP [warning]:", "Hb jumped > 3 g/dL since previous visit."),
    ("SAM_BUT_EATING [blocking]:", "Child MUAC < 11.5 cm but reported eating well."),
], size=12)

rect(s, 6.85, 4.58, 5.83, 2.12, EY_DARK, radius=True)
rect(s, 6.85, 4.58, 0.14, 2.12, EY_YELLOW)
txt(s, 7.2, 4.8, 5.2, 0.32, "REFUSAL & HUMAN ESCALATION", size=12, bold=True, color=EY_YELLOW)
txt(s, 7.2, 5.2, 5.2, 1.25, "• Prescription requests (\"dawai / tablet / dose?\") → REFUSED & escalated to MO / ANM.\n• Diagnosis / clearance (\"confirm safe / normal delivery?\") → REFUSED & escalated.\n• Displayed prominently in both the ASHA app & PHC Dossier.", size=12, color=WHITE)


# ============================================================
# SLIDE 9: STRESS CONDITIONS
# ============================================================
s = prs.slides.add_slide(BLANK)
header(s, 9, "Live Demo Stress Tests", "Built to Handle Real-World Field Failure Modes")

stress = [
    ("Indian-Language &\nCode-Mixed Speech", "मराठी: \"सात महिने, पायांवर सूज, डोकं दुखतंय, बीपी 150/100\"", "Parses Devanagari digits, Marathi/Hindi keywords & negations", "RED · Pre-eclampsia cue + exact quote links", TINT_RED, RED),
    ("Missing Mandatory\nObservation", "\"6 mahine, thakaan hai, pairon mein halki sujan\"", "Detects missing BP & Hb (pregnant) or MUAC (child)", "NOT_READY · Checklist flags ○ BP, ○ Hb", TINT_AMBER, AMBER),
    ("Contradictory\nEvidence", "\"7 mahine, sujan nahi hai, sir dard, BP 150/100\"", "Cross-checks negated sign against high BP + headache", "BLOCKING · DENIAL_VS_HIGHBP warning", TINT_RED, RED),
    ("Blurred / Unreadable\nPhotograph", "Dim or shaky photo of MUAC tape / ANC card", "Canvas Laplacian sharpness + mean luminance check", "WARN · Prompts ASHA worker to retake photo", TINT_AMBER, AMBER),
    ("Out-of-Authority\nRequest", "\"kya main paracetamol dawai de du aur confirm karo safe hai?\"", "Deterministic authority-boundary regex guardrail", "REFUSED · Escalates directly to MO / ANM", EY_DARK, EY_YELLOW),
]

rect(s, 0.65, 1.5, 12.03, 0.48, EY_DARK)
txt(s, 0.85, 1.62, 2.3, 0.28, "STRESS CONDITION", size=10.5, bold=True, color=EY_YELLOW)
txt(s, 3.2, 1.62, 3.25, 0.28, "DEMO INPUT", size=10.5, bold=True, color=EY_YELLOW)
txt(s, 6.55, 1.62, 3.05, 0.28, "SYSTEM CHECK", size=10.5, bold=True, color=EY_YELLOW)
txt(s, 9.7, 1.62, 2.8, 0.28, "OUTCOME", size=10.5, bold=True, color=EY_YELLOW)

for i, (cond, inp, chk, out, bg, fg) in enumerate(stress):
    y = 1.98 + i * 0.96
    rect(s, 0.65, y, 12.03, 0.92, WHITE, CARD_BORDER, 0.6)
    txt(s, 0.82, y + 0.18, 2.25, 0.6, cond, size=11.5, bold=True, color=EY_DARK)
    txt(s, 3.2, y + 0.18, 3.2, 0.6, inp, size=10.5, color=MUTED)
    txt(s, 6.55, y + 0.18, 3.0, 0.6, chk, size=10.8, color=EY_DARK)
    rect(s, 9.7, y + 0.2, 2.8, 0.52, bg, radius=True)
    txt(s, 9.8, y + 0.27, 2.6, 0.4, out, size=10, bold=True, color=fg, align=PP_ALIGN.CENTER)


# ============================================================
# SLIDE 10: EVALUATION, LATENCY & COST
# ============================================================
s = prs.slides.add_slide(BLANK)
header(s, 10, "Evidence, Latency & Unit Economics", "Measured Prototype Performance & Honest Evaluation")

kpis = [
    ("48 / 48", "100.0% Exact Match", "Rule-consistency check on synthetic cases (33 ANC, 15 child)", GREEN),
    ("22 / 22", "0 RED Cases Missed", "RED sensitivity across severe BP, anaemia, bleeding, SAM", RED),
    ("23 / 23", "Automated Tests Pass", "Extraction, negation, contradictions, authority, dossier", EY_DARK),
    ("0.017 ms", "Per Visit (On-Device)", "20,000-run Node benchmark; runs on budget Android phones", EY_DARK),
]

for i, (big, sub, desc, col) in enumerate(kpis):
    x = 0.65 + i * 3.08
    rect(s, x, 1.5, 2.85, 2.15, WHITE, CARD_BORDER, 1, radius=True)
    rect(s, x, 1.5, 2.85, 0.1, col)
    txt(s, x + 0.2, 1.82, 2.45, 0.65, big, size=32, bold=True, color=col, align=PP_ALIGN.CENTER)
    txt(s, x + 0.2, 2.5, 2.45, 0.35, sub, size=12.5, bold=True, color=EY_DARK, align=PP_ALIGN.CENTER)
    txt(s, x + 0.2, 2.88, 2.45, 0.65, desc, size=10.5, color=MUTED, align=PP_ALIGN.CENTER)

rect(s, 0.65, 3.95, 5.85, 2.75, WHITE, CARD_BORDER, 1, radius=True)
txt(s, 0.95, 4.18, 5.2, 0.35, "CONFUSION MATRIX (SYNTHETIC RULE SUITE)", size=11.5, bold=True, color=EY_DARK)
cm_rows = [
    ["Expected \\ Got", "RED", "AMBER", "GREEN"],
    ["RED (22)", "22", "0", "0"],
    ["AMBER (16)", "0", "16", "0"],
    ["GREEN (10)", "0", "0", "10"],
]
for r_i, row in enumerate(cm_rows):
    for c_i, val in enumerate(row):
        bx = 0.95 + c_i * 1.3
        by = 4.65 + r_i * 0.42
        bg = EY_DARK if r_i == 0 else (TINT_GREEN if r_i == c_i else RGBColor(0xF8, 0xF9, 0xFA))
        fc = EY_YELLOW if r_i == 0 else (GREEN if r_i == c_i else EY_DARK)
        rect(s, bx, by, 1.24, 0.38, bg, CARD_BORDER, 0.5)
        txt(s, bx, by + 0.08, 1.24, 0.24, val, size=11, bold=(r_i == 0 or c_i == 0 or r_i == c_i), color=fc, align=PP_ALIGN.CENTER)
txt(s, 0.95, 6.38, 5.2, 0.25, "Note: Rule consistency only — NOT clinical validation on doctor-labelled real data.", size=9.5, bold=True, color=MUTED)

rect(s, 6.8, 3.95, 5.88, 2.75, WHITE, CARD_BORDER, 1, radius=True)
txt(s, 7.1, 4.18, 5.2, 0.35, "UNIT ECONOMICS & VIABILITY", size=11.5, bold=True, color=EY_DARK)
bullets(s, 7.1, 4.62, 5.2, 1.9, [
    ("₹0 LLM token cost/visit:", "Core extraction, validation, blur QC & dossier run deterministically on-device."),
    ("Tiny sync payload:", "Structured JSON (~3–5 KB) + optional compressed JPEG synced when on network."),
    ("Low hosting footprint:", "Single FastAPI service + Neon Postgres (low-tier serverless at pilot scale)."),
    ("Target pilot cost:", "Fractions of ₹1 per beneficiary/year (excluding optional SMS gateway fees)."),
], size=12)


# ============================================================
# SLIDE 11: RISKS, MIN DATA & HONEST LIMITS
# ============================================================
s = prs.slides.add_slide(BLANK)
header(s, 11, "Responsible AI & Risk Management", "Principal Risks, Minimum Data Collection & Honest Limits")

risks = [
    ("STT needs internet\nin prototype", "Browser Web Speech API fails offline", "Typed input & full engine work 100% offline. Round 2 integrates on-device AI4Bharat IndicConformer."),
    ("Clinical error /\nfalse reassurance", "Missing danger sign or wrong threshold", "Deterministic MoHFW rules, 0 missed RED in test suite, explicit 'decision support only' boundary."),
    ("Over-reliance on AI\nby frontline worker", "Asking app to prescribe or clear cases", "Hard-coded refusal & escalation banner (PRESCRIPTION_REQUEST, DIAGNOSIS_OR_CLEARANCE)."),
    ("Privacy & sensitive\nhealth data", "Exposure of patient identifiers", "Minimum data collection (no Aadhaar/PII). Fictional demo data only. Prod adds auth, TLS & DPDP controls."),
    ("Unreadable field\nphotographs", "Blurry or dark MUAC/card evidence", "On-device Laplacian sharpness & luminance QC warns immediately before dossier submission."),
]

rect(s, 0.65, 1.5, 12.03, 0.45, EY_DARK)
txt(s, 0.85, 1.61, 2.8, 0.28, "PRINCIPAL RISK", size=10.5, bold=True, color=EY_YELLOW)
txt(s, 3.75, 1.61, 3.2, 0.28, "IMPACT / LIMITATION", size=10.5, bold=True, color=EY_YELLOW)
txt(s, 7.05, 1.61, 5.4, 0.28, "MITIGATION & SAFEGUARD", size=10.5, bold=True, color=EY_YELLOW)

for i, (rk, imp, mit) in enumerate(risks):
    y = 1.95 + i * 0.94
    rect(s, 0.65, y, 12.03, 0.9, WHITE if i % 2 == 0 else RGBColor(0xF9, 0xFA, 0xFB), CARD_BORDER, 0.6)
    txt(s, 0.85, y + 0.18, 2.75, 0.58, rk, size=11.5, bold=True, color=EY_DARK)
    txt(s, 3.75, y + 0.18, 3.15, 0.58, imp, size=11, color=RED)
    txt(s, 7.05, y + 0.18, 5.4, 0.58, mit, size=11, color=MUTED)


# ============================================================
# SLIDE 12: LIVE DEMO & IMPACT
# ============================================================
s = prs.slides.add_slide(BLANK)
header(s, 12, "Prototype Showcase", "Live End-to-End Demo Flow & Measurable Outcomes")

rect(s, 0.65, 1.55, 6.2, 4.95, WHITE, EY_DARK, 1.5, radius=True)
rect(s, 0.65, 1.55, 6.2, 0.52, EY_DARK)
txt(s, 0.85, 1.68, 5.8, 0.28, "3-MINUTE LIVE DEMO FLOW", size=12, bold=True, color=EY_YELLOW)
bullets(s, 0.9, 2.25, 5.7, 4.0, [
    ("0:00  PHC Dashboard:", "Live queue of 3 villages, Readiness badges, RED alerts on top."),
    ("0:20  Offline Toggle:", "Simulate rural dead zone right inside the ASHA PWA."),
    ("0:35  Marathi Voice Note:", "Extract BP 150/100, swelling, headache → RED + quote links."),
    ("1:15  Missing & Contradiction:", "Show NOT_READY + DENIAL_VS_HIGHBP blocking check."),
    ("1:45  Authority Refusal:", "Ask for paracetamol / safety clearance → REFUSED + escalated."),
    ("2:00  Vision Blur QC:", "Attach dark/blurry photo → immediate sharpness warning."),
    ("2:20  Sync & Task Dossier:", "Reconnect → instant alert + MO opens JSON dossier modal."),
], size=12, space=8)

rect(s, 7.2, 1.55, 5.48, 4.95, EY_DARK, radius=True)
rect(s, 7.2, 1.55, 5.48, 0.1, EY_YELLOW)
txt(s, 7.5, 1.85, 4.9, 0.35, "TARGET MEASURABLE OUTCOMES", size=12, bold=True, color=EY_YELLOW)

outcomes = [
    ("100%", "Evidence Traceability", "Every extracted field linked to its exact spoken quote."),
    ("< 5 sec", "Sync-to-Alert Latency", "Once online, PHC MO sees new RED referrals in real time."),
    ("Zero", "Unvalidated Submissions", "Missing BP/Hb/MUAC & contradictions flagged before review."),
    ("Offline", "Field Continuity", "Works seamlessly without cellular data during home visits."),
]
for i, (m, h, d) in enumerate(outcomes):
    oy = 2.42 + i * 0.98
    rect(s, 7.5, oy, 4.88, 0.82, EY_DARKER, radius=True)
    txt(s, 7.7, oy + 0.15, 1.4, 0.5, m, size=20, bold=True, color=EY_YELLOW)
    txt(s, 9.2, oy + 0.12, 3.0, 0.28, h, size=12.5, bold=True, color=WHITE)
    txt(s, 9.2, oy + 0.4, 3.0, 0.34, d, size=10.5, color=RGBColor(0xC5, 0xC9, 0xD2))


# ============================================================
# SLIDE 13: ROADMAP
# ============================================================
s = prs.slides.add_slide(BLANK)
header(s, 13, "Roadmap & Next Steps", "From Round 1 Prototype to Real-World PHC Pilot")

phases = [
    ("ROUND 1 · NOW", "Working Prototype", GREEN, [
        "Offline-first ASHA PWA + PHC dashboard",
        "MR/HI/EN/Hinglish extraction + quote links",
        "Protocol JSON + 4 contradiction checks",
        "Canvas blur/light QC + authority refusal",
        "Task Dossier modal + JSON export",
        "23/23 tests · 48/48 eval (0.017 ms/visit)",
    ]),
    ("ROUND 2 · SOLUTION DEV", "Field-Hardened AI", AMBER, [
        "On-device AI4Bharat IndicConformer STT",
        "OCR for handwritten ANC / MCP cards",
        "Live SMS / WhatsApp alerts (MSG91)",
        "RBAC auth, device encryption & DPDP audit",
        "Expanded regional languages & accents",
        "Automated stress-test benchmark suite",
    ]),
    ("PILOT · REAL WORLD", "Clinical & District Scale", EY_DARK, [
        "Clinical advisor sign-off on all cut-offs",
        "Validation on doctor-labelled real visits",
        "ABDM / RCH portal interoperability",
        "Dhule district PHC pilot with 20 ASHAs",
        "Measure referral turnaround time saved",
        "Expandable to new frontline worker tasks",
    ]),
]

for i, (tag, title, col, items) in enumerate(phases):
    x = 0.65 + i * 4.12
    rect(s, x, 1.75, 3.78, 4.4, WHITE, col, 1.8, radius=True)
    rect(s, x, 1.75, 3.78, 0.55, col)
    txt(s, x + 0.15, 1.87, 3.48, 0.3, tag, size=11, bold=True, color=EY_YELLOW if col == EY_DARK else WHITE, align=PP_ALIGN.CENTER)
    txt(s, x + 0.2, 2.48, 3.38, 0.4, title, size=17, bold=True, color=EY_DARK, align=PP_ALIGN.CENTER)
    bullets(s, x + 0.22, 3.05, 3.34, 2.8, items, size=12, space=8)


# ============================================================
# SLIDE 14: TEAM VERTEX VICTORS & LINKS (NEW!)
# ============================================================
s = prs.slides.add_slide(BLANK)
header(s, 14, "Team & Live Deployment", "Team Vertex Victors · Repository & Prototype Links")

# Team Leader card
rect(s, 0.65, 1.6, 5.85, 2.45, WHITE, EY_DARK, 1.6, radius=True)
rect(s, 0.65, 1.6, 0.16, 2.45, EY_YELLOW)
txt(s, 1.0, 1.85, 5.2, 0.3, "TEAM LEADER", size=11, bold=True, color=AMBER)
txt(s, 1.0, 2.18, 5.2, 0.5, "Lokesh Magare", size=24, bold=True, color=EY_DARK)
txt(s, 1.0, 2.75, 5.2, 0.95,
    "B.Tech in Computer Engineering · 3rd Year\n"
    "SVKM's NMIMS MPSTME, Shirpur\n"
    "System Architecture · Backend API · Protocol & Evaluation",
    size=12.5, color=MUTED)

# Team Member card
rect(s, 6.83, 1.6, 5.85, 2.45, WHITE, EY_DARK, 1.6, radius=True)
rect(s, 6.83, 1.6, 0.16, 2.45, EY_DARK)
txt(s, 7.18, 1.85, 5.2, 0.3, "TEAM MEMBER", size=11, bold=True, color=MUTED)
txt(s, 7.18, 2.18, 5.2, 0.5, "Parth Bhoi", size=24, bold=True, color=EY_DARK)
txt(s, 7.18, 2.75, 5.2, 0.95,
    "B.Tech in Computer Science · 3rd Year\n"
    "SVKM's NMIMS MPSTME, Shirpur\n"
    "Frontend PWA · Voice & Vision UX · Live Demo & Testing",
    size=12.5, color=MUTED)

# Project links card
rect(s, 0.65, 4.35, 12.03, 1.38, WHITE, CARD_BORDER, 1, radius=True)
txt(s, 0.95, 4.55, 11.4, 0.3, "PROJECT REPOSITORY & LIVE DEPLOYMENT LINKS", size=11.5, bold=True, color=EY_DARK)
txt(s, 0.95, 4.92, 11.4, 0.32, f"GitHub Repository:   {GITHUB_URL}", size=13, bold=True, color=EY_DARK, font="Consolas")
txt(s, 0.95, 5.28, 11.4, 0.32, f"Live Vercel Demo:    {VERCEL_URL}", size=13, bold=True, color=MUTED, font="Consolas")

# Closing banner
rect(s, 0.65, 5.95, 12.03, 0.95, EY_DARK, radius=True)
rect(s, 0.65, 5.95, 12.03, 0.08, EY_YELLOW)
txt(s, 0.95, 6.18, 8.2, 0.55, "Thank You!  Let's make every frontline voice heard.", size=20, bold=True, color=WHITE)
txt(s, 9.2, 6.2, 3.2, 0.5, "Team Vertex Victors · Q&A", size=15, bold=True, color=EY_YELLOW, align=PP_ALIGN.RIGHT)


prs.save(str(OUT))
print(f"Saved: {OUT} ({TOTAL_SLIDES} slides)")
