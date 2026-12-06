// Gen for Med: the frozen, pre-registered trial selection (v1).
//
// Run it in a browser console on https://clinicaltrials.gov (same origin as the API v2):
//   1. paste this file;   2. await GFM.run();   3. GFM.rows(0, 500) and GFM.rows(500, 1000) give the JSON lines.
// Nothing here uses a model. Every feature is plain code over the registry record (ClinicalTrials.gov API v2).
// The rule (DESIGN.md section 6, data/selection/RULE.md) was written down before any validator run.

const GFM = (() => {
  const SALT = "gen-for-med|v1|";
  const TARGET_TOTAL = 1000, ALS_CAP = 150;
  const FIELDS = "NCTId,BriefTitle,OfficialTitle,Acronym,OverallStatus,WhyStopped,Phase,StartDate,PrimaryCompletionDate," +
    "CompletionDate,EnrollmentCount,EnrollmentType,LeadSponsorClass,LeadSponsorName,Condition,InterventionType,InterventionName," +
    "DesignAllocation,DesignMasking,DesignPrimaryPurpose,PrimaryOutcomeMeasure,PrimaryOutcomeTimeFrame,HasResults,ReferenceType," +
    "ReferencePMID,ResultsFirstPostDate,EligibilityCriteria,ArmGroupLabel,BriefSummary,StudyFirstPostDate,LastUpdatePostDate";
  const QUERY = {
    oncology: {"query.cond": "neoplasms", "filter.overallStatus": "COMPLETED,TERMINATED",
      "filter.advanced": "AREA[StudyType]INTERVENTIONAL AND AREA[DesignAllocation]RANDOMIZED AND AREA[Phase]PHASE3 AND " +
        "AREA[DesignPrimaryPurpose]TREATMENT AND AREA[PrimaryCompletionDate]RANGE[2010-01-01,2023-12-31]"},
    als: {"query.cond": "amyotrophic lateral sclerosis", "filter.overallStatus": "COMPLETED,TERMINATED",
      "filter.advanced": "AREA[StudyType]INTERVENTIONAL AND AREA[DesignAllocation]RANDOMIZED AND (AREA[Phase]PHASE2 OR " +
        "AREA[Phase]PHASE3) AND AREA[PrimaryCompletionDate]RANGE[MIN,2023-12-31]"},
  };
  const DRUG_TYPES = ["DRUG", "BIOLOGICAL", "GENETIC", "COMBINATION_PRODUCT"];
  const S = {};

  const P = (s) => s.protocolSection;
  const nctOf = (s) => P(s).identificationModule.nctId;
  const cut = (t, n) => (t || "").replace(/\s+/g, " ").trim().slice(0, n);

  async function sha(t) {
    const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t));
    return [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
  }

  async function pull(params) {
    let all = [], token = null;
    do {
      const p = new URLSearchParams(Object.assign({pageSize: "1000", fields: FIELDS}, params));
      if (token) p.set("pageToken", token);
      const r = await fetch("/api/v2/studies?" + p);
      if (!r.ok) throw new Error("ctgov " + r.status);
      const j = await r.json();
      all = all.concat(j.studies);
      token = j.nextPageToken;
    } while (token);
    return all;
  }

  // ---- registry-derived features (plain code; DESIGN.md section 7 lists every rule)
  const refsOf = (s) => (P(s).referencesModule || {}).references || [];
  const resultPmids = (s) => refsOf(s).filter((r) => r.type === "RESULT" && r.pmid).map((r) => r.pmid);
  const interventions = (s) => (P(s).armsInterventionsModule || {}).interventions || [];
  const isDrug = (s, extra) => interventions(s).some((i) => DRUG_TYPES.concat(extra || []).includes(i.type));
  const primaries = (s) => (P(s).outcomesModule || {}).primaryOutcomes || [];

  function endpointType(measure) {
    const m = (measure || "").toLowerCase();
    if (/overall survival|\bos\b/.test(m)) return "OS";
    if (/progression[- ]free|\bpfs\b|time to progression|\bttp\b/.test(m)) return "PFS";
    if (/(disease|event|relapse|recurrence|metastasis|invasive disease|distant)[- ]free|\b(dfs|efs|rfs|idfs|mfs)\b/.test(m)) return "EFS_DFS";
    if (/pathologic(al)? complete|\bpcr\b/.test(m)) return "PCR";
    if (/response rate|objective response|overall response|complete response|complete remission|\borr\b/.test(m)) return "RESPONSE";
    if (/alsfrs|functional rating|vital capacity|\bfvc\b|\bsvc\b|muscle strength|hhd|ataxia/.test(m)) return "FUNCTION";
    if (/survival|death|tracheostomy|ventilation/.test(m)) return "SURVIVAL_OTHER";
    if (/adverse|toxicit|safety|tolerab/.test(m)) return "SAFETY";
    if (/pain|nausea|vomiting|quality of life|fatigue|neutropenia|mucositis/.test(m)) return "SYMPTOM_SUPPORTIVE";
    if (/pharmacokinetic|\bauc\b|cmax|concentration|bioequival/.test(m)) return "PK";
    return "OTHER";
  }

  const NI_RE = /non[- ]?inferior|noninferior|equivalen/i;
  function niFlag(s) {
    const id = P(s).identificationModule, d = P(s).descriptionModule || {};
    const text = [id.officialTitle, id.briefTitle, d.briefSummary, ...primaries(s).map((o) => o.measure)].join(" ");
    return NI_RE.test(text) ? 1 : 0;
  }

  const BIOMARKER_RE = /\b(her2|erbb2|egfr|alk|ros1|braf|kras|nras|ras wild|pd-?l1|brca|hrd|msi-?h|dmmr|ntrk|ret|met exon|fgfr|idh1|idh2|flt3|npm1|bcr-?abl|philadelphia|pik3ca|esr1|hormone receptor[- ]positive|estrogen receptor[- ]positive|er-?positive|hr\+|cd20[- ]positive|cd33|cldn18|trop-?2|sod1|c9orf72|fus)\b/i;
  function biomarkerFlag(s) {
    const id = P(s).identificationModule, e = P(s).eligibilityModule || {};
    const inc = (e.eligibilityCriteria || "").split(/exclusion criteria/i)[0];
    return BIOMARKER_RE.test([id.officialTitle, id.briefTitle, inc].join(" ")) ? 1 : 0;
  }

  const MOD = [
    ["CELL", /car-?t|\bcell therapy|tisagenlecleucel|axicabtagene|lisocabtagene|idecabtagene|ciltacabtagene|stem cell|mesenchymal|nurown|tils?\b/i],
    ["GENETIC", /antisense|oligonucleotide|tofersen|sirna|gene therapy|aav/i],
    ["ADC", /vedotin|deruxtecan|govitecan|emtansine|ozogamicin|mafodotin|tesirine|soravtansine/i],
    ["CHECKPOINT", /pembrolizumab|nivolumab|atezolizumab|durvalumab|ipilimumab|avelumab|cemiplimab|tislelizumab|camrelizumab|sintilimab|toripalimab|tremelimumab|dostarlimab|spartalizumab|serplulimab|penpulimab|sugemalimab|retifanlimab/i],
    ["ANTIBODY", /mab\b|mab /i],
    ["KINASE_INHIBITOR", /nib\b|nib /i],
    ["HORMONAL", /letrozole|anastrozole|exemestane|tamoxifen|fulvestrant|enzalutamide|abiraterone|apalutamide|darolutamide|leuprolide|leuprorelin|goserelin|degarelix|triptorelin|bicalutamide|elacestrant/i],
    ["CHEMO", /platin|taxel|rubicin|fluorouracil|5-fu|capecitabine|gemcitabine|cyclophosphamide|etoposide|pemetrexed|irinotecan|vincristine|vinorelbine|temozolomide|cytarabine|azacitidine|decitabine|bendamustine|methotrexate|ifosfamide|eribulin|trabectedin|melphalan|chemotherapy|folfox|folfiri|s-1\b|tegafur/i],
    ["VACCINE", /vaccine/i],
  ];
  function modality(s) {
    const names = interventions(s).map((i) => i.name || "").join(" | ");
    for (const [k, re] of MOD) if (re.test(names)) return k;
    return "OTHER";
  }

  const AREA = [
    ["BREAST", /breast/i], ["LUNG", /lung|nsclc|sclc|mesothelioma|thoracic/i], ["COLORECTAL", /colorectal|colon|rectal|rectum/i],
    ["PROSTATE", /prostat/i], ["HEMATOLOGIC", /leukemia|leukaemia|lymphoma|myeloma|myelodysplastic|mds\b|myelofibrosis|hodgkin|waldenstr|aml\b|cll\b/i],
    ["GI_OTHER", /gastric|stomach|pancrea|hepatocellular|liver|esophag|oesophag|biliary|cholangio|gastroesophageal|gist|anal\b|neuroendocrine/i],
    ["GENITOURINARY", /bladder|urothelial|renal|kidney|testicular|germ cell/i], ["GYNECOLOGIC", /ovar|cervi|endometri|uter|fallopian|peritoneal/i],
    ["HEAD_NECK", /head and neck|nasopharyn|oropharyn|laryn|oral cavity|thyroid|salivary/i], ["SKIN", /melanoma|skin|basal cell|merkel/i],
    ["BRAIN", /glioma|glioblastoma|brain|astrocytoma|medulloblastoma/i], ["SARCOMA", /sarcoma|osteosarcoma|ewing/i],
  ];
  function area(s, cohort) {
    if (cohort === "ALS") return "ALS";
    const c = ((P(s).conditionsModule || {}).conditions || []).join(" | ") + " | " + P(s).identificationModule.briefTitle;
    for (const [k, re] of AREA) if (re.test(c)) return k;
    return "OTHER_ONCOLOGY";
  }

  function stopReason(s) {
    const st = P(s).statusModule;
    if (st.overallStatus !== "TERMINATED") return "";
    const w = (st.whyStopped || "").toLowerCase();
    if (/futil/.test(w)) return "FUTILITY";
    if (/efficacy|benefit|met (its|the) primary|positive|overwhelming/.test(w)) return "EFFICACY_WORDS";
    if (/safety|toxicit|adverse|death/.test(w)) return "SAFETY";
    if (/accru|enrol|recruit|slow/.test(w)) return "ACCRUAL";
    if (/business|sponsor decision|strategic|portfolio|commercial|funding|financ/.test(w)) return "BUSINESS";
    return w ? "OTHER" : "NONE_GIVEN";
  }

  function pnum(v) {
    if (v == null) return null;
    const t = String(v).replace(/\s/g, "").replace(/^p/i, "").replace(/^[=:]/, "");
    const m = t.match(/^([<>≤≥]=?)?(\d*\.?\d+(e-?\d+)?)/i);
    if (!m) return null;
    let x = parseFloat(m[2]);
    if (m[1] && m[1].startsWith("<") && x <= 0.05) x = x / 2;  // "<0.001" counts as below its bound
    return x;
  }

  // The plain rule under test (the one Readout Ledger and the escrow adjudicator use): the first PRIMARY outcome
  // measure in the posted results, its first analysis that has a p-value; MET if p < 0.05, NOT_MET if p >= 0.05,
  // VOID if there are no posted results or no parseable p-value.
  function naive(om) {
    const out = {naive: "VOID", p: "", ni_type: "", n_primary_results: 0, n_primary_p_lt05: 0, n_primary_analysed: 0};
    if (!om || !om.outcomeMeasures) return out;
    const prim = om.outcomeMeasures.filter((m) => m.type === "PRIMARY");
    out.n_primary_results = prim.length;
    let first = null;
    for (const m of prim) {
      const a = (m.analyses || []).find((x) => pnum(x.pValue) != null);
      if (a) {
        out.n_primary_analysed++;
        if (pnum(a.pValue) < 0.05) out.n_primary_p_lt05++;
        if (!first) first = a;
      }
    }
    if (prim.length && prim[0].analyses && prim[0].analyses.length) out.ni_type = prim[0].analyses[0].nonInferiorityType || "";
    const a0 = prim.length ? (prim[0].analyses || []).find((x) => pnum(x.pValue) != null) : null;
    if (a0) { out.p = String(a0.pValue).slice(0, 16); out.naive = pnum(a0.pValue) < 0.05 ? "MET" : "NOT_MET"; }
    return out;
  }

  function row(s, cohort, om) {
    const p = P(s), id = p.identificationModule, st = p.statusModule, d = p.designModule || {}, sp = p.sponsorCollaboratorsModule || {};
    const prim = primaries(s);
    return Object.assign({
      nct: id.nctId, cohort, hash: s.__h, acronym: cut(id.acronym, 30), title: cut(id.briefTitle, 160),
      status: st.overallStatus, why_stopped: cut(st.whyStopped, 160), stop_reason_keyword: stopReason(s),
      phase: (d.phases || []).join("/"), start: ((st.startDateStruct || {}).date || "").slice(0, 7),
      primary_completion: ((st.primaryCompletionDateStruct || {}).date || "").slice(0, 7),
      enrollment: (d.enrollmentInfo || {}).count || 0, enrollment_type: (d.enrollmentInfo || {}).type || "",
      sponsor_class: (sp.leadSponsor || {}).class || "", sponsor: cut((sp.leadSponsor || {}).name, 80),
      masking: ((d.designInfo || {}).maskingInfo || {}).masking || "", arms: ((p.armsInterventionsModule || {}).armGroups || []).length,
      conditions: cut(((p.conditionsModule || {}).conditions || []).slice(0, 4).join("; "), 120), area: area(s, cohort),
      interventions: cut(interventions(s).map((i) => i.name).slice(0, 6).join("; "), 160), modality: modality(s),
      n_primary_registered: prim.length, primary_outcome_1: cut((prim[0] || {}).measure, 200), primary_outcome_2: cut((prim[1] || {}).measure, 160),
      endpoint_type: endpointType((prim[0] || {}).measure), non_inferiority_words: niFlag(s), biomarker_words: biomarkerFlag(s),
      has_results: s.hasResults ? 1 : 0, result_pmids: resultPmids(s).slice(0, 5).join(";"),
      results_first_posted: ((st.resultsFirstPostDateStruct || {}).date || ""), last_update: ((st.lastUpdatePostDateStruct || {}).date || ""),
    }, naive(om));
  }

  async function run() {
    S.version = await fetch("/api/v2/version").then((r) => r.json());
    S.pulled_at = new Date().toISOString();
    const onc = (await pull(QUERY.oncology)), als = (await pull(QUERY.als));
    S.counts = {oncology_query: onc.length, als_query: als.length};
    const oncOk = onc.filter((s) => isDrug(s) && (s.hasResults || resultPmids(s).length > 0));
    const alsOk = als.filter((s) => isDrug(s, ["DIETARY_SUPPLEMENT"]));
    for (const s of oncOk.concat(alsOk)) s.__h = await sha(SALT + nctOf(s));
    const byHash = (x, y) => (x.__h < y.__h ? -1 : 1);
    oncOk.sort(byHash); alsOk.sort(byHash);
    const alsSel = alsOk.slice(0, ALS_CAP), oncSel = oncOk.slice(0, TARGET_TOTAL - alsSel.length);
    S.counts.oncology_eligible = oncOk.length; S.counts.als_eligible = alsOk.length;
    S.counts.oncology_selected = oncSel.length; S.counts.als_selected = alsSel.length;
    const sel = oncSel.map((s) => [s, "ONCOLOGY"]).concat(alsSel.map((s) => [s, "ALS"]));
    const om = {};
    const withRes = sel.filter(([s]) => s.hasResults).map(([s]) => nctOf(s));
    for (let i = 0; i < withRes.length; i += 50) {
      const p = new URLSearchParams({"filter.ids": withRes.slice(i, i + 50).join(","), pageSize: "100", fields: "NCTId,OutcomeMeasuresModule"});
      const j = await fetch("/api/v2/studies?" + p).then((r) => r.json());
      for (const s of j.studies) om[nctOf(s)] = (s.resultsSection || {}).outcomeMeasuresModule || null;
    }
    S.raw = sel; S.om = om;
    S.rows = sel.map(([s, c]) => row(s, c, om[nctOf(s)]));
    return {version: S.version, pulled_at: S.pulled_at, counts: S.counts};
  }

  return {run, S, QUERY, SALT, rows: (a, b) => S.rows.slice(a, b).map((r) => JSON.stringify(r)).join("\n"), naive, endpointType, pnum};
})();
