// PulseBridge 2.0 front end. Every number shown comes from the local API (/api/*); nothing is stored.
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  let lang = localStorage.getItem("pb2_lang") || "ar";
  let L = I18N[lang];
  let tab = "check";
  const form = { age: "", sex: "female", weight_kg: "", height_cm: "", waist_cm: "", labs: {}, told: {} };
  let last = null, meta = null, study = null, trust = null;

  const nf = (v, d = 0) => new Intl.NumberFormat(lang === "ar" ? "ar-EG" : "en-US", { minimumFractionDigits: d, maximumFractionDigits: d }).format(v);
  const pct = (v, d = 0) => lang === "ar" ? `${nf(100 * v, d)}٪` : `${nf(100 * v, d)} %`;
  const api = async (path, body) => {
    const r = await fetch(path, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {});
    if (!r.ok) throw new Error((await r.text()).slice(0, 300));
    return r.json();
  };

  const ICON = {
    SUPPORTED: '<path d="M4 12.5l5 5L20 6.5"/>',
    SUPPORTED_WITH_UNCERTAINTY: '<path d="M4 12c2.5-4 5.5-4 8 0s5.5 4 8 0"/>',
    INSUFFICIENT_DATA: '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16.5v.5"/>',
    CONFLICTING_EVIDENCE: '<path d="M4 8h14l-3-3M20 16H6l3 3"/>',
    OUT_OF_DISTRIBUTION: '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    REQUIRES_CLINICIAN_REVIEW: '<path d="M12 3v18M3 12h18"/>',
    check: '<path d="M9 4h6v3H9zM6 6H5v15h14V6h-1M9 13l2 2 4-4"/>',
    study: '<path d="M4 19V9M10 19V5M16 19v-8M22 19H2"/>',
    trust: '<path d="M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    food: '<path d="M7 3v8a2 2 0 0 0 4 0V3M9 11v10M17 21V3c-2 1-3 4-3 8h3"/>',
    chev: '<path d="M9 6l6 6-6 6"/>'
  };
  const svg = (k, sw = 2) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[k]}</svg>`;
  const pill = st => `<span class="pill s-${st}">${svg(st, 2.4)}<span>${esc(L.stateName[st])}</span></span>`;

  // ---------- tooltip (hover layer for every chart mark) ----------
  const tip = $("#tip");
  document.addEventListener("mouseover", e => {
    const t = e.target.closest("[data-tip]"); if (!t) { tip.hidden = true; return; }
    tip.innerHTML = t.dataset.tip; tip.hidden = false;
  });
  document.addEventListener("mousemove", e => {
    if (tip.hidden) return;
    const w = tip.offsetWidth, x = Math.min(window.innerWidth - w - 8, e.clientX + 14);
    tip.style.left = `${Math.max(8, x)}px`; tip.style.top = `${e.clientY + 16}px`;
  });

  // ---------- shell ----------
  function shell() {
    document.documentElement.lang = lang; document.documentElement.dir = L.dir;
    $("#langBtn").textContent = L.other;
    $("#tabbar").innerHTML = ["check", "study", "trust", "food"].map(k =>
      `<button class="tab" role="tab" id="tab-${k}" aria-controls="panel-${k}" aria-selected="${k === tab}" aria-label="${esc(L.tabs[k])}" tabindex="${k === tab ? 0 : -1}" data-tab="${k}">${svg(k, 1.8)}<span>${esc(L.tabs[k])}</span></button>`).join("");
    for (const k of ["check", "study", "trust", "food"]) $(`#panel-${k}`).hidden = k !== tab;
    ({ check: renderCheck, study: renderStudy, trust: renderTrust, food: renderFood })[tab]();
  }
  $("#langBtn").onclick = () => { lang = lang === "ar" ? "en" : "ar"; L = I18N[lang]; localStorage.setItem("pb2_lang", lang); shell(); };
  $("#tabbar").addEventListener("click", e => { const b = e.target.closest(".tab"); if (b) { tab = b.dataset.tab; shell(); window.scrollTo(0, 0); } });
  $("#tabbar").addEventListener("keydown", e => {
    const keys = ["check", "study", "trust", "food"]; let i = keys.indexOf(tab);
    const fwd = L.dir === "rtl" ? "ArrowLeft" : "ArrowRight", back = L.dir === "rtl" ? "ArrowRight" : "ArrowLeft";
    if (e.key === fwd) i = (i + 1) % 4; else if (e.key === back) i = (i + 3) % 4; else return;
    tab = keys[i]; shell(); $(`#tab-${tab}`).focus();
  });

  // ---------- check-up ----------
  const numRow = (id, label, unit, hint = "", val = "") =>
    `<div class="row"><label for="${id}">${esc(label)}${hint ? `<span class="hint">${esc(hint)}</span>` : ""}</label>
      <span class="field"><input type="number" inputmode="decimal" id="${id}" value="${esc(val)}" placeholder="—" aria-label="${esc(label)} (${esc(unit)})"><span class="unit">${esc(unit)}</span></span></div>`;

  function renderCheck() {
    const c = L.check, P = $("#panel-check");
    const labs = meta ? meta.labs : [];
    const unitOf = col => meta ? (meta.units[meta.lab_measure[col]] || "") : "";
    P.innerHTML = `
      <div><h1>${esc(c.title)}</h1><p class="lede">${esc(c.lede)}</p></div>
      <div>
        <p class="sectionLabel">${esc(c.body)}</p>
        <div class="group">
          ${numRow("age", c.age, c.years, "", form.age)}
          <div class="row"><span>${esc(c.sex)}</span><span class="seg" role="group" aria-label="${esc(c.sex)}">
            <button type="button" data-sex="female" aria-pressed="${form.sex === "female"}">${esc(c.female)}</button>
            <button type="button" data-sex="male" aria-pressed="${form.sex === "male"}">${esc(c.male)}</button></span></div>
          ${numRow("weight_kg", c.weight, c.kg, "", form.weight_kg)}
          ${numRow("height_cm", c.height, c.cm, "", form.height_cm)}
          ${numRow("waist_cm", c.waist, c.cm, c.waistHint, form.waist_cm)}
        </div>
      </div>
      <details class="group" id="labsBox" ${Object.values(form.labs).some(v => v !== "") ? "open" : ""}>
        <summary><span>${esc(c.labs)}</span><span class="chev">${svg("chev")}</span></summary>
        <p class="foot" style="margin:0 0 6px">${esc(c.labsHint)}</p>
        ${labs.map(k => numRow(`lab_${k}`, L.labs[k], unitOf(k), "", form.labs[k] ?? "")).join("")}
      </details>
      <details class="group" ${Object.values(form.told).some(Boolean) ? "open" : ""}>
        <summary><span>${esc(c.told)}</span><span class="chev">${svg("chev")}</span></summary>
        ${(meta ? meta.told : []).map(k => `<div class="row"><span>${esc(L.told[k])}</span><span class="seg" role="group" aria-label="${esc(L.told[k])}">
          ${["yes", "no", ""].map(v => `<button type="button" data-told="${k}" data-v="${v}" aria-pressed="${(form.told[k] || "") === v}">${esc(v === "yes" ? c.yes : v === "no" ? c.no : c.unk)}</button>`).join("")}
        </span></div>`).join("")}
      </details>
      <button class="primary" id="go" type="button">${esc(c.go)}</button>
      <p class="foot">${esc(c.privacy)}</p>
      <div id="out" aria-live="polite"></div>`;
    P.querySelectorAll("input[type=number]").forEach(inp => inp.addEventListener("input", () => {
      const id = inp.id; if (id.startsWith("lab_")) form.labs[id.slice(4)] = inp.value; else form[id] = inp.value;
    }));
    P.querySelectorAll("[data-sex]").forEach(b => b.onclick = () => { form.sex = b.dataset.sex; P.querySelectorAll("[data-sex]").forEach(x => x.setAttribute("aria-pressed", x === b)); });
    P.querySelectorAll("[data-told]").forEach(b => b.onclick = () => {
      form.told[b.dataset.told] = b.dataset.v;
      P.querySelectorAll(`[data-told="${b.dataset.told}"]`).forEach(x => x.setAttribute("aria-pressed", x === b));
    });
    $("#go").onclick = run;
    if (last) renderResult(last);
  }

  const num = v => (v === "" || v == null ? null : Number(v));
  async function run() {
    const btn = $("#go"), out = $("#out");
    btn.disabled = true; btn.textContent = L.check.going;
    const body = { age: num(form.age), sex: form.sex, weight_kg: num(form.weight_kg), height_cm: num(form.height_cm), waist_cm: num(form.waist_cm),
                   labs: Object.fromEntries(Object.entries(form.labs).filter(([, v]) => v !== "").map(([k, v]) => [k, Number(v)])),
                   told: Object.fromEntries(Object.entries(form.told).filter(([, v]) => v)) };
    try {
      if (body.age == null) throw new Error(`${L.check.age}?`);
      const h = await api("/api/health"); if (!h.ready) out.innerHTML = `<p class="loading">${esc(L.check.warmup)}</p>`;
      last = await api("/api/assess", body); renderResult(last);
    } catch (e) { out.innerHTML = `<div class="banner">${esc(L.check.err + e.message)}</div>`; }
    btn.disabled = false; btn.textContent = L.check.go;
  }

  function renderResult(r) {
    const c = L.check, out = $("#out"); if (!out) return;
    const counts = {}; r.results.forEach(x => counts[x.state] = (counts[x.state] || 0) + 1);
    const order = ["REQUIRES_CLINICIAN_REVIEW", "CONFLICTING_EVIDENCE", "OUT_OF_DISTRIBUTION", "INSUFFICIENT_DATA", "SUPPORTED_WITH_UNCERTAINTY", "SUPPORTED"];
    const items = [...r.results].sort((a, b) => order.indexOf(a.state) - order.indexOf(b.state) || (b.risk ?? -1) - (a.risk ?? -1));
    out.innerHTML = `<div style="display:grid;gap:16px">
      <div class="card hero">
        <div class="eyebrow">${esc(c.summary)}</div>
        <div class="stats">
          <div class="stat"><span class="n">${r.inputs.bmi == null ? "—" : nf(r.inputs.bmi, 1)}</span><span class="t">${esc(c.bmi)}${r.inputs.bmi_from === "weight / height²" ? ` · ${esc(c.bmiFrom)}` : ""}</span></div>
          ${order.filter(s => counts[s]).slice(0, 2).map(s => `<div class="stat"><span class="n">${nf(counts[s])}</span><span class="t">${pill(s)}</span></div>`).join("")}
        </div>
        <p class="body2">${esc(c.rhythmNote)}</p>
      </div>
      ${r.labs.length ? labsCard(r.labs) : ""}
      ${items.map(outcomeCard).join("")}
      <div class="card"><h3>${esc(c.states)}</h3>${order.map(s => `<div class="outcome">${pill(s)}<p class="body2">${esc(L.stateHelp[s])}</p></div>`).join("")}</div>
    </div>`;
  }

  function labsCard(labs) {
    return `<div class="card"><h3>${esc(L.check.labsCard)}</h3><table class="data"><tbody>${labs.map(l => `
      <tr><td>${esc(L.labs[l.lab])}</td><td class="n">${nf(l.value, l.value % 1 ? 1 : 0)}</td>
      <td>${l.implausible ? `<span class="pill s-INSUFFICIENT_DATA">${svg("INSUFFICIENT_DATA")}${esc(L.implausible)}</span>`
        : l.level ? `<span class="pill s-${l.severity >= 3 ? "REQUIRES_CLINICIAN_REVIEW" : l.severity >= 1 ? "SUPPORTED_WITH_UNCERTAINTY" : "SUPPORTED"}">${svg(l.severity >= 3 ? "REQUIRES_CLINICIAN_REVIEW" : l.severity >= 1 ? "SUPPORTED_WITH_UNCERTAINTY" : "SUPPORTED")}${esc(L.level[l.level] || l.level)}</span>` : "—"}</td></tr>`).join("")}
      </tbody></table></div>`;
  }

  function outcomeCard(x) {
    const c = L.check, hasRisk = x.risk != null;
    const hi = hasRisk && x.risk >= x.threshold;
    const todoKey = x.state === "SUPPORTED" ? (hi ? "SUPPORTED_hi" : "SUPPORTED_lo") : x.state;
    let riskHtml = `<p class="body2">${esc(c.noRisk)}</p>`;
    if (hasRisk) {
      const [lo, up] = x.risk_interval_95, max = Math.min(1, Math.max(up, x.threshold) * 1.35 + 0.02);
      const pos = v => `${(100 * v / max).toFixed(2)}%`;
      const tipTxt = `${esc(c.riskOf)}: <b>${pct(x.risk, 1)}</b><br>${esc(c.range)}: ${pct(lo, 1)} – ${pct(up, 1)}<br>${esc(c.threshold)}: ${pct(x.threshold, 1)}`;
      riskHtml = `<div class="risk">
        <div class="line"><span>${esc(c.riskOf)} <b>${pct(x.risk, 1)}</b> <span class="muted small">(${esc(c.range)} ${pct(lo)}–${pct(up)})</span></span>
          <span class="muted small">${esc(hi ? c.above : c.below)} · ${pct(x.threshold, 1)}</span></div>
        <div class="scale" data-tip="${esc(tipTxt)}" role="img" aria-label="${esc(`${c.riskOf} ${pct(x.risk)}, ${c.threshold} ${pct(x.threshold)}`)}">
          <span class="track"></span><span class="ci" style="inset-inline-start:${pos(lo)};width:calc(${pos(up)} - ${pos(lo)})"></span>
          <span class="thr" style="inset-inline-start:${pos(x.threshold)}"></span><span class="dot" style="inset-inline-start:${pos(x.risk)}"></span></div></div>`;
    }
    const reasons = x.rules_fired.map(id => `<li>${esc(L.rules[id] || id)}</li>`).join("");
    const p = x.provenance;
    return `<article class="card outcome">
      <div class="head"><h3>${esc(L.outcomes[x.outcome])}</h3>${pill(x.state)}</div>
      ${riskHtml}
      ${reasons ? `<div><span class="small muted">${esc(c.why)}</span><ul class="reasons">${reasons}</ul></div>` : ""}
      ${x.clinician_note ? `<p class="small" style="color:var(--red)">${x.clinician_note.split(";").map(z => z.trim()).filter(Boolean).map(z => { const [m, lv] = z.split(" "); return `${esc(L.labs[m] || m)}: ${esc(L.level[lv] || lv)}`; }).join(" · ")}</p>` : ""}
      <div class="todo"><b>${esc(c.todo)}:</b> ${esc(L.todoBy[todoKey]).replace("{t}", `<bdi>${esc(L.tests[x.outcome])}</bdi>`)}</div>
      <details class="prov"><summary>${esc(c.prov)}</summary><dl>
        <dt>${esc(c.model)}</dt><dd>${esc(p.model)}</dd>
        <dt>${esc(c.snapshot)}</dt><dd>${esc(p.training_snapshot_sha256.slice(0, 16))}…</dd>
        ${Object.entries(p.inputs_bronze).map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join("")}
        ${Object.entries(p.labs_bronze).map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join("")}
        <dt>${esc(L.study.protocol)}</dt><dd>${esc(p.protocol)}</dd></dl></details>
    </article>`;
  }

  // ---------- study A ----------
  async function renderStudy() {
    const s = L.study, P = $("#panel-study");
    if (!study) { P.innerHTML = `<p class="loading">${esc(L.common.loading)}</p>`; try { study = await api("/api/study-a"); } catch (e) { P.innerHTML = `<div class="banner">${esc(e.message)}</div>`; return; } }
    if (tab !== "study") return;
    const H1 = study.lock.H1, H2 = study.lock.H2["M2-M1"];
    const con = study.contrasts.filter(r => r.contrast === "M3 - M1");
    const lo = -0.05, hi = 0.07, X = v => `${(100 * (v - lo) / (hi - lo)).toFixed(2)}%`;
    const sgn = v => (v >= 0 ? "+" : "−") + nf(Math.abs(v), 3);
    const ticks = [-0.04, -0.02, 0, 0.02, 0.04, 0.06];
    const aucM1 = study.auc.filter(r => r.block === "M1");
    P.innerHTML = `
      <div><h1>${esc(s.title)}</h1><p class="lede">${esc(s.lede)}</p></div>
      <div class="card hero"><p class="big">${esc(s.verdict)}</p>
        <div class="stats">
          <div class="stat"><span class="n num" dir="ltr">${sgn(H1.delta_auc)}</span><span class="t">${esc(s.h1)} · ΔAUC<br><span dir="ltr">[${sgn(H1.ci[0])}, ${sgn(H1.ci[1])}]</span></span></div>
          <div class="stat"><span class="n" style="font-size:18px">${pill("SUPPORTED_WITH_UNCERTAINTY").replace(esc(L.stateName.SUPPORTED_WITH_UNCERTAINTY), esc(s.notConfirmed))}</span><span class="t">${esc(s.h1)}</span></div>
          <div class="stat"><span class="n num" dir="ltr">${H2 ? sgn(H2.delta_auc) : "—"}</span><span class="t">${esc(s.h2)}</span></div>
        </div>
        <p class="small muted">${esc(s.run)}: ${esc(study.lock.run_at.replace("T", " "))} · ${esc(s.protocol)} ${esc(study.lock.protocol_commit)}</p></div>
      <div class="card"><h3>${esc(s.forest)}</h3>
        <div class="chart" role="img" aria-label="${esc(s.forest)}">
          ${con.map(r => `<div class="crow"><span class="lab">${esc(L.outcomes[r.outcome])}</span>
            <div class="plot" dir="ltr" data-tip="${esc(`<b>${esc(L.outcomes[r.outcome])}</b><br>ΔAUC ${sgn(r.delta_auc)}<br>95 % CI [${sgn(r.ci_lo)}, ${sgn(r.ci_hi)}]`)}">
              ${ticks.map(t => `<span class="grid" style="left:${X(t)}"></span>`).join("")}<span class="zero" style="left:${X(0)}"></span>
              <span class="ci" style="left:${X(r.ci_lo)};width:calc(${X(r.ci_hi)} - ${X(r.ci_lo)})"></span><span class="pt" style="left:${X(r.delta_auc)};margin-left:-6px"></span></div>
            <span class="val">${sgn(r.delta_auc)}</span></div>`).join("")}
          <div class="axis"><span></span><div class="ticks">${ticks.map(t => `<span style="left:${X(t)}">${t === 0 ? nf(0) : (t > 0 ? "+" : "−") + nf(Math.abs(t), 2)}</span>`).join("")}</div><span></span></div>
        </div>
        <p class="foot" style="padding:0">${esc(s.forestFoot)}</p>
        <details class="prov"><summary>${esc(s.table)}</summary><table class="data"><thead><tr><th></th><th class="n">ΔAUC</th><th class="n">95 % CI</th></tr></thead><tbody>
          ${con.map(r => `<tr><td>${esc(L.outcomes[r.outcome])}</td><td class="n" dir="ltr">${sgn(r.delta_auc)}</td><td class="n" dir="ltr">[${sgn(r.ci_lo)}, ${sgn(r.ci_hi)}]</td></tr>`).join("")}</tbody></table></details>
      </div>
      <div class="card"><h3>${esc(s.auc)}</h3>
        <div class="chart">${aucM1.map(r => `<div class="crow"><span class="lab">${esc(L.outcomes[r.outcome])}</span>
          <div class="plot" dir="ltr" data-tip="${esc(`<b>${esc(L.outcomes[r.outcome])}</b><br>AUC ${nf(r.auc, 3)}<br>${esc(s.n)} ${nf(r.n)} · ${esc(s.events)} ${nf(r.events)}`)}">
            ${[0.6, 0.7, 0.8, 0.9].map(t => `<span class="grid" style="left:${(100 * (t - 0.5) / 0.5)}%"></span>`).join("")}
            <span class="bar" style="left:0;width:${(100 * (r.auc - 0.5) / 0.5).toFixed(1)}%;border-radius:0 4px 4px 0"></span></div>
          <span class="val">${nf(r.auc, 3)}</span></div>`).join("")}
          <div class="axis"><span></span><div class="ticks">${[0.5, 0.6, 0.7, 0.8, 0.9, 1].map(t => `<span style="left:${(100 * (t - 0.5) / 0.5)}%">${nf(t, 1)}</span>`).join("")}</div><span></span></div></div>
        <p class="foot" style="padding:0">${esc(s.aucFoot)}</p></div>`;
  }

  // ---------- trust ----------
  async function renderTrust() {
    const t = L.trust, P = $("#panel-trust");
    if (!trust) { P.innerHTML = `<p class="loading">${esc(L.common.loading)}</p>`; try { trust = await api("/api/trust-report"); } catch (e) { P.innerHTML = `<div class="banner">${esc(e.message)}</div>`; return; } }
    if (tab !== "trust") return;
    const tg = trust.lock.targets, m1 = trust.summary.filter(r => r.block === "M1");
    const clean = m1.find(r => r.set === "clean"), faults = m1.filter(r => r.synthetic);
    const caught = faults.reduce((a, r) => a + r.caught_rate * r.n, 0) / faults.reduce((a, r) => a + r.n, 0);
    const rel = trust.reliability.filter(r => r.block === "M1");
    const outs = [...new Set(rel.map(r => r.outcome))].filter(o => rel.some(r => r.outcome === o && r.group === "SUPPORTED"));
    const acc = (o, g) => (rel.find(r => r.outcome === o && r.group === g) || {}).accuracy;
    const passed = tg.false_abstention_le_5pct.pass + tg.targeted_recall_ge_95pct.pass, of = tg.false_abstention_le_5pct.of + tg.targeted_recall_ge_95pct.of;
    P.innerHTML = `
      <div><h1>${esc(t.title)}</h1><p class="lede">${esc(t.lede)}</p></div>
      <div class="card"><div class="legendStates">${L && Object.keys(L.stateName).map(pill).join("")}</div></div>
      <div class="card hero"><div class="eyebrow">${esc(t.test)}</div><p class="body2">${esc(t.testLede)}</p>
        <div class="stats">
          <div class="stat"><span class="n">${pct(clean.abstain_rate, 1)}</span><span class="t">${esc(t.falseAb)}</span></div>
          <div class="stat"><span class="n">${pct(caught, 1)}</span><span class="t">${esc(t.targeted)}</span></div>
          <div class="stat"><span class="n">${nf(passed)}/${nf(of)}</span><span class="t">${esc(t.targetsMet)}</span></div>
        </div><p class="small muted">${esc(t.synthetic)}</p></div>
      <div class="card"><h3>${esc(t.faults)}</h3><div class="chart">
        ${faults.map(r => `<div class="crow"><span class="lab">${esc(t.F[r.set] || r.set)}</span>
          <div class="plot" data-tip="${esc(`<b>${esc(t.F[r.set] || r.set)}</b><br>${pct(r.caught_rate, 1)} · n ${nf(r.n)}`)}"><span class="bar" style="inset-inline-start:0;width:${(100 * r.caught_rate).toFixed(1)}%"></span></div>
          <span class="val">${pct(r.caught_rate, 1)}</span></div>`).join("")}</div></div>
      <div class="card"><h3>${esc(t.reliab)}</h3>
        <div class="legend"><span><i style="background:var(--series)"></i>${esc(t.supported)}</span><span><i style="background:var(--series2)"></i>${esc(t.uncertain)}</span></div>
        <div class="chart">${outs.map(o => `<div class="crow"><span class="lab">${esc(L.outcomes[o])}</span>
          <div style="display:grid;gap:3px">
            <div class="plot" style="height:14px" data-tip="${esc(`${esc(t.supported)}: ${pct(acc(o, "SUPPORTED"), 1)}`)}"><span class="bar" style="top:0;height:12px;inset-inline-start:0;width:${(100 * acc(o, "SUPPORTED")).toFixed(1)}%"></span></div>
            <div class="plot" style="height:14px" data-tip="${esc(`${esc(t.uncertain)}: ${pct(acc(o, "SUPPORTED_WITH_UNCERTAINTY"), 1)}`)}"><span class="bar alt" style="top:0;height:12px;inset-inline-start:0;width:${(100 * acc(o, "SUPPORTED_WITH_UNCERTAINTY")).toFixed(1)}%"></span></div></div>
          <span class="val">${pct(acc(o, "SUPPORTED"))} / ${pct(acc(o, "SUPPORTED_WITH_UNCERTAINTY"))}</span></div>`).join("")}</div>
        <p class="foot" style="padding:0">${esc(t.reliabFoot)}</p></div>
      <div class="banner">${esc(t.honest)}</div>`;
  }

  // ---------- food (M6 not built: say so, show nothing fake) ----------
  function renderFood() {
    const f = L.food;
    $("#panel-food").innerHTML = `
      <div><h1>${esc(f.title)}</h1><p class="lede">${esc(f.lede)}</p></div>
      <div class="card"><span class="pill s-INSUFFICIENT_DATA">${svg("INSUFFICIENT_DATA")}${esc(f.status)}</span><p class="body2">${esc(f.statusBody)}</p></div>
      <div class="card"><h3>${esc(f.plan)}</h3><ul class="reasons" style="color:var(--label)">${[f.p1, f.p2, f.p3, f.p4].map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>`;
  }

  // ---------- start ----------
  shell();
  (async function boot() {
    for (let i = 0; i < 90; i++) {
      try { meta = await api("/api/meta"); break; } catch { await new Promise(r => setTimeout(r, 2000)); }
    }
    if (tab === "check") renderCheck();
  })();
})();
