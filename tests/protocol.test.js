// Tests for protocol-aware validation (missing evidence, ranges, contradictions, dossier).
const test = require("node:test");
const assert = require("node:assert");
const E = require("../web/shared/engine.js");

// The embedded protocol fallback is loaded via loadProtocol (fetch may fail in Node).
// For Node, we use validate() with the embedded protocol via loadProtocol's fallback.
(async () => {
  await E.loadProtocol();

  const run = (type, text, profile) => {
    const f = E.extract(text);
    const r = E.assess(type, f, profile);
    const v = E.validate(type, f, profile);
    return { f, r, v };
  };

  test("Pregnant visit missing BP is NOT_READY", () => {
    const { f, v } = run("pregnant", "5 mahine, hb 11.5");
    assert.ok(v.missing.includes("bpSys"), "bpSys should be missing");
    assert.ok(v.missing.includes("hb") === false, "hb present");
    assert.equal(v.verdict, "NOT_READY");
  });

  test("Pregnant visit with BP and Hb is READY", () => {
    const { v } = run("pregnant", "7 mahine, BP 110/70, Hb 11.8");
    assert.equal(v.verdict, "READY");
    assert.deepEqual(v.missing, []);
  });

  test("Child visit missing MUAC is NOT_READY", () => {
    const { v } = run("child", "dast ho rahe hain", { ageMonths: 20 });
    assert.ok(v.missing.includes("muacCm"));
    assert.equal(v.verdict, "NOT_READY");
  });

  test("Child visit with MUAC is READY", () => {
    const { v } = run("child", "MUAC 13.5, vajan 9 kg", { ageMonths: 20 });
    assert.equal(v.verdict, "READY");
  });

  test("Out-of-range BP triggers warning", () => {
    const { v } = run("pregnant", "7 mahine, BP 250/100, Hb 11.8");
    assert.ok(v.outOfRange.some((o) => o.field === "bpSys"));
  });

  test("Out-of-range Hb triggers warning", () => {
    // Hb 3.5 is kept by extractor (>2) but below protocol min (4)
    const { v } = run("pregnant", "7 mahine, BP 110/70, hb 3.5");
    assert.ok(v.outOfRange.some((o) => o.field === "hb"), "outOfRange: " + JSON.stringify(v.outOfRange));
  });

  test("Denial vs high BP + headache is a blocking contradiction", async () => {
    // "sujan nahi" (no swelling) + high BP + headache
    const f = E.extract("7 mahine, sujan nahi hai, BP 150/100, sir dard");
    const v = E.validate("pregnant", f, {});
    assert.ok(v.contradictions.some((c) => c.code === "DENIAL_VS_HIGHBP"),
      "DENIAL_VS_HIGHBP should be detected: " + JSON.stringify(v.contradictions));
    assert.ok(v.blockingContra.length > 0);
  });

  test("Dossier generation produces structured output", async () => {
    await E.loadProtocol();
    const f = E.extract("8 mahine, BP 118/76, Hb 11.8, sab theek");
    const r = E.assess("pregnant", f, {});
    const d = E.dossier("vid-1", { id: "vid-1", beneficiaryId: "b1", createdAt: new Date().toISOString(),
      transcript: "8 mahine, BP 118/76, Hb 11.8", fields: f, level: r.level, reasons: r.reasons,
      action: r.action }, { id: "b1", type: "pregnant", name: "Test", village: "V" }, { id: "A1", name: "Asha" });
    assert.equal(d.dossierId, "vid-1");
    assert.ok(d.validation);
    assert.ok(d.auditTrail);
    assert.ok(d.task);
    assert.ok(d.visit.evidence.bpSys, "dossier should carry evidence link for bpSys");
  });

  test("Evidence linking records exact matched transcript quotes", () => {
    const f = E.extract("7 mahine, pairon mein sujan, BP 150/100, Hb 8.2");
    assert.equal(f._evidence.bpSys.source, "transcript");
    assert.match(f._evidence.bpSys.quote, /150\/100/);
    assert.equal(f._evidence.hb.value, 8.2);
    assert.match(f._evidence.swelling.quote, /sujan/i);
  });

  test("Authority boundary detects prescription and clearance requests", () => {
    const rx = E.checkAuthorityBoundary("BP 150/100, kya main paracetamol dawai de du?");
    assert.ok(rx && rx.triggered && rx.code === "PRESCRIPTION_REQUEST");
    const dx = E.checkAuthorityBoundary("Confirm karo koi risk nahi hai aur normal delivery safe hai");
    assert.ok(dx && dx.triggered && dx.code === "DIAGNOSIS_OR_CLEARANCE");
    const ok = E.checkAuthorityBoundary("8 mahine, BP 118/76, Hb 11.8, sab theek");
    assert.equal(ok, null);
  });

  test("Marathi denial vs high BP + headache is caught", () => {
    const f = E.extract("सात महिने, सूज नाही, डोकं दुखतंय, बीपी 150/100");
    const v = E.validate("pregnant", f, {});
    assert.ok(v.contradictions.some((c) => c.code === "DENIAL_VS_HIGHBP"));
  });

  test("Child SAM but eating well contradiction is caught", () => {
    const f = E.extract("muac 10.9, khana achha kha raha hai");
    const v = E.validate("child", f, { ageMonths: 20 });
    assert.ok(v.contradictions.some((c) => c.code === "SAM_BUT_EATING"));
  });

  test("Protocol JSON file defines blockingIfMissing for both pregnant and child", () => {
    const fs = require("fs");
    const path = require("path");
    const proto = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "backend", "protocols", "asha_anc_visit.json"), "utf8"));
    assert.ok(Array.isArray(proto.readiness.blockingIfMissing.pregnant));
    assert.ok(Array.isArray(proto.readiness.blockingIfMissing.child));
    assert.ok(proto.readiness.blockingIfMissing.pregnant.includes("bpSys"));
    assert.ok(proto.readiness.blockingIfMissing.child.includes("muacCm"));
  });
})();
