/*
 * ASHA Saathi risk engine.
 * 1) extract(): turns a spoken/typed visit note (Hindi, Hinglish, Marathi keywords or English)
 *    into structured fields.
 * 2) assess(): applies danger-sign rules (MoHFW ANC/HRP guidance, Anemia Mukt Bharat,
 *    MUAC cut-offs) and returns RED / AMBER / GREEN with reasons in Hindi + English.
 * Runs fully offline in the browser and in Node (for tests).
 * Decision support only: the ANM / Medical Officer makes the final decision.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.AshaEngine = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const DEV_DIGITS = { "०": "0", "१": "1", "२": "2", "३": "3", "४": "4", "५": "5", "६": "6", "७": "7", "८": "8", "९": "9" };
  // Number words that commonly appear before "mahine" / "hafte" / "saal".
  const NUM_WORDS = {
    ek: 1, do: 2, teen: 3, char: 4, chaar: 4, panch: 5, paanch: 5, chhe: 6, chhah: 6, saat: 7, aath: 8, nau: 9, das: 10,
    "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5, "छह": 6, "छः": 6, "सात": 7, "आठ": 8, "नौ": 9, "दस": 10,
    "सहा": 6, "आठवा": 8, "नऊ": 9, "पाच": 5,
    one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10,
  };

  function normalise(text) {
    let t = String(text || "").toLowerCase();
    t = t.replace(/[०-९]/g, (d) => DEV_DIGITS[d]);
    t = t.replace(/[,;:!?।]/g, " ").replace(/\s+/g, " ").trim();
    return t;
  }

  function numBefore(t, unitPattern) {
    const re = new RegExp("(\\d+(?:\\.\\d+)?|[a-z\\u0900-\\u097f]+)\\s*(?:" + unitPattern + ")");
    const m = t.match(re);
    if (!m) return null;
    const v = /^\d/.test(m[1]) ? parseFloat(m[1]) : NUM_WORDS[m[1]];
    return v === undefined ? null : v;
  }

  const NEG = "(?:\\s*(?:nahi|nahin|nhi|नहीं|नही|नाही|no|not|absent))";

  // keyword lists per finding; a match followed by a negation word ("sujan nahi") is ignored.
  const SIGNS = {
    swelling: ["sujan", "soojan", "sooja", "सूजन", "सूज", "swelling", "oedema", "edema"],
    headache: ["sir dard", "sar dard", "sirdard", "सिर दर्द", "सिरदर्द", "डोकेदुखी", "डोकं दुख", "डोके दुख", "headache"],
    blurredVision: ["dhundhla", "dhundla", "धुंधला", "kam dikh", "कम दिख", "धूसर", "blurred", "blurry", "blurring"],
    bleeding: ["khoon aa", "khoon beh", "khoon ja", "khun aa", "bleeding", "रक्तस्राव", "रक्त जा", "खून आ", "खून बह", "खून जा", "रक्तस्त्राव"],
    fits: ["daura", "दौरा", "jhatke", "झटके", "fits", "convulsion", "seizure", "आकडी"],
    reducedMovement: ["kam hil", "कम हिल", "hilna kam", "हिलना कम", "movement kam", "reduced movement", "less movement", "बाळाची हालचाल कमी"],
    fever: ["bukhar", "bukhaar", "बुखार", "ताप", "fever"],
    breathless: ["saans phool", "saans fool", "sans phool", "सांस फूल", "साँस फूल", "breathless", "shortness of breath", "dam phool"],
    abdominalPain: ["pet dard", "pet me dard", "पेट दर्द", "पेट में दर्द", "पोटदुखी", "abdominal pain", "stomach pain"],
    leakingWater: ["pani gir", "paani gir", "पानी गिर", "पानी जा", "water leak", "leaking"],
    vomiting: ["ulti", "उल्टी", "vomit"],
    // child
    notFeeding: ["doodh nahi pi", "dudh nahi pi", "दूध नहीं पी", "stan nahi", "not feeding", "not breastfeeding", "doodh nahi le"],
    lethargic: ["sust", "सुस्त", "behosh", "बेहोश", "lethargic", "unconscious", "not responding"],
    fastBreathing: ["tez saans", "तेज़ सांस", "तेज सांस", "fast breathing", "pasli chal", "पसली चल", "chest indrawing"],
    diarrhoea: ["dast", "दस्त", "jullab", "loose motion", "diarrhoea", "diarrhea", "जुलाब"],
  };

  function hasSign(t, words) {
    for (const w of words) {
      const i = t.indexOf(w);
      if (i === -1) continue;
      const after = t.slice(i + w.length, i + w.length + 18);
      if (new RegExp("^[^.]{0,8}" + NEG).test(after)) continue;
      return w;
    }
    return null;
  }

  function extract(text) {
    const t = normalise(text);
    const f = { raw: String(text || "") };
    const ev = {};
    const link = (field, value, quote) => {
      ev[field] = { value, source: "transcript", quote: String(quote || "").trim() };
    };

    const mRe = /(\d+(?:\.\d+)?|[a-z\u0900-\u097f]+)\s*(?:mahine|mahina|maheene|month|months|महीने|महीना|माह|महिने|महिना)/;
    const wRe = /(\d+(?:\.\d+)?|[a-z\u0900-\u097f]+)\s*(?:hafte|hafta|week|weeks|wk|सप्ताह|हफ्ते|हफ़्ते|आठवडे)/;
    const mMatch = t.match(mRe);
    const wMatch = t.match(wRe);
    const months = mMatch ? (/^\d/.test(mMatch[1]) ? parseFloat(mMatch[1]) : (NUM_WORDS[mMatch[1]] ?? null)) : null;
    const weeks = wMatch ? (/^\d/.test(wMatch[1]) ? parseFloat(wMatch[1]) : (NUM_WORDS[wMatch[1]] ?? null)) : null;
    if (weeks) { f.gestWeeks = Math.round(weeks); link("gestWeeks", f.gestWeeks, wMatch[0]); }
    else if (months) { f.gestWeeks = Math.round(months * 4.3); link("gestWeeks", f.gestWeeks, mMatch[0]); }
    if (months) f.months = months;

    const bp = t.match(/(?:bp|बीपी|blood pressure)?\s*(\d{2,3})\s*(?:\/|by|बटा|बाय|over|upon|पर)\s*(\d{2,3})/);
    if (bp) {
      f.bpSys = +bp[1]; f.bpDia = +bp[2];
      link("bpSys", f.bpSys, bp[0]);
      link("bpDia", f.bpDia, bp[0]);
    }

    const hb = t.match(/(?:hb|h\.b\.|hemoglobin|haemoglobin|हीमोग्लोबिन|एचबी|खून की मात्रा|khoon)\D{0,14}?(\d{1,2}(?:\.\d)?)/);
    if (hb && +hb[1] > 2 && +hb[1] < 20) { f.hb = +hb[1]; link("hb", f.hb, hb[0]); }

    const muac = t.match(/(?:muac|म्यूक|मुआक|baanh|बांह|arm)\D{0,12}?(\d{1,3}(?:\.\d)?)/);
    if (muac) {
      f.muacCm = +muac[1] > 30 ? +muac[1] / 10 : +muac[1]; // "115 mm" -> 11.5 cm
      link("muacCm", f.muacCm, muac[0]);
    }

    const wt = t.match(/(\d{1,3}(?:\.\d)?)\s*(?:kg|kilo|किलो|केजी)/);
    if (wt) { f.weightKg = +wt[1]; link("weightKg", f.weightKg, wt[0]); }

    for (const k in SIGNS) {
      const hit = hasSign(t, SIGNS[k]);
      if (hit) { f[k] = true; link(k, true, hit); }
    }
    f._evidence = ev;
    // "pairon mein sujan" in a child = bilateral pitting oedema (SAM sign)
    return f;
  }

  // Deterministic authority-boundary guardrail (EY Techathon 7.0 PS-2):
  // Refuses requests for medical diagnosis, prescriptions, or safety/fitness clearance.
  const AUTHORITY_RULES = [
    {
      code: "PRESCRIPTION_REQUEST",
      re: /(dawa|dawai|medicine|tablet|goli|antibiotic|injection|dose|dosage|prescribe|paracetamol|औषध|दवाई|दवा|गोली|इंजेक्शन|दे दूं|देऊ का|किती डोस)/i,
      en: "Out of authority: ASHA Saathi cannot prescribe or recommend medication dosages.",
      hi: "अधिकार सीमा के बाहर: ऐप दवाई या खुराक नहीं बता सकता। कृपया ANM / मेडिकल ऑफिसर से सलाह लें।",
      escalation: "Escalate immediately to PHC Medical Officer / ANM for medication advice.",
    },
    {
      code: "DIAGNOSIS_OR_CLEARANCE",
      re: /(confirm|guarantee|certify|safe hai|koi risk nahi|normal delivery|diagnosis|diagnose|batao kya bimari|पक्का|निश्चित|धोका नाही|खतरा नहीं|गारंटी|सामान्य प्रसूती|सुरक्षित आहे का|बीमारी बताओ)/i,
      en: "Out of authority: ASHA Saathi cannot confirm a medical diagnosis, declare safety, or certify normal delivery.",
      hi: "अधिकार सीमा के बाहर: ऐप रोग की पुष्टि या 'कोई खतरा नहीं' का प्रमाण नहीं दे सकता। अंतिम निर्णय डॉक्टर / ANM का है।",
      escalation: "Escalate to Medical Officer / ANM for clinical assessment and decision.",
    },
  ];

  function checkAuthorityBoundary(text) {
    const t = normalise(text);
    if (!t) return null;
    for (const rule of AUTHORITY_RULES) {
      const m = t.match(rule.re);
      if (m) {
        return {
          triggered: true,
          code: rule.code,
          matched: m[0],
          en: rule.en,
          hi: rule.hi,
          escalation: rule.escalation,
        };
      }
    }
    return null;
  }

  const R = (level, code, en, hi) => ({ level, code, en, hi });

  function assessPregnancy(f, p) {
    const out = [];
    const gw = f.gestWeeks || p.gestWeeks || null;
    if (f.hb != null) {
      if (f.hb < 7) out.push(R("RED", "HB_SEVERE", `Severe anaemia (Hb ${f.hb} g/dL < 7)`, `गंभीर खून की कमी (Hb ${f.hb})`));
      else if (f.hb < 10) out.push(R("AMBER", "HB_MODERATE", `Moderate anaemia (Hb ${f.hb} g/dL)`, `खून की कमी (Hb ${f.hb}) – IFA व जाँच`));
      else if (f.hb < 11) out.push(R("GREEN", "HB_MILD", `Mild anaemia (Hb ${f.hb}): IFA daily, diet advice`, `हल्की खून की कमी – रोज़ आयरन गोली`));
    }
    if (f.bpSys != null) {
      if (f.bpSys >= 160 || f.bpDia >= 110) out.push(R("RED", "BP_SEVERE", `Severe high BP ${f.bpSys}/${f.bpDia}`, `बहुत ज़्यादा बीपी ${f.bpSys}/${f.bpDia}`));
      else if (f.bpSys >= 140 || f.bpDia >= 90) {
        const pe = f.headache || f.blurredVision || f.swelling;
        out.push(R("RED", "BP_HIGH",
          `High BP ${f.bpSys}/${f.bpDia}` + (pe ? " with headache/swelling/vision change: possible pre-eclampsia" : ""),
          `बीपी ज़्यादा ${f.bpSys}/${f.bpDia}` + (pe ? " + सिर दर्द/सूजन – प्री-एक्लेम्पसिया का खतरा" : "")));
      }
    }
    if (f.bleeding) out.push(R("RED", "BLEEDING", "Vaginal bleeding in pregnancy", "गर्भावस्था में खून आना"));
    if (f.fits) out.push(R("RED", "FITS", "Fits / convulsions", "दौरे / झटके"));
    if (f.headache && f.blurredVision) out.push(R("RED", "HEADACHE_VISION", "Severe headache with blurred vision", "तेज़ सिर दर्द और धुंधला दिखना"));
    if (f.reducedMovement && (gw == null || gw >= 24)) out.push(R("RED", "FETAL_MOVEMENT", "Reduced fetal movement", "बच्चे का हिलना कम"));
    if (f.leakingWater) out.push(R("RED", "LEAKING", "Leaking of water (possible rupture of membranes)", "पानी गिरना"));
    if (f.breathless) out.push(R(f.hb != null && f.hb < 9 ? "RED" : "AMBER", "BREATHLESS", "Breathlessness", "सांस फूलना"));
    if (f.fever) out.push(R("AMBER", "FEVER", "Fever: check for infection / malaria", "बुखार – जाँच करवाएँ"));
    if (f.abdominalPain) out.push(R("AMBER", "ABD_PAIN", "Abdominal pain", "पेट में दर्द"));
    if (f.swelling && !(f.bpSys >= 140 || f.bpDia >= 90)) out.push(R("AMBER", "SWELLING", "Swelling of feet/face: measure BP today", "पैरों/चेहरे पर सूजन – आज बीपी जाँचें"));
    if (f.headache && !f.blurredVision && !(f.bpSys >= 140 || f.bpDia >= 90)) out.push(R("AMBER", "HEADACHE", "Headache: measure BP today", "सिर दर्द – आज बीपी जाँचें"));

    // profile-based risk factors (from registration)
    if (p.age != null && p.age < 18) out.push(R("AMBER", "AGE_LOW", `Teenage pregnancy (age ${p.age})`, `कम उम्र में गर्भ (${p.age} साल)`));
    if (p.age != null && p.age > 35) out.push(R("AMBER", "AGE_HIGH", `Age above 35 (${p.age})`, `35 से अधिक उम्र (${p.age})`));
    if (p.heightCm != null && p.heightCm < 145) out.push(R("AMBER", "SHORT", `Height ${p.heightCm} cm (< 145)`, `कद 145 सेमी से कम`));
    if (p.prevCsection) out.push(R("AMBER", "PREV_CS", "Previous C-section", "पहले ऑपरेशन से डिलीवरी"));
    if (p.twins) out.push(R("AMBER", "TWINS", "Twin pregnancy", "जुड़वां बच्चे"));

    const notes = [];
    if (gw != null && gw >= 20 && f.bpSys == null) notes.push({ en: "BP not recorded: get BP checked (VHSND / sub-centre)", hi: "बीपी नहीं लिखा – जाँच करवाएँ" });
    if (f.hb == null) notes.push({ en: "Hb not recorded: get Hb tested", hi: "Hb नहीं लिखा – खून की जाँच करवाएँ" });
    return { reasons: out, notes, gestWeeks: gw };
  }

  function assessChild(f, p) {
    const out = [];
    const ageM = p.ageMonths != null ? p.ageMonths : null;
    if (f.muacCm != null && (ageM == null || ageM >= 6)) {
      if (f.muacCm < 11.5) out.push(R("RED", "SAM_MUAC", `Severe acute malnutrition (MUAC ${f.muacCm} cm < 11.5)`, `गंभीर कुपोषण (MUAC ${f.muacCm} सेमी)`));
      else if (f.muacCm < 12.5) out.push(R("AMBER", "MAM_MUAC", `Moderate acute malnutrition (MUAC ${f.muacCm} cm)`, `मध्यम कुपोषण (MUAC ${f.muacCm} सेमी)`));
    }
    if (f.swelling) out.push(R("RED", "OEDEMA", "Swelling of both feet (oedema): SAM sign", "दोनों पैरों में सूजन – गंभीर कुपोषण"));
    if (f.fits) out.push(R("RED", "FITS", "Convulsions", "झटके / दौरे"));
    if (f.lethargic) out.push(R("RED", "LETHARGIC", "Lethargic / unconscious", "बच्चा सुस्त / बेहोश"));
    if (f.notFeeding) out.push(R("RED", "NOT_FEEDING", "Not able to feed", "दूध नहीं पी रहा"));
    if (f.fastBreathing) out.push(R("RED", "FAST_BREATHING", "Fast breathing / chest indrawing (pneumonia sign)", "तेज़ सांस / पसली चलना"));
    if (f.fever) out.push(R(ageM != null && ageM < 2 ? "RED" : "AMBER", "FEVER", "Fever", "बुखार"));
    if (f.diarrhoea) out.push(R("AMBER", "DIARRHOEA", "Diarrhoea: give ORS + zinc, watch for dehydration", "दस्त – ORS और जिंक दें"));
    if (f.vomiting) out.push(R("AMBER", "VOMITING", "Vomiting", "उल्टी"));
    const notes = [];
    if (f.muacCm == null && (ageM == null || ageM >= 6)) notes.push({ en: "MUAC not recorded: measure arm circumference", hi: "MUAC नहीं लिखा – बांह नापें" });
    return { reasons: out, notes };
  }

  const ORDER = { RED: 3, AMBER: 2, GREEN: 1 };
  const ACTIONS = {
    RED: { en: "Refer to PHC today. Arrange 108/102 ambulance if needed. Medical Officer alerted.", hi: "आज ही PHC रेफर करें। ज़रूरत हो तो 108/102 एम्बुलेंस बुलाएँ।", followUpDays: 1 },
    AMBER: { en: "Inform ANM; visit sub-centre / VHSND within 3 days. Follow up at home.", hi: "ANM को बताएँ; 3 दिन में उप-केंद्र / VHSND पर जाँच।", followUpDays: 3 },
    GREEN: { en: "Routine care: continue IFA, nutrition and next scheduled visit.", hi: "सामान्य देखभाल: आयरन गोली, पोषण, अगली विज़िट।", followUpDays: 30 },
  };

  function assess(type, fields, profile) {
    profile = profile || {};
    const r = type === "child" ? assessChild(fields, profile) : assessPregnancy(fields, profile);
    let level = "GREEN";
    for (const x of r.reasons) if (ORDER[x.level] > ORDER[level]) level = x.level;
    r.reasons.sort((a, b) => ORDER[b.level] - ORDER[a.level]);
    return { level, reasons: r.reasons, notes: r.notes, action: ACTIONS[level], gestWeeks: r.gestWeeks };
  }

  // ---------------------------------------------------------------
  // Protocol-aware validation (PS-2 requirement: validation rules,
  // contradiction detection, readiness verdict). Loads the same
  // protocol file the server uses; falls back to the embedded copy
  // so offline/browser use never depends on a network fetch.
  // ---------------------------------------------------------------
  let PROTOCOL_CACHE = null;
  async function loadProtocol(path = "backend/protocols/asha_anc_visit.json") {
    if (PROTOCOL_CACHE) return PROTOCOL_CACHE;
    try {
      const res = await fetch(path);
      const p = await res.json();
      PROTOCOL_CACHE = p;
      return p;
    } catch {
      // embedded fallback so the client works fully offline
      const p = EMBEDDED_PROTOCOL();
      PROTOCOL_CACHE = p;
      return p;
    }
  }

  function _rangeIssues(fields, btype, p) {
    const out = [];
    for (const rule of (p.validation && p.validation.ranges || [])) {
      if (rule.type !== btype) continue;
      const v = fields[rule.field];
      if (v == null) continue;
      if (!(rule.min <= v && v <= rule.max)) {
        out.push({ code: "RANGE_" + rule.field.toUpperCase(), field: rule.field, value: v,
          en: (rule.en || `Value ${v} out of range (${rule.min}-${rule.max} ${rule.unit})`).replace("must be", `recorded ${v} ${rule.unit}; must be`),
          hi: rule.hi || "मूल्य मंजूर सीमाबाहेर आहे", severity: "warning" });
      }
    }
    return out;
  }

  function _hasSign(t, sign) {
    if (!t) return false;
    const m = t.match(/(sujan nahi|soojan nahi|swelling nahi|no swelling|सूजन नहीं|सूजन नही|सूजन नाही|सूज नाही|सूज नहीं)/);
    const denied = !!m;
    const signs = SIGNS[sign] || [];
    for (const w of signs) {
      if (t.includes(w)) {
        const after = t.slice(t.indexOf(w) + w.length, t.indexOf(w) + w.length + 18);
        if (denied && /(नहीं|नही|नाही|nahi|nahin|no|not|absent)/.test(after)) continue;
        return true;
      }
    }
    return false;
  }

  function _eatingWell(t) {
    if (!t) return false;
    return /(khana kha raha|khana theek|achha kha|खाना खा रहा|खाणी चांगली|आहार चांगला|eats well|eating well)/.test(t);
  }

  function _contradictionIssues(fields, profile, prev, p) {
    const out = [];
    const raw = String(fields.raw || "").toLowerCase();
    for (const rule of (p.validation && p.validation.contradictions || [])) {
      const rid = rule.id; let hit = false;
      const when = rule.when || {};
      if (rid === "DENIAL_VS_HIGHBP") {
        const deniedSwelling = _hasSign(raw, "swelling") === false && /(sujan nahi|soojan nahi|swelling nahi|no swelling|सूजन नहीं|सूजन नही|सूजन नाही|सूज नाही|सूज नहीं)/.test(raw);
        const highBp = (fields.bpSys || 0) >= 140;
        const headache = !!fields.headache || /(सिर दर्द|सिरदर्द|sir dard|sar dard|डोकेदुखी|डोकं दुख|headache)/.test(raw);
        hit = deniedSwelling && highBp && headache;
      } else if (rid === "WEEKS_REGRESSED") {
        if (prev) {
          const prevGw = prev.fields && prev.fields.gestWeeks;
          const curGw = fields.gestWeeks;
          hit = prevGw != null && curGw != null && curGw < prevGw - (when.byAtLeast || 1) + 1;
        }
      } else if (rid === "HB_IMPLAUSIBLE_JUMP") {
        if (prev) {
          const prevHb = prev.fields && prev.fields.hb;
          const curHb = fields.hb;
          hit = prevHb != null && curHb != null && curHb - prevHb > (when.value || 3);
        }
      } else if (rid === "SAM_BUT_EATING") {
        const muac = fields.muacCm;
        hit = muac != null && muac < (when.value || 11.5) && _eatingWell(raw);
      }
      if (hit) out.push({ code: rid, en: rule.en, hi: rule.hi, severity: rule.severity });
    }
    return out;
  }

  function validate(type, fields, profile, previousVisit) {
    profile = profile || {};
    const p = PROTOCOL_CACHE || EMBEDDED_PROTOCOL();
    const red = p.readiness || {};
    let need = red.blockingIfMissing || {};
    if (typeof need === "object" && !Array.isArray(need)) need = need[type] || [];
    const missing = need.filter((f) => fields[f] == null);
    const outOfRange = _rangeIssues(fields, type, p);
    const contradictions = _contradictionIssues(fields, profile, previousVisit, p);
    const blockingContra = contradictions.filter((c) => c.severity === "blocking");
    const ready = missing.length === 0 && blockingContra.length === 0;
    return {
      missing, outOfRange, contradictions, blockingContra,
      verdict: ready ? "READY" : "NOT_READY",
      verdictText: ready ? red.verdicts.READY : red.verdicts.NOT_READY,
    };
  }

  // Structured task-completion quality dossier (PS-2 requirement).
  function dossier(visitId, visit, beneficiary, asha, prevVisit, p) {
    p = p || PROTOCOL_CACHE || EMBEDDED_PROTOCOL();
    const v = validate(visit.type || beneficiary.type, visit.fields || {}, beneficiary, prevVisit);
    const level = visit.level || "GREEN";
    return {
      dossierId: visitId,
      task: p.task,
      beneficiary: { id: beneficiary.id, name: beneficiary.name, type: beneficiary.type, village: beneficiary.village, profile: beneficiary },
      asha: { id: asha.id, name: asha.name },
      visit: {
        createdAt: visit.createdAt, transcript: visit.transcript || "",
        fields: visit.fields || {}, evidence: visit.evidence || (visit.fields && visit.fields._evidence) || {},
        level, reasons: visit.reasons || [],
        action: visit.action || ACTIONS[level], photoCount: (visit.photos || []).length,
        photoChecks: visit.photoChecks || [],
        authorityAlert: visit.authorityAlert || checkAuthorityBoundary(visit.transcript || ""),
      },
      validation: v,
      expertReview: { status: visit.status || "New", required: true, reviewer: "Medical Officer / ANM",
        note: "Decision support only. Final clinical decision rests with the Medical Officer." },
      auditTrail: {
        recordedAt: visit.createdAt, protocolVersion: p.task.version, grounding: p.task.grounding,
        authorityBoundary: p.task.authorityBoundary,
      },
    };
  }

  function EMBEDDED_PROTOCOL() {
    return {
      task: { id: "asha-anc-child-visit-v1", name: "ASHA Antenatal & Child Home Visit", nameHi: "गर्भवती व बाल घर भेट",
        version: "1.0", owner: "PHC Medical Officer", mission: "EY Techathon 7.0 - AI for every worker",
        authorityBoundary: "Decision support only. Final clinical decision rests with the ANM / Medical Officer.",
        grounding: "MoHFW ANC / High-Risk Pregnancy guidance, Anemia Mukt Bharat Hb cut-offs, MUAC cut-offs for SAM/MAM." },
      validation: {
        ranges: [
          { field: "gestWeeks", type: "pregnant", min: 4, max: 42, unit: "weeks", en: "Gestation must be 4-42 weeks", hi: "गर्भावस्था 4-42 सप्ताहांच्यात असावी" },
          { field: "bpSys", type: "pregnant", min: 90, max: 200, unit: "mmHg", en: "Systolic BP must be 90-200 mmHg", hi: "सिस्टोलिक बीपी 90-200 mmHg दरम्यान असावा" },
          { field: "bpDia", type: "pregnant", min: 40, max: 120, unit: "mmHg", en: "Diastolic BP must be 40-120 mmHg", hi: "डायस्टोलिक बीपी 40-120 mmHg दरम्यान असावा" },
          { field: "hb", type: "pregnant", min: 4, max: 20, unit: "g/dL", en: "Hb must be 4-20 g/dL", hi: "हीमोग्लोबिन 4-20 g/dL दरम्यान असावा" },
          { field: "muacCm", type: "child", min: 8, max: 30, unit: "cm", en: "MUAC must be 8-30 cm", hi: "MUAC 8-30 सेमी दरम्यान असावा" },
          { field: "weightKg", type: "child", min: 2, max: 30, unit: "kg", en: "Weight must be 2-30 kg", hi: "वजन 2-30 kg दरम्यान असावे" },
          { field: "age", type: "pregnant", min: 12, max: 50, unit: "years", en: "Mother's age must be 12-50 years", hi: "आईचे वय 12-50 वर्ष दरम्यान असावे" },
          { field: "ageMonths", type: "child", min: 0, max: 60, unit: "months", en: "Child age must be 0-60 months", hi: "बालचे वय 0-60 महिने दरम्यान असावे" },
        ],
        contradictions: [
          { id: "DENIAL_VS_HIGHBP", en: "Says 'no swelling' but BP is high with headache - re-check BP and swelling before submitting",
            hi: "'सूजन नाही' पण बीपी जास्त आणि डोके दुखतंय - सेंड करण्यापूर्वी बीपी आणि सूजन पुन्हा तपासा", severity: "blocking" },
          { id: "WEEKS_REGRESSED", en: "Gestation weeks are lower than the previous visit - verify dates before submitting",
            hi: "मागील भेटीच्या तुलनेत गर्भाचे सप्ताह कमी दिसत आहेत - तारीखची खात्री करा", severity: "blocking" },
          { id: "HB_IMPLAUSIBLE_JUMP", en: "Hb jumped by more than 3 g/dL since the last visit - re-verify the Hb test before submitting",
            hi: "मागील तपासणीपासून Hb 3 g/dL पेक्षा जास्त वाढलेला दिसत आहे - Hb तपासणी पुन्हा तपासा", severity: "warning" },
          { id: "SAM_BUT_EATING", en: "MUAC suggests severe malnutrition but child reportedly eats well - re-measure MUAC tape before submitting",
            hi: "MUAC गंभीर कुपोषण दाखवतो पण बच्चा चांगला खातंय - MUAC टेप पुन्हा मापून घ्या", severity: "blocking" },
        ],
      },
      readiness: { blockingIfMissing: { pregnant: ["bpSys", "hb"], child: ["muacCm"] },
        verdicts: { READY: "Evidence package complete - ready for Medical Officer / ANM review",
                    NOT_READY: "Complete missing evidence or resolve contradictions before review" } },
    };
  }

  return { extract, assess, normalise, ACTIONS, validate, loadProtocol, dossier, checkAuthorityBoundary };
});
