/* PHC Medical Officer dashboard: polls the server every 4 s for synced visits. */
(() => {
  "use strict";
  const $ = (s) => document.querySelector(s);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = (iso) => new Date(iso).toLocaleString("en-IN", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" });
  let level = "ALL", village = "", cases = [], seen = null;

  $("#filters").addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    level = b.dataset.l;
    document.querySelectorAll("#filters button").forEach((x) => x.classList.toggle("sel", x === b));
    renderRows();
  });
  $("#village").onchange = (e) => { village = e.target.value; renderRows(); };

  async function load() {
    try {
      const [s, c] = await Promise.all([fetch("/api/summary").then((r) => r.json()), fetch("/api/cases").then((r) => r.json())]);
      const fresh = seen ? c.filter((x) => !seen.has(x.visitId)) : [];
      seen = new Set(c.map((x) => x.visitId));
      cases = c;
      renderKpis(s); renderVillages(s.villages); renderAlerts(s.alerts); renderVillageOptions(); renderRows(new Set(fresh.map((x) => x.visitId)));
      const red = fresh.find((x) => x.level === "RED");
      if (red) toast(`🔴 New RED case: ${red.name}, ${red.village}. ${red.reasons[0] ? red.reasons[0].en : ""}`);
      $("#updated").textContent = new Date().toLocaleTimeString("en-IN");
    } catch {
      $("#updated").textContent = "server not reachable";
    }
  }

  function renderKpis(s) {
    $("#kpis").innerHTML = [
      ["", s.registered, `Registered (${s.pregnant} pregnant, ${s.children} children)`],
      ["", s.ashas, "ASHAs reporting"],
      ["red", s.red, "RED: refer today"],
      ["amber", s.amber, "AMBER: follow-up"],
      ["green", s.green, "GREEN: routine"],
      ["red", s.openReferrals, "Open RED referrals"],
    ].map(([c, n, l]) => `<div class="kpi ${c}"><b>${n}</b><small>${l}</small></div>`).join("");
  }

  function renderVillageOptions() {
    const vs = [...new Set(cases.map((c) => c.village))].sort();
    const sel = $("#village");
    if (sel.options.length - 1 !== vs.length)
      sel.innerHTML = `<option value="">All villages</option>` + vs.map((v) => `<option ${v === village ? "selected" : ""}>${esc(v)}</option>`).join("");
  }

  function renderRows(fresh = new Set()) {
    const rows = cases.filter((c) => (level === "ALL" || c.level === level) && (!village || c.village === village));
    $("#rows").innerHTML = rows.length ? rows.map((c) => {
      const who = c.type === "pregnant"
        ? `Pregnant · ${c.age ?? "?"} yrs${c.fields.gestWeeks || c.gestWeeks ? ` · ${c.fields.gestWeeks || c.gestWeeks} wks` : ""}`
        : `Child · ${c.ageMonths ?? "?"} months`;
      const vit = [c.fields.bpSys ? `BP ${c.fields.bpSys}/${c.fields.bpDia}` : "", c.fields.hb ? `Hb ${c.fields.hb}` : "", c.fields.muacCm ? `MUAC ${c.fields.muacCm} cm` : ""].filter(Boolean).join(" · ");
      return `<tr class="${fresh.has(c.visitId) ? "new" : ""}">
        <td><span class="badge ${c.level}">${c.level}</span></td>
        <td><span class="badge ${c.readiness === "READY" ? "READY" : "NOT_READY"}">${c.readiness === "READY" ? "✓ READY" : "⛔ NOT READY"}</span>
            ${c.photoCount ? `<div class="mt">📷 ${c.photoCount} photo${c.photoCount > 1 ? "s" : ""}</div>` : ""}
            ${c.authorityFlag ? `<div class="mt auth-flag">🛑 Authority escalated</div>` : ""}</td>
        <td><div class="nm">${esc(c.name)}</div><div class="mt">${esc(who)}</div>${vit ? `<div class="mt">${esc(vit)}</div>` : ""}</td>
        <td>${esc(c.village)}<div class="mt">ASHA ${esc(c.asha)}</div></td>
        <td><ul class="reasons">${c.reasons.map((r) => `<li>${esc(r.en)}</li>`).join("") || "<li>No danger sign</li>"}</ul>
            <div class="quote">"${esc(c.transcript)}"</div></td>
        <td>${fmt(c.createdAt)}<div class="mt">synced ${fmt(c.syncedAt)}</div></td>
        <td>${c.level === "GREEN" ? "" : `<select data-id="${c.visitId}">${["New", "Called", "Reached PHC", "Closed"].map((s) => `<option ${s === c.status ? "selected" : ""}>${s}</option>`).join("")}</select>`}
            <div><button class="doss-btn" data-dossier="${esc(c.visitId)}">📋 Dossier</button></div></td>
      </tr>`;
    }).join("") : `<tr><td colspan="7" class="empty">No visits synced yet. Record a visit in the ASHA app (/app/) to see it here.</td></tr>`;
  }

  $("#rows").addEventListener("change", async (e) => {
    const s = e.target.closest("select[data-id]"); if (!s) return;
    await fetch(`/api/visits/${encodeURIComponent(s.dataset.id)}`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status: s.value }) });
    load();
  });

  let activeDossier = null;
  $("#rows").addEventListener("click", async (e) => {
    const b = e.target.closest("button[data-dossier]"); if (!b) return;
    const modal = $("#dossierModal"), body = $("#dossierBody");
    modal.hidden = false; body.innerHTML = "Loading structured dossier…";
    try {
      const d = await fetch(`/api/dossier/${encodeURIComponent(b.dataset.dossier)}`).then((r) => r.json());
      activeDossier = d;
      const ev = Object.entries((d.visit && d.visit.evidence) || {});
      body.innerHTML = `
        ${d.visit && d.visit.authorityAlert ? `<div class="d-auth"><b>🛑 Authority Boundary Escalation (${esc(d.visit.authorityAlert.code)})</b><div>${esc(d.visit.authorityAlert.en)}</div></div>` : ""}
        <div class="d-grid">
          <div><b>Dossier ID</b><div>${esc(d.dossierId)}</div></div>
          <div><b>Readiness</b><div><span class="badge ${d.validation.verdict}">${esc(d.validation.verdict)}</span></div></div>
          <div><b>Beneficiary</b><div>${esc(d.beneficiary.name)} (${esc(d.beneficiary.type)}) · ${esc(d.beneficiary.village)}</div></div>
          <div><b>ASHA Worker</b><div>${esc(d.asha.name)} (${esc(d.asha.id)})</div></div>
        </div>
        <h4>Transcript &amp; Flagged Reasons</h4>
        <div class="quote">"${esc(d.visit.transcript)}"</div>
        <ul class="reasons">${(d.visit.reasons || []).map((r) => `<li><b>${esc(r.level)}</b>: ${esc(r.en)}</li>`).join("") || "<li>No danger signs flagged</li>"}</ul>
        <h4>Validation Checks</h4>
        <ul class="reasons">
          <li><b>Missing evidence:</b> ${d.validation.missing.length ? esc(d.validation.missing.join(", ")) : "None"}</li>
          <li><b>Out-of-range:</b> ${d.validation.outOfRange.length ? esc(d.validation.outOfRange.map((o) => o.en).join("; ")) : "None"}</li>
          <li><b>Contradictions:</b> ${d.validation.contradictions.length ? esc(d.validation.contradictions.map((c) => `${c.en} [${c.severity}]`).join("; ")) : "None"}</li>
        </ul>
        ${ev.length ? `<h4>Extracted Field → Supporting Evidence</h4><ul class="reasons">${ev.map(([k, v]) => `<li><code>${esc(k)}</code> = <b>${esc(v.value)}</b> ← ${esc(v.source)} (“${esc(v.quote)}”)</li>`).join("")}</ul>` : ""}
        ${(d.visit.photoChecks || []).length ? `<h4>Vision Evidence Quality</h4><ul class="reasons">${d.visit.photoChecks.map((p, i) => `<li>Photo ${i + 1}: <b>${esc(p.status)}</b> (sharpness ${esc(p.sharpness)}, light ${esc(p.brightness)})${p.issues && p.issues.length ? " · " + esc(p.issues.join(", ")) : ""}</li>`).join("")}</ul>` : ""}
        <h4>Audit Trail &amp; Authority Boundary</h4>
        <div class="mt">Protocol v${esc(d.auditTrail.protocolVersion)} · ${esc(d.auditTrail.grounding)}<br><b>Boundary:</b> ${esc(d.auditTrail.authorityBoundary || d.expertReview.note)}</div>`;
    } catch {
      body.innerHTML = `<div class="empty">Failed to load dossier.</div>`;
    }
  });
  const closeModal = () => { $("#dossierModal").hidden = true; };
  $("#closeModal").onclick = closeModal;
  $("#closeModal2").onclick = closeModal;
  $("#dossierModal").addEventListener("click", (e) => { if (e.target.id === "dossierModal") closeModal(); });
  $("#downloadDossierBtn").onclick = () => {
    if (!activeDossier) return;
    const blob = new Blob([JSON.stringify(activeDossier, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `asha-dossier-${activeDossier.dossierId.slice(0, 8)}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
  };

  function renderVillages(vs) {
    $("#villages").innerHTML = vs.length ? vs.map((v) => {
      const t = v.red + v.amber + v.green || 1;
      return `<div class="vbar"><div class="lab"><b>${esc(v.village)}</b><span>${v.red} red · ${v.amber} amber · ${v.green} green</span></div>
        <div class="bar"><span style="width:${(v.red / t) * 100}%"></span><span style="width:${(v.amber / t) * 100}%"></span><span style="width:${(v.green / t) * 100}%"></span></div></div>`;
    }).join("") : `<div class="empty">No data yet</div>`;
  }

  function renderAlerts(as) {
    $("#alerts").innerHTML = as.length ? as.map((a) => `<div class="alert"><time>${fmt(a.sent_at)} → ${esc(a.recipient)}</time>${esc(a.message)}</div>`).join("")
      : `<div class="empty">No RED alerts</div>`;
  }

  let tt;
  function toast(m) { const t = $("#toast"); t.textContent = m; t.classList.add("show"); clearTimeout(tt); tt = setTimeout(() => t.classList.remove("show"), 6000); }

  load(); setInterval(load, 4000);
})();
