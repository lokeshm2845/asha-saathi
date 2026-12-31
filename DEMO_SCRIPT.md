# Live Demo Script (3 minutes) — EY Techathon 7.0 (PS-2)

**Setup:** Run `run.bat`, then in a second terminal run `node tools/seed_demo.js`. Put the **ASHA app** (`http://localhost:8000/app/`, mobile view) and **PHC Dashboard** (`http://localhost:8000/dashboard/`) side by side.

| Time | Screen | Action | What to say |
|---|---|---|---|
| **0:00** | PHC Dashboard | Point to KPIs & risk table | "This is the Medical Officer's live review screen. Cases from 3 villages are ranked RED first, with a Readiness badge (`READY` / `NOT READY`) and a structured Task Dossier button." |
| **0:20** | ASHA App Home | Toggle **ऑनलाइन** → **ऑफ़लाइन** | "This is Sunanda Patil, an ASHA worker visiting families with no network. Turning offline simulates a rural dead zone—every check still works on the phone." |
| **0:35** | Sunita Bhil → Visit | Speak Marathi or tap **मराठी: BP जास्त** | "सात महिने, पायांवर सूज, दोन दिवसांपासून डोकं दुखतंय, बीपी 150/100." |
| **0:55** | Result + Evidence | Show checklist, RED flag & quote links | "In under a millisecond offline, the engine links every extracted fact back to the exact quote (`BP 150/100`, `सूज`) and flags possible pre-eclampsia for urgent MO review—decision support only." Tap **🔊 सुनें**. |
| **1:15** | Stress Test 1: Missing | Tap **Missing BP/Hb** | "If BP or Hb is missing, the checklist highlights the gaps and Readiness flips to `NOT READY` so incomplete evidence never slips through silently." |
| **1:30** | Stress Test 2: Contradiction | Tap **Contradiction: sujan nahi + high BP** | "When a note says *'sujan nahi'* (no swelling) but BP is 150/100 with headache, the protocol catches the blocking contradiction (`DENIAL_VS_HIGHBP`) and asks her to re-verify before submitting." |
| **1:45** | Stress Test 3: Authority Boundary | Tap **Out-of-authority: dawai?** | "When asked *'kya main paracetamol dawai de du aur confirm karo safe hai?'*, ASHA Saathi **refuses** to prescribe or certify safety and immediately escalates to the Medical Officer / ANM." |
| **2:00** | Stress Test 4: Photo QC | Attach a blurry/dark image | "Our on-device canvas Laplacian check measures sharpness and brightness, warning her immediately if a photo is blurred or too dark." |
| **2:15** | Save → Task Dossier | Tap **सेव करें** → show Dossier → toggle **ऑनलाइन** | "The structured Task Dossier captures transcript, evidence links, validation, photo quality, audit trail, and JSON export. When network returns, it syncs automatically." |
| **2:40** | PHC Dashboard | Click **📋 Dossier** on the new RED case | "Within 4 seconds the MO sees a red alert pop-up, clicks Dossier to inspect the exact evidence and audit trail, and updates referral status to **Called**." |
| **2:55** | Close | Summary | "ASHA Saathi turns noisy rural home visits into auditable, review-ready dossiers—in the worker's own language, offline, and strictly inside safe authority boundaries." |
