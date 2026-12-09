// Gen for Med static site. Reads data/selection.json (the frozen 1,000), data/verdicts.json (read back from the ONE
// canonical contract by tools/readback.py) and data/contract.json. No trackers, no external requests.
// Research record, not medical advice.
const GFM = {
  sel: null, ver: null, contract: null, nonCancer: new Set(),
  async load() {
    const [s, v, nc] = await Promise.all([fetch("data/selection.json").then((r) => r.json()), fetch("data/verdicts.json").then((r) => r.json()),
      fetch("data/non-cancer.json").then((r) => r.json()).catch(() => ({rows: []}))]);
    GFM.nonCancer = new Set((nc.rows || []).map((x) => x.nct));
    GFM.sel = new Map(s.rows.map((r) => [r.nct, r]));
    GFM.ver = new Map(v.rows.map((r) => [r.nct, r]));
    GFM.meta = {selection: s, verdicts: v};
    return GFM;
  },
  esc: (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c])),
  label(r) { return r ? (r.state === "RULED" ? r.verdict : r.state) : "NOT_IN_RECORD"; },
  // plain words first; the code stays in small print
  short: {MET: "Met", NOT_MET: "Not met", MIXED: "Mixed", STOPPED_EFFICACY: "Stopped early: clear benefit", STOPPED_FUTILITY: "Stopped early: unlikely to work",
    STOPPED_SAFETY: "Stopped early: safety", STOPPED_OTHER: "Stopped early: other reason", UNCLEAR: "Undecided", NO_EVIDENCE: "Nothing to read",
    NOT_IN_RECORD: "Not in the record"},
  words: {MET: "The trial met its main goal.", NOT_MET: "The trial did not meet its main goal.", MIXED: "Some main goals (or some drug arms) were met, others were not.",
    STOPPED_EFFICACY: "Stopped early because the trial's own interim look showed clear benefit.", STOPPED_FUTILITY: "Stopped early because the trial was unlikely to meet its goal.",
    STOPPED_SAFETY: "Stopped early for safety.", STOPPED_OTHER: "Stopped early for a reason that says nothing about whether the drug worked (for example slow enrolment or a business decision).",
    UNCLEAR: "The public record does not decide it, so no verdict is given.", NO_EVIDENCE: "No posted results and no results paper were found.",
    NOT_IN_RECORD: "This trial has not been added to the record. Anyone can add it."},
  why: {M_UNCLEAR: "the AI readers said the evidence does not decide it", S_SCHEMA: "the AI's answer was incomplete",
    Q_SHORT: "the quote was too short or too long to check", Q_NOT_ON_PAGE: "the quoted words were not found on the fetched record",
    Q_NOT_PRIMARY: "the quote was not about the main goal", Q_SECONDARY: "the quote was about a secondary result, a subgroup or an exploratory analysis",
    Q_VALUES_ONLY: "the quote gave one group's number, not a comparison", Q_CRITERION: "the quote stated a rule (such as the significance level), not a result",
    Q_SAFETY_ONLY: "every main goal was a safety count with nothing to meet", Q_STOP_REASON: "the stop reason did not match the verdict",
    Q_HEDGE: "the quote said the result was a trend or not significant", Q_CONTRADICTS: "the quote said the opposite of the verdict",
    Q_NO_THRESHOLD: "a one-group trial with no target rate stated", C_REGISTRY_CONFLICT: "the registry's own main p-values were all 0.05 or higher",
    Q_DIRECTION: "the registry number alone cannot show which group it favours",
    Q_DEFINITION: "the quote was the registered description of the goal, not a result (version 2.4 check)",
    Q_RANGE: "the quoted range includes \"no difference\" (version 2.4 check)"},
  endpoint: {OS: "how long patients lived", PFS: "time before the cancer grew", EFS_DFS: "time free of the disease coming back", RESPONSE: "tumour shrinkage",
    PCR: "tumour gone at surgery", FUNCTION: "physical function", SURVIVAL_OTHER: "survival", SAFETY: "side effects", SYMPTOM_SUPPORTIVE: "symptoms",
    PK: "drug levels in the blood", OTHER: "other"},
  sponsor: {INDUSTRY: "a company", NIH: "government", FED: "government", OTHER_GOV: "government", NETWORK: "an academic network", OTHER: "a university or hospital"},
  source(r) {
    const seg = r.segment || "";
    if (seg.startsWith("P")) return `results paper <a href="https://europepmc.org/article/MED/${GFM.esc(r.paper_pmid || seg.slice(1).split(".")[0])}">PubMed ${GFM.esc(r.paper_pmid || seg.slice(1).split(".")[0])}</a>${r.paper_journal ? ", " + GFM.esc(r.paper_journal) : ""}${r.paper_year ? " " + GFM.esc(r.paper_year) : ""}`;
    if (seg.startsWith("R.result")) return `results posted on <a href="https://clinicaltrials.gov/study/${GFM.esc(r.nct)}?tab=results">ClinicalTrials.gov</a>`;
    if (seg.startsWith("R.why")) return `the registry's reason for stopping`;
    if (seg.startsWith("X.")) return `a page added with new evidence`;
    return seg ? "the registry record" : "";
  },
  card(nct) {
    const s = GFM.sel.get(nct) || {}, v = GFM.ver.get(nct), lab = GFM.label(v);
    const decided = v && v.state === "RULED" && v.verdict !== "UNCLEAR";
    let q = "";
    if (v && v.quote) {
      const pre = decided ? "The verdict rests on:" : "Closest evidence the AI pointed to (not a verdict):";
      const ctx = v.context && v.context.length > v.quote.length + 3 ? `<details><summary class="meta">Show it in place${(v.segment || "").startsWith("R.result") ? " (the whole posted analysis)" : " (its sentence)"}</summary><div class="meta">${GFM.esc(v.context)}</div></details>` : "";
      q = `<blockquote><span class="meta">${pre}</span><br>&ldquo;${GFM.esc(v.quote)}&rdquo;<br><span class="meta">From ${GFM.source(v)}</span>${ctx}</blockquote>`;
    }
    const why = v && v.why ? `<div class="meta">AI's one-line reason: ${GFM.esc(v.why)}</div>` : "";
    const fine = v ? `<div class="fine">Why no verdict: ${v.code ? GFM.esc(GFM.why[v.code] || v.code) + ` <span class="mono">(${GFM.esc(v.code)}${v.model_verdict && v.model_verdict !== "UNCLEAR" ? "; the AI first said " + GFM.esc(v.model_verdict) : ""})</span>` : "-"} · record entry ${GFM.esc(v.ruling)} · ${GFM.esc(v.rulings)} ruling(s) for this trial · <span class="mono">${GFM.esc(lab)}</span></div>` : "";
    const fineDecided = v && decided ? `<div class="fine">Record entry ${GFM.esc(v.ruling)} · ${GFM.esc(v.rulings)} ruling(s) for this trial · <span class="mono">${GFM.esc(lab)} · ${GFM.esc(v.design)}</span></div>` : "";
    const ep = (v && v.endpoint_type) || s.endpoint_type, ph = ((v && v.phase) || s.phase || "").replace(/PHASE/g, "Phase ").replace("/", " / ");
    const facts = [ph, ep ? "main goal: " + (GFM.endpoint[ep] || ep.toLowerCase()) : "", (v && v.sponsor_class) || s.sponsor_class ? "run by " + (GFM.sponsor[(v && v.sponsor_class) || s.sponsor_class] || "other") : ""].filter(Boolean).join(" · ");
    const nc = GFM.nonCancer.has(nct) ? `<div class="meta"><b>Not a cancer trial.</b> It is in the list because the registry's "neoplasms" search reaches beyond cancer (data/non-cancer.json).</div>` : "";
    const plain = s.naive ? `<div class="fine">Simple rule (first main result p &lt; 0.05): ${s.naive === "VOID" ? "no answer" : s.naive === "MET" ? "says met" : "says not met"}${s.p ? " (p " + GFM.esc(s.p) + ")" : ""}</div>` : "";
    return `<article class="card"><div class="row"><a class="nct" href="https://clinicaltrials.gov/study/${GFM.esc(nct)}">${GFM.esc(nct)}</a>
      <span class="badge v-${lab}">${GFM.esc(GFM.short[lab] || lab)}</span></div><h3>${GFM.esc((v && v.title) || s.title || "")}</h3>
      <div class="meta">${GFM.esc(GFM.words[lab] || "")}</div>${nc}${q}${why}<div class="meta">${GFM.esc(facts)}</div>${decided ? fineDecided : fine}${plain}</article>`;
  },
  pc: (x) => x == null ? "-" : Math.round(100 * x) + "%",
  frac: (x) => !x || !x.n ? "n/a" : `${x.k} of ${x.n} (${Math.round(100 * x.wilson[0])}%)`,
  range: (w) => !w || w[0] == null ? "" : `<span class="hint">95% range ${Math.round(100 * w[1])}-${Math.round(100 * w[2])}%</span>`,
};
// every page shows the one record it reads
fetch("data/contract.json").then((r) => r.json()).then((c) => {
  GFM.contract = c;
  document.querySelectorAll(".record").forEach((el) => {
    el.innerHTML = `The record: one GenLayer contract, <span class="mono">${GFM.esc(c.address)}</span> (GenLayer Studio test network, ${GFM.esc(c.version)}), ${GFM.esc(c.read_back_trials)} trials read back from it.`;
  });
}).catch(() => {});
