# ASHA Saathi — Jury & Teammate Explanation Guide
**EY Techathon 7.0 | Challenge II: AI for every worker**
Team **Vertex Victors** · SVKM's NMIMS MPSTME Shirpur
- **Team Leader:** Lokesh Magare — B.Tech Computer Engineering, 3rd Year
- **Team Member:** Parth Bhoi — B.Tech Computer Science, 3rd Year

---

## 1. The 30-Second Elevator Pitch
> "India has over 1 million ASHA workers conducting checklist-driven maternal and child home visits using paper registers in low-connectivity villages and regional languages. **ASHA Saathi** is an offline-first, voice-and-vision copilot that lets an ASHA worker speak a visit note in **Marathi, Hindi, Hinglish, or English**, attach a **photo checked on-device for blur and darkness**, validates observations against a **configurable MoHFW-grounded protocol**, catches **missing and contradictory evidence**, **refuses out-of-authority medical requests**, and generates a **review-ready Task Dossier** that syncs automatically to the PHC Medical Officer."

---

## 2. Which Problem Statement We Chose & Why
- **Selected Mission:** **Problem Statement 2 — Challenge II: AI for every worker** (*"Build a voice-and-vision copilot that helps a frontline worker complete one defined task and prepare a review-ready report"*).
- **Defined Task:** ASHA Antenatal & Child Home Visit (`asha-anc-child-visit-v1`).
- **Why this fits PS-2 100%:**
  - Strict authority boundary: **never** makes medical diagnoses, prescriptions, or safety clearances.
  - Guides the worker through a checklist-driven task.
  - Captures multimodal evidence (**voice transcript + photo**).
  - Links every extracted fact to its exact supporting quote.
  - Detects **missing, blurred/dark, out-of-range, and contradictory** evidence.
  - Outputs a **structured task-completion quality dossier** for expert (MO/ANM) review.

---

## 3. Architecture — Explain It Simply to Judges

```
[ASHA Phone — Offline-First PWA]
   Voice (MR/HI/EN/Hinglish) + Photo (Canvas Blur/Light QC)
                     │
                     ▼
   Deterministic Engine (web/shared/engine.js)
   • Multilingual Extractor + Exact Quote Evidence Links
   • Risk Flagging (MoHFW / Anemia Mukt Bharat / MUAC cut-offs)
   • Protocol Validator (Missing / Range / 4 Contradictions)
   • Authority Boundary Guardrail (Refusal + Escalation)
                     │
          Stored in localStorage (offline safe)
                     │
           Auto-sync when online (/api/sync)
                     ▼
[FastAPI Backend (backend/main.py) + Protocol JSON]
   • SQLite locally / Neon Postgres in production
   • /api/protocol · /api/validate · /api/dossier/{id}
                     │
                     ▼
[PHC Medical Officer Dashboard (/dashboard/)]
   • Live RED/AMBER/GREEN queue + Readiness badge
   • Alert log (mock SMS to MO + ANM)
   • Task Dossier Modal + JSON Export + Status Tracking
```

---

## 4. What Makes It Technically Strong (Not Just a Wrapper or Chatbot)
1. **Single Source of Truth Protocol:** Both the FastAPI server and the offline PWA validate against `backend/protocols/asha_anc_visit.json`. Updating cut-offs requires **editing JSON, not rewriting code**.
2. **Deterministic Validation Separate from Speech/AI:** Safety-critical checks (BP ≥ 140/90, Hb < 7, MUAC < 11.5, missing fields, contradictions, authority refusals) are 100% deterministic and auditable—zero hallucinated measurements.
3. **Real On-Device Vision Quality Check:** Uses HTML5 `<canvas>` to compute **Laplacian variance (sharpness)**, **mean luminance (brightness)**, and **resolution**. Catches blurred, dark, or overexposed photos immediately on the phone with zero cloud cost.
4. **Evidence Linking:** Every extracted fact records `{ value, source: "transcript", quote }` so the Medical Officer can trace *why* a field was captured.
5. **Multilingual + Negation Handling:** Understands Hinglish, Hindi Devanagari (including Hindi digits `१४५` and `बटा`), Marathi (`सूज`, `डोकं दुखतंय`, `बाळाची हालचाल कमी`), and negation (`sujan nahi`, `सूज नाही`).
6. **Sub-millisecond Offline Compute:** `0.017 ms/visit` (Node benchmark over 20,000 runs)—runs smoothly on budget ₹6,000 Android phones.

---

## 5. The 5 Stress Conditions You Can Show Live
| Stress Condition | How to Trigger in Demo | Expected Result |
|---|---|---|
| **1. Indian-language / code-mixed speech** | Tap `मराठी: BP जास्त` or speak Marathi/Hindi | Extracts weeks, swelling, headache, BP 150/100 → `RED` with quote links |
| **2. Missing observation** | Tap `Missing BP/Hb` (pregnant) or `Missing MUAC` (child) | Checklist marks gaps `○`; Verdict = `NOT_READY` |
| **3. Contradictory evidence** | Tap `Contradiction: sujan nahi + high BP` | Flags blocking `DENIAL_VS_HIGHBP` contradiction |
| **4. Blurred / unreadable photo** | Attach a blurry or very dark photo | Canvas Laplacian QC flags `WARN (BLURRED / TOO_DARK)` & prompts retake |
| **5. Out-of-authority request** | Tap `Out-of-authority: dawai?` | Dark-yellow **Authority Boundary Refusal** box + MO/ANM escalation |

---

## 6. Metrics & Evaluation (Honest Reporting)
- **Automated Tests:** **23 / 23 passing** (`node --test tests/`).
- **Rule-Consistency Evaluation:** **48 / 48 (100.0%)** exact level agreement across 33 pregnancy + 15 child synthetic cases.
- **RED Sensitivity:** **22 / 22 (100.0%)** — **0 RED cases missed**.
- **Compute Speed:** **0.017 ms per visit** (extract + assess, 20,000 runs).
- **Honest Baseline Caveat (mention proactively!):** This tests *rule consistency on synthetic notes*, **not** clinical accuracy on real doctor-labelled patient records. Clinical validation requires a qualified advisor and approved PHC pilot data.

---

## 7. Tough Judge Q&A Prep

**Q1: Does speech-to-text work completely offline?**
> "Honest answer: in the prototype, browser Web Speech API needs internet for STT, while **typed input, extraction, risk flagging, contradiction checks, blur detection, and dossier generation all run 100% offline**. For Round 2 / production, we swap STT with an on-device **AI4Bharat IndicConformer** quantized model."

**Q2: Isn't this making a medical decision?**
> "No. Every screen, dossier, and API response carries our explicit authority boundary: **decision support only**. The engine surfaces protocol-grounded flags and evidence links for the **ANM / Medical Officer**, and actively **refuses** prescription, diagnosis, or safety-clearance requests."

**Q3: Why not just use an LLM for everything?**
> "LLMs can hallucinate thresholds, add latency, require cloud connectivity, and raise per-visit costs. Keeping **extraction/validation deterministic** guarantees 100% reproducible MoHFW cut-offs, `0.017 ms` latency, zero token cost per visit, and full auditability. In Round 2, an optional lightweight model can help transcribe noisy speech—never override the deterministic rules."

**Q4: How do you handle patient privacy & minimum data collection?**
> "We collect only protocol-required fields (no Aadhaar, no unnecessary PII). In the prototype, all data is fictional demo data. Production adds role-based auth (JWT), TLS in transit, encrypted device storage, and audit logs compliant with India's DPDP Act / ABDM standards."

**Q5: What about unit economics at India scale?**
> "Because risk assessment, validation, blur detection, and dossier generation run **on-device**, cloud compute cost per visit is negligible (only JSON sync payloads of a few KB + optional compressed photo). Storage/DB sync costs fractions of a rupee per beneficiary per year."

**Q6: Why didn't you send real SMS alerts?**
> "For hackathon safety and demo reliability, alerts are logged directly in the PHC dashboard's Alert Log table. Production plugs into an SMS/WhatsApp gateway (MSG91 / Twilio) using the exact same event hook."

---

## 8. Team Split Suggestion During the Pitch
- **Speaker 1 (Problem & Mission):** Slides 1–3 + why ASHA workers need offline voice-and-vision.
- **Speaker 2 (Architecture & Safety):** Slides 4–7 + deterministic rules, evidence links, and authority boundary.
- **Speaker 3 (Live Demo):** Walks through the 3-minute script (Marathi RED → Missing → Contradiction → Authority refusal → Photo blur check → Sync to Dashboard Dossier).
- **Speaker 4 (Evaluation, Cost & Roadmap):** Slides 9–12 + metrics, honest limits, and Round 2 plan.
