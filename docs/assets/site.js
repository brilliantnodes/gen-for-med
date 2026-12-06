// Gen for Med static site: reads data/selection.json (the frozen 1,000) and data/verdicts.json (exported from the
// contract by tools/site_data.py). No trackers, no external requests. Research record, not medical advice.
const GFM = {
  sel: null, ver: null,
  async load() {
    const [s, v] = await Promise.all([fetch("data/selection.json").then((r) => r.json()), fetch("data/verdicts.json").then((r) => r.json())]);
    GFM.sel = new Map(s.rows.map((r) => [r.nct, r]));
    GFM.ver = new Map(v.rows.map((r) => [r.nct, r]));
    GFM.meta = {selection: s, verdicts: v};
    return GFM;
  },
  esc: (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c])),
  label(r) { return r ? (r.state === "RULED" ? r.verdict : r.state) : "PENDING"; },
  words: {MET: "met its primary endpoint", NOT_MET: "did not meet its primary endpoint", MIXED: "met some primary endpoints, not others",
    STOPPED_EFFICACY: "stopped early for efficacy", STOPPED_FUTILITY: "stopped early for futility", STOPPED_SAFETY: "stopped early for safety",
    STOPPED_OTHER: "stopped early for another reason", UNCLEAR: "the public record does not decide it", NO_EVIDENCE: "no posted results or paper found",
    NOT_ELIGIBLE: "not finished on the registry", NOT_FOUND: "not found on the registry", PENDING: "not yet read by validators"},
  source(seg, pmid) {
    if (!seg) return "";
    if (seg.startsWith("P")) return `paper <a href="https://europepmc.org/article/MED/${GFM.esc(pmid)}">PMID ${GFM.esc(pmid)}</a>`;
    return `registry segment <span class="mono">${GFM.esc(seg)}</span>`;
  },
  card(nct) {
    const s = GFM.sel.get(nct) || {}, v = GFM.ver.get(nct), lab = GFM.label(v);
    const pre = lab === "UNCLEAR" ? '<span class="meta">Closest evidence the model pointed to (not a verdict):</span><br>' : "";
    const q = v && v.quote ? `<blockquote>${pre}&ldquo;${GFM.esc(v.quote)}&rdquo;<br><span class="meta">${GFM.source(v.segment, v.paper_pmid)}</span></blockquote>` : "";
    const why = v && v.why ? `<div class="meta">${GFM.esc(v.why)}</div>` : "";
    const code = v && v.code ? `<div class="meta">Code check: <span class="mono">${GFM.esc(v.code)}</span>${v.model_verdict ? ` (the model said ${GFM.esc(v.model_verdict)})` : ""}</div>` : "";
    return `<article class="card"><div class="row"><a class="nct" href="https://clinicaltrials.gov/study/${GFM.esc(nct)}">${GFM.esc(nct)}</a>
      <span class="badge v-${lab}">${lab}</span></div><h3>${GFM.esc(s.title || (v && v.title) || "")}</h3>
      <div class="meta">${GFM.esc(GFM.words[lab] || "")}</div>${q}${why}${code}
      <div class="meta">${GFM.esc([s.phase || (v && v.phase), s.area || (v && v.area), s.endpoint_type || (v && v.endpoint_type), s.sponsor_class].filter(Boolean).join(" · "))}
      ${s.naive ? ` · plain p&lt;0.05 rule: <span class="mono">${GFM.esc(s.naive)}${s.p ? " (p " + GFM.esc(s.p) + ")" : ""}</span>` : ""}</div></article>`;
  },
  wilson(k, n) {
    if (!n) return [0, 0, 0];
    const z = 1.959963984540054, p = k / n, d = 1 + z * z / n, c = (p + z * z / (2 * n)) / d;
    const h = (z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d;
    return [p, Math.max(0, c - h), Math.min(1, c + h)];
  },
};
