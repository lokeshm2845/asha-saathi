# ASHA Saathi

**Voice-and-Vision Offline AI Copilot for Antenatal & Child Home Visits**
Built for **EY Techathon 7.0 · Challenge II: AI for every worker (Problem Statement 2)**

**Live Demo:** [asha-saathi-ey.vercel.app](https://asha-saathi-ey.vercel.app/) ([ASHA App](https://asha-saathi-ey.vercel.app/app/) · [PHC Dashboard](https://asha-saathi-ey.vercel.app/dashboard/))  
**GitHub Repository:** [github.com/lokeshm2845/asha-saathi](https://github.com/lokeshm2845/asha-saathi)

| Team | Members | College |
|---|---|---|
| **Vertex Victors** | **Lokesh Magare** (Team Leader, B.Tech Computer Engineering, 3rd Year)<br>**Parth Bhoi** (Team Member, B.Tech Computer Science, 3rd Year) | SVKM's NMIMS MPSTME, Shirpur |

> **Decision Support Only:** ASHA Saathi structures field observations, checks evidence completeness, flags MoHFW-grounded risk cues, and prepares a review-ready Task Dossier. Final clinical decisions always rest with the ANM / PHC Medical Officer.

---

## Key Features

- **Offline-first PWA (`/app/`):** Works without cellular connectivity during rural home visits; records stay in `localStorage` and auto-sync when online.
- **Multilingual & code-mixed extraction:** Understands **Marathi, Hindi (including Devanagari digits and `बटा`), Hinglish, and English** notes, including negations (e.g., `sujan nahi`, `सूज नाही`).
- **Evidence linking:** Every extracted field (`BP`, `Hb`, `MUAC`, `weight`, `gestWeeks`, danger signs) links back to its exact supporting quote in the transcript.
- **On-device vision quality check:** HTML5 `<canvas>` analyzes attached photos for **blur (Laplacian variance sharpness), darkness/overexposure, and low resolution** before submission.
- **Configurable protocol & contradiction checks:** Both the app and backend share `backend/protocols/asha_anc_visit.json`, checking mandatory fields (`pregnant` vs `child`), physiological ranges, and 4 contradictions (`DENIAL_VS_HIGHBP`, `WEEKS_REGRESSED`, `HB_IMPLAUSIBLE_JUMP`, `SAM_BUT_EATING`).
- **Authority-boundary guardrails:** Deterministically detects and refuses prescription/dosage and diagnosis/clearance requests, escalating them to the Medical Officer / ANM.
- **PHC Medical Officer Dashboard (`/dashboard/`):** Live risk queue sorted `RED → AMBER → GREEN`, readiness badges (`READY` / `NOT READY`), village summary, alert log, referral status tracking, and a structured **Task Dossier modal** with JSON export.

---

## System Architecture

```mermaid
flowchart LR
    subgraph EDGE["1. Edge: ASHA Phone (Offline PWA)"]
        A["Voice / Text Note<br/>(MR · HI · EN · Hinglish)"] --> C["Deterministic Engine<br/>(web/shared/engine.js)"]
        B["Photo Evidence<br/>(Canvas Blur & Light QC)"] --> D["Task Dossier Builder"]
        C --> D
        D --> E["localStorage<br/>Offline Queue"]
    end

    subgraph API["2. Backend API (FastAPI + Protocol)"]
        F["POST /api/sync"]
        G["GET /api/protocol<br/>(asha_anc_visit.json)"]
        H["POST /api/validate"]
        I["GET /api/cases & /api/summary"]
        J["GET /api/dossier/{id}"]
        DB[("SQLite (local)<br/>Neon Postgres (prod)")]
        F --> DB
        DB --> I
        DB --> J
    end

    subgraph PHC["3. Expert Review: PHC Dashboard"]
        K["Live High-Risk Queue<br/>(RED / AMBER / GREEN)"]
        L["Readiness Badges<br/>& Alert Log"]
        M["Dossier Modal &<br/>JSON Export"]
    end

    E -- "Auto-sync when online" --> F
    G -. "Shared rules" .-> C
    I --> K
    I --> L
    J --> M
```

**Core design principle:** Deterministic validation, contradiction detection, and authority-boundary guardrails are kept strictly separate from speech recognition so noisy audio can never alter a medical threshold or fabricate an observation.

---

## Technology Stack

| Layer | Technologies | Purpose |
|---|---|---|
| **Frontend / Field App** | HTML5, CSS3, Vanilla JavaScript, Progressive Web App (Manifest + Service Worker) | Lightweight, installable mobile app with offline `localStorage` queue |
| **Voice & Vision** | Web Speech API (`mr-IN` / `hi-IN` / `en-IN`), Web SpeechSynthesis API, HTML5 Canvas | Hands-free speech capture, read-aloud Hindi alerts, and on-device Laplacian blur/brightness QC |
| **Rule & Protocol Engine** | JSON Protocol (`asha_anc_visit.json`), Shared JS module (`web/shared/engine.js`) | Multilingual extraction, negation handling, evidence quote linking, contradiction detection, authority refusal |
| **Backend & API** | Python 3.10+, FastAPI, Pydantic, Uvicorn | REST API serving sync, validation, dossier generation, and static frontend |
| **Database** | SQLite (local), Neon Serverless PostgreSQL (`psycopg`) | Zero-setup local dev; persistent cloud DB via `DATABASE_URL` |
| **Deployment** | Vercel (`vercel.json` + `api/index.py` ASGI adapter) | HTTPS hosting required for PWA installation and microphone access |
| **Testing & Evaluation** | Node.js built-in test runner (`node --test`), custom benchmark (`tools/evaluate.js`) | Automated unit/protocol tests and rule-consistency evaluation |

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Health check and active database mode |
| `GET` | `/api/protocol` | Returns the shared task protocol JSON (`asha_anc_visit.json`) |
| `POST` | `/api/sync` | Syncs offline beneficiaries and visits; logs RED alerts |
| `POST` | `/api/validate` | Checks missing evidence, range rules, and contradictions |
| `GET` | `/api/cases` | Latest visit per beneficiary with readiness & photo/authority flags |
| `GET` | `/api/summary` | KPI totals, village risk breakdown, and recent alert log |
| `GET` | `/api/dossier/{visit_id}` | Structured task-completion dossier with evidence & audit trail |
| `PATCH` | `/api/visits/{visit_id}` | Updates referral status (`New`, `Called`, `Reached PHC`, `Closed`) |
| `POST` | `/api/demo/reset` | Resets demo database records |

---

## Project Structure

```text
asha-saathi/
├── api/index.py                        # Vercel serverless ASGI entry point
├── backend/
│   ├── main.py                         # FastAPI server (SQLite / Postgres)
│   ├── demo_seed.json                  # Fictional demo cases for dashboard
│   └── protocols/
│       └── asha_anc_visit.json         # Single-source-of-truth task protocol
├── web/
│   ├── index.html                      # Landing page launcher
│   ├── shared/engine.js                # Extraction, evidence links, validation & guardrails
│   ├── app/                            # ASHA offline PWA (index, app.js, app.css, sw.js)
│   └── dashboard/                      # PHC Medical Officer dashboard & dossier modal
├── tests/
│   ├── engine.test.js                  # Extraction, negation & risk rule tests
│   └── protocol.test.js                # Readiness, contradiction, evidence & authority tests
├── tools/
│   ├── evaluate.js                     # Rule-consistency benchmark (48 synthetic cases)
│   └── seed_demo.js                    # Seeds fictional demo visits into running server
├── DEMO_SCRIPT.md                      # 3-minute live demo walkthrough
├── requirements.txt                    # Python dependencies
├── run.bat                             # One-click Windows launcher
└── vercel.json                         # Vercel routing & bundling config
```

---

## Quick Start (Local)

Requires **Python 3.10+** (and **Node.js** for tests/demo seeding).

```bat
run.bat
```

Or manually:

```bash
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open in **Chrome or Edge**:
- Landing page: `http://localhost:8000/`
- ASHA mobile app: `http://localhost:8000/app/`
- PHC Medical Officer dashboard: `http://localhost:8000/dashboard/`

Seed fictional demo visits (while the server is running):

```bash
node tools/seed_demo.js
```

---

## Testing & Evaluation

```bash
node --test tests/
node tools/evaluate.js
```

| Metric | Result |
|---|---|
| Automated unit & protocol tests | **23 / 23 passed** |
| Rule-consistency exact match | **48 / 48 (100.0%)** |
| RED sensitivity (missed RED = 0) | **22 / 22 (100.0%)** |
| On-device compute speed | **0.017 ms / visit** (20,000 runs) |

---

## Deploy on Vercel

1. Import this repository at [vercel.com/new](https://vercel.com/new) (Framework Preset: **Other**, no build command).
2. `vercel.json` routes traffic through `api/index.py` and bundles `backend/` and `web/`.
3. *(Recommended)* Go to **Storage → Create → Neon (Postgres) → Connect** so the app and dashboard share persistent data across instances, then redeploy.
4. `SEED_DEMO` defaults to `1` on Vercel so fictional demo visits load automatically on an empty database.
