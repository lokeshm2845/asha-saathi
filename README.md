# ASHA Saathi — Voice-and-Vision Offline AI Copilot

**EY Techathon 7.0 · Challenge II: AI for every worker**
Team **Vertex Victors** · SVKM's NMIMS MPSTME Shirpur
- **Team Leader:** Lokesh Magare (B.Tech Computer Engineering, 3rd Year)
- **Team Member:** Parth Bhoi (B.Tech Computer Science, 3rd Year)

ASHA Saathi helps India's ASHA workers complete checklist-driven antenatal and child home visits using **Marathi, Hindi, Hinglish, or English voice notes** plus **photo evidence with on-device blur/lighting quality checks**, validates every visit against a configurable protocol (`backend/protocols/asha_anc_visit.json`), detects **missing or contradictory observations**, refuses **out-of-authority requests** (prescriptions / diagnosis / safety certification), and generates a **review-ready Task Dossier** for the PHC Medical Officer / ANM.

> **Authority boundary:** Decision support only. ASHA Saathi never makes a medical diagnosis, prescribes medication, or declares a case safe. The final clinical decision rests with the ANM / Medical Officer.

## Parts

| Part | URL | Who uses it |
|---|---|---|
| Landing page | `/` | Quick launcher for demo & judges |
| ASHA mobile app (installable PWA, offline-first) | `/app/` | ASHA worker on her phone |
| PHC Medical Officer dashboard | `/dashboard/` | Medical Officer / ANM reviewing synced dossiers |

## Run Locally

Requires Python 3.10+ (and Node.js for tests/evaluation/seeding).

```bat
run.bat
```

Or manually:

```bash
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Open http://localhost:8000/app/ and http://localhost:8000/dashboard/ in **Chrome or Edge** (for microphone voice input).

Seed fictional demo cases into the dashboard (while server is running):

```bash
node tools/seed_demo.js
```

Run tests & evaluation:

```bash
node --test tests/
node tools/evaluate.js
```

## Key Capabilities (EY Techathon 7.0 · PS-2)

- **Guided checklist**: shows live captured vs missing evidence (`BP`, `Hb`, `Weeks`, `Transcript` for pregnant women; `MUAC`, `Weight`, `Transcript` for children).
- **Multilingual / code-mixed extraction**: parses Marathi, Hindi (including Devanagari digits and `बटा`), Hinglish, and English visit notes, including negation (`sujan nahi`, `सूज नाही`).
- **Evidence linking**: every extracted field links back to its exact `source` (`transcript`) and matched quote span.
- **Vision evidence quality check**: on-device `<canvas>` Laplacian variance sharpness + brightness + resolution check flags **blurred, too dark, overexposed, or low-resolution** photos and prompts retake.
- **Protocol validation & contradictions**: checks mandatory fields by beneficiary type (`pregnant` vs `child`), physiological ranges, and contradictions (`DENIAL_VS_HIGHBP`, `WEEKS_REGRESSED`, `HB_IMPLAUSIBLE_JUMP`, `SAM_BUT_EATING`).
- **Authority-boundary refusal**: deterministically catches requests for medicine/dosages or diagnosis/safety clearance and displays a bilingual refusal + MO/ANM escalation banner.
- **Offline-first sync**: visits stay in `localStorage` when offline and automatically sync to `/api/sync` when back online.
- **Structured Task Dossier**: viewable in both the ASHA app and the PHC dashboard modal, printable, and downloadable as JSON.

## Honest Limits (State Clearly to Judges)

- Prototype speech-to-text uses the browser's Web Speech API (requires internet). Typed input, sample chips, extraction, validation, blur check, and dossier generation all work **100% offline**. Roadmap replaces STT with on-device **AI4Bharat IndicConformer**.
- Evaluation (48/48 = 100%) measures **rule consistency on synthetic visit notes**, not clinical validation (which requires doctor-labelled real cases).
- SMS alerts are logged in the dashboard DB; production integrates an SMS/WhatsApp gateway (MSG91 / Twilio).
- No authentication/encryption yet; all data is fictional demo data.

## Submission Files

- Pitch deck: `submission/EY_Techathon_7.0_ASHA_Saathi_Pitch.pptx`
- Jury & teammate explanation guide: `submission/JURY_AND_TEAM_GUIDE.md`
- Live demo script: `DEMO_SCRIPT.md`
