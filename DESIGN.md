# Gen for Med: design

Brilliant Nodes, December 2026. A GenLayer Intelligent Contract and an open dataset. Research record, not medical
advice. Test GEN only; no money, no token, no trading.

## 1. In one screen

```
submit("NCT02429427,NCT01806259,...")      ->  per trial: state, verdict, design, quote, segment, ruling number
get_trial("NCT02429427")                   ->  registry facts (code) + every ruling with its quote and evidence hash
tally("endpoint_type")                     ->  {"PFS": {"MET": 61, "NOT_MET": 40, ...}, "OS": {...}}
reopen("NCT01404260", "https://pubmed.ncbi.nlm.nih.gov/.../")   ->  a new link naming the trial (weak in v2.3); the old ruling stays in history
recorded("NCT02429427,NCT05021536")        ->  which of these the record holds (never raises)
seal_forecast("NCT0XXXXXXX", 5800, "Del Paggio PFS base rate ...")   ->  sealed now, scored by code later
```

**Problem.** No open, checkable record says which finished drug trials met their main goal. The standard success
rates (BIO/Informa/QLS) come from paid databases and count whether a drug moved to the next phase, not whether a trial
met its endpoint. Open machine-learning labels are weak (CTO: automated, partly trained to match TOP) or licensed for
non-commercial use only (TOP). Press releases blur misses into wins (spin in 47% of press releases, Yavchitz 2012).

**One record (v2.3, audit C1).** Every verdict on the site, the CLI and the dataset is read back from ONE contract
(`docs/data/contract.json`), written by one code version (v2.3). The earlier development runs (v1 to v2.2, 57
throwaway contracts) are listed in `data/dev-runs/` and are not used.

**Solution.** Anyone submits finished trials by registry number. Each GenLayer validator, running its own model,
fetches the record itself (ClinicalTrials.gov API v2; the results paper from Europe PMC) and must agree a verdict and
a design type per trial. Each verdict carries a quote that code verifies is inside one evidence segment AND is about
the primary outcome. Everything that is not judgement (phase, status, sponsor class, area, enrolment, dates,
biomarker words, the plain p < 0.05 rule) is computed by code from the registry record.

## 2. Verdicts, designs and states

| verdicts (validators) | designs (validators) | states (code, no model) |
|---|---|---|
| MET, NOT_MET, MIXED, STOPPED_EFFICACY, STOPPED_FUTILITY, STOPPED_SAFETY, STOPPED_OTHER, UNCLEAR | SUPERIORITY, NON_INFERIORITY (equivalence too), SINGLE_ARM, OTHER | RULED (read by validators), NO_EVIDENCE (no posted results, no paper, no stop reason). Never written (v2.3): NOT_ELIGIBLE (not interventional; or not completed/terminated, except a registry status that lapsed to "unknown" or "active, not recruiting" after the trial's own primary completion month), NOT_FOUND, NO_ANSWER (the model call failed or gave no answer for the trial) |

Definitions are in `docs/rulebook.md` (v1) and `docs/rulebook-v2.md` (v2 adds 14 rules written after the two blind
labelling passes); the prompt of contract v2 and later carries a short form of v2. Every ruling stores the contract
version (`version` view). Earlier versions are in `contracts/archive/`.

## 3. Interface

Writes:
- `submit(ncts)`: a comma list of 1-10 registry numbers (NCT + 8 digits, distinct, not yet recorded). One
  `gl.vm.run_nondet_unsafe` per transaction. A registry failure writes nothing (`FETCH_FAILED`), so the trials stay open.
- `reopen(nct, extra_url)` (v2.3, audit H8): a recorded trial, **only with new evidence**: either `extra_url`, a page
  on an allow-list (clinicaltrials.gov, www.ebi.ac.uk, europepmc.org, pubmed / pmc / www.ncbi.nlm.nih.gov,
  www.fda.gov, www.ema.europa.eu) that names the trial's NCT id and was not used for this trial before; or no url and a
  registry `last_update` newer than the current ruling's. Otherwise the transaction is refused and nothing is
  written. At most 2 reopens per account per trial, at most once a day per account (a per-trial limit let one account
  use it up). A new decided verdict becomes current; a new UNCLEAR or NO_EVIDENCE is kept in the history but never
  replaces a decided verdict. **Audit 2 limits of v2.3:** "not used before" compares the exact link text, so
  `...?v=0` and `...?v=1` count as two new pages, and the new verdict need not rest on the new page; with fresh
  accounts a decided verdict can be asked again (probe P1). `reopen` parses the stored record at the start and again
  inside `_store`, which Studio is known to garble for long strings; reopen has never run on the canonical record.
  v2.4 reads the record once and closes the query-string trick; the record stays on v2.3 (see "Contract v2.4" below).
  v2.4 compares text, not meaning: the same paper under another address, or a page restating numbers already read,
  still counts as new, so it makes re-asking harder but does not end it. The agreement of independent validators is
  the real guard, and every ruling stays in the public history.

**Contract v2.4** (`contracts/gen_for_med_v24.py`; demo contract `0xD68512bA12d375fc67e8d6350CBCd93AF1de73dA`, run in
`examples/demo-v24.json`). Changes from v2.3, all from the second audit (8 Dec 2026):
- *Read once.* `reopen` parses the stored record and the current ruling once and passes the record to `_store`;
  `forecast_board` caches each parsed trial per call (Studio can garble a long storage string read twice in one call).
- *Page identity.* `url_key`: no fragment, no query string, host and path lower-cased, percent-escapes decoded,
  repeated and trailing slashes dropped. The page is fetched as given minus the fragment (`fetch_url`), but "used
  before" compares keys, so `...?v=0` and `...?v=1` are one page.
- *New substance.* A decided reopen ruling becomes current only if (url route) its quote is on `X.extra` and on no other
  segment of the fetched record (`rests_on_new_page`; the leader's `new_source` flag is re-checked by code on every
  validator's own evidence), or (registry route) it rests on a segment that did not exist at the current ruling, or on
  the current ruling's segment with changed text. Otherwise the ruling is kept in history with `kept_why` and the
  current verdict stays (fails safe). The model prompt asks it to quote `[X.extra]` when the page reports the primary
  result.
- *Quote checks.* `Q_DEFINITION`: MET / NOT_MET / MIXED cannot rest on `R.primary.*`, `R.title`, `R.status` or `R.design`.
  `Q_RANGE`: a superiority MET is UNCLEAR when the quote (plus, for a posted analysis, its estimate) gives at least one
  95%-or-wider interval with a named measure and every such interval includes the null (1 for ratios, 0 for
  differences; a bound equal to the null counts as including it).
- *Forecasts.* At most 50 per account (`MAX_FORECASTS_PER_ACCOUNT`); the whole board may hold 20,000.
- Not changed: `X.extra` still counts as a paper segment (audit finding 18 suggested its own kind and a peer-review or
  regulator requirement for a MET resting on it alone).

**Contract v2.4.1** (`contracts/gen_for_med_v241.py`; demo contract `0x3dEe32102D8ee41DF872D92f6fFa0C2eB7e0bAC5`, run in
`examples/demo-v241.json`). Changes from v2.4 (third audit, 9 Dec 2026, and its own first demo):
- *Page identity.* `url_key` resolves `.` and `..` segments (never above the host) and maps the known addresses of
  one paper to one key: `paper:pmid<N>` for PubMed, NCBI BioC JSON/XML (unicode or ascii), `www.ncbi.nlm.nih.gov/pubmed`,
  Europe PMC `article|abstract/MED`; `paper:pmc<N>` for any path segment `PMC<N>` (PMC, NCBI PMC, Europe PMC, REST full
  text).
- *Words already used.* A decided reopen ruling on `X.extra` whose quote shares its token sequence with a quote
  already taken from a reopen page for the trial (`rec["quotes"]`, or the current ruling's `X.extra` quote) is kept in
  history without replacing the verdict (`same_words`).
- *Per-trial cap.* At most `MAX_REOPENS_PER_TRIAL` = 10 stored reopens per trial (the global `RULING_CAP` could
  otherwise be filled through one trial by many accounts).
- *Quote checks.* `Q_DEFINITION` also covers the results header `R.result.N`. `Q_RANGE` also reads a named ratio or
  difference followed by "(lo-hi)" with no "CI" (95% assumed), "[lo to hi], 95% CI", and "95 percent"; it looks 150
  characters back for the measure; it applies to STOPPED_EFFICACY; and a superiority MET is refused when the first
  posted analysis of ANY primary result (not a non-inferiority or equivalence test) has a 95%-or-wider interval that
  includes the null (`primary_ranges_include_null`). A MET or MIXED cannot rest on a posted analysis whose own text
  says "nominal p-value", "nominal HR", "descriptive analysis" or similar (`NOMINAL_RE`, `Q_SECONDARY`). The last two
  came from the first v2.4.1 deployment (`0x4650Cbe3...`), where KEYNOTE-040's second primary result ("Updated Final
  OS", marked "Nominal p-value Nominal HR") carried a MET.
- *Context.* When a paper quote's sentence cannot be found, the stored context is a window around the quote
  (`window_of`), not the head of the segment.
- Still open: a page restating the registry in other words; the same paper under its PubMed and PMC numbers, or at an
  unmapped address; preprints as reopen pages (`X.extra` keeps the kind `PAPER`); redirects (untested); the global
  forecast and ruling caps against many accounts across many trials.
- `seal_forecast(nct, prob_bp, formula)`: deterministic. A probability (basis points) that the trial will be MET, with
  the formula in words, only before the trial is ruled; one per account per trial.

Views: `recorded(ncts)`, `get_trial`, `get_ruling`, `list_trials(start, count)`, `totals`, `tally(dimension)` (integer counts per
group: area, phase, endpoint_type, modality, sponsor_class, biomarker_words, ni_words, design, status, has_results,
enrollment_band, primary_completion_year), `forecast_board` (Brier score in units of 1e-8 once ruled; MET and
STOPPED_EFFICACY score 1; NOT_MET, MIXED, STOPPED_FUTILITY, STOPPED_SAFETY score 0; STOPPED_OTHER and UNCLEAR stay
unscored), `check_preview(study_json, paper_json, answer_json)` (the code checks with no model or fetch; v2.3 applies the same
month rule for lapsed registry statuses as `submit`).

**Appeals are two different things.** (1) GenLayer's native appeal: during the finality window anyone can appeal a
`submit` or `reopen` transaction through the consensus layer; more validators re-judge the *same* input. No contract
method is involved. (2) `reopen`: a *new* transaction with *new* evidence (newly posted results, a paper, a regulator
page); the previous ruling is kept.

## 4. What each node does (the non-deterministic half)

1. **Fetch** (v2.1): one ClinicalTrials.gov request for the whole batch (`/api/v2/studies?filter.ids=...&fields=...`);
   one Europe PMC request for every registry-linked paper (RESULT and DERIVED PubMed ids); one Europe PMC search per
   trial that has no posted primary p-value or no linked paper (a search for that NCT id alone, so the hit is
   attributable: Europe PMC matches the id in abstracts, full texts and metadata); and, for at most 3 trials per batch
   with no posted primary p-value, the open-access full text (`/{PMCID}/fullTextXML`), cut by code to at most 3
   Results paragraphs that speak of the primary outcome. Each trial gets at most 2 papers: the registry-linked one
   (a RESULT link that names only other NCT ids is skipped as a wrong link, rulebook v2 (l)) and the best paper from
   its own search (naming the NCT id first, then papers indexed as clinical trials; never reviews, meta-analyses,
   letters or protocols). Europe PMC calls get a second try. Batches of 5 trials in the full run (10 was too heavy
   for Studio's validators once full texts were added).
2. **Facts** (code): `facts_of(study)`, section 7.
3. **Evidence segments** (code): the record is cut into short numbered segments: title, status, design, why stopped,
   each registered primary outcome, each posted primary result (title, each group's value, and for each analysis: the
   p-value alone, the estimate with its interval, the method and hypothesis, the comments), the paper's title and
   abstract (at most 3,200 characters).
4. **Model** (one call per group of trials, at most 42,000 characters of evidence per call): the evidence is fenced
   between two lines carrying a tag hashed from the evidence; the prompt says text inside the fence is data. Page text
   is NFKC-normalised, with zero-width and bidi characters removed.
5. **Code checks** (`check_trial`). A verdict becomes UNCLEAR, with a code, if:
   - `S_SCHEMA`: not a valid verdict and design (v2.3: a trial with NO answer is NO_ANSWER and is not written);
   - `Q_SHORT`: the quote is under 12 or over 320 characters;
   - `Q_NOT_ON_PAGE`: the quote's words are not, in order, inside one segment (the segment id is a hint: if the words
     are inside another segment, that segment is used; v2.2: or across one rendered posted analysis). A quote with
     "..." (v2.3, audit H2) is accepted only if every piece has at least 2 words, all pieces lie in ONE sentence in
     order, at most 80 characters are skipped each time, and the skipped text holds no negation, hedge or contrast
     word (not, no, never, without, fail..., trend..., non..., secondary, exploratory, subgroup, but, however,
     although, whereas, while, except);
   - `Q_NOT_PRIMARY`: the quote is not about a primary outcome (it must come from a primary-outcome segment, say
     "primary endpoint/outcome", use the name of a primary endpoint type such as "progression-free", or share a
     distinctive word with a registered primary outcome). For a paper quote, the quote's own sentence (at most two
     sentences, v2.3) may name the endpoint. v2.3: "hazard ratio ... death" counts as overall survival only as "death
     from any cause", and the weak aliases (that one, a bare "survival", a bare "death") never count when the quote
     mentions progression, relapse, recurrence or an event-free endpoint;
   - `Q_SECONDARY`: the quote speaks of a secondary, exploratory, subgroup, post-hoc or per-protocol result;
   - `Q_VALUES_ONLY`: MET, NOT_MET or MIXED resting only on one group's number (single-arm designs excepted);
   - `Q_HEDGE`: MET (or STOPPED_EFFICACY) quoting "trend", "numerically", "did not reach", "not statistically
     significant", "not formally tested" and similar;
   - `Q_CONTRADICTS`: NOT_MET quoting a success sentence with no negation;
   - `Q_STOP_REASON`: a STOPPED_* verdict whose quote does not state that reason (futility words for FUTILITY;
     efficacy words and no futility words for EFFICACY; harm words for SAFETY);
   - `Q_CRITERION`: MET, NOT_MET or MIXED quoting a rule (significance level, sample size, power) with no result in it;
   - rulebook v2 checks: `Q_STOP_REASON` also when a futility or efficacy stop is credited to another trial's result
     (that is STOPPED_OTHER), when NOT_MET quotes a closure at a futility look (STOPPED_FUTILITY), when MET quotes a
     stop or unblinding at an efficacy boundary (STOPPED_EFFICACY), and when STOPPED_OTHER quotes a data-driven reason
     (futility words, or "interim / clinical data" with no finding, which is UNCLEAR); `Q_SECONDARY` for nominal,
     descriptive or exploratory estimates; `Q_SAFETY_ONLY` when every registered primary is a safety outcome and no
     margin is used; `Q_NO_THRESHOLD` for a single-arm verdict when no prespecified rate is stated anywhere in the
     primary-outcome or paper segments. A stop reason may sit in the clause next to the quote (within 220 characters);
   - `C_REGISTRY_CONFLICT`: MET with design SUPERIORITY while every posted primary p-value is 0.05 or higher;
   - `Q_DIRECTION` (v2.3, audit H7): MET or STOPPED_EFFICACY resting on a posted analysis whose hazard ratio is above 1
     with its whole interval above 1, when nothing in the analysis says which group it favours (it may be a
     significant result against the drug).
   The model's own verdict is kept as `model_verdict`, so every downgrade is visible. v2.3 (audit L7) also stores the
   quote **in place** (`context`, at most 600 characters): the whole posted analysis (p-value, estimate with interval,
   method, hypothesis, comments) for a registry quote, or the sentence(s) holding a paper quote.

## 5. Consensus

`gl.vm.run_nondet_unsafe(leader_fn, validator_fn)`. The validator:
1. checks the leader's result shape (`well_formed`: known states, verdicts, designs and codes; bounded strings; no
   extra keys; the trial list exactly the submitted list in order);
2. accepts a leader `FETCH_FAILED` (nothing is written), and a leader's NO_ANSWER for a trial when the facts match
   (nothing is written for that trial; v2.3, audit H3);
3. fetches the batch itself; its registry **facts and state** for each trial must equal the leader's exactly;
4. checks each leader quote on its own copy of the evidence, with no model: the code must give the leader's verdict,
   design, segment and stored context (a leader cannot store a quote that is not on the page or not about the primary
   outcome, nor a forged context);
5. reads with its own model, applies the same checks, and requires, for every trial the leader did not mark UNCLEAR,
   the **same verdict and the same design**. A leader's UNCLEAR is accepted by anyone: abstaining only costs coverage,
   and it never replaces a decided verdict. A validator whose own model gave no answer cannot confirm a decided
   leader verdict (it votes no).

The runner (`tools/run_canonical.py`) counts a transaction only when Studio reports `result_name` MAJORITY_AGREE (the
v2.2 runner counted any FINALIZED status, which let three batches without agreement through: audit H3). The published
data are read back from the contract, never taken from receipts. Agreement is per transaction (up to 5 trials).

Consensus is narrowed to {verdict, design} on purpose (review point 7): exact agreement on many model fields fails
too often, and everything else is code.

## 6. The frozen selection (pre-registered)

`data/selection/RULE.md`, `FREEZE.json`, `selection-v1.jsonl/.csv`, `ncts-v1.txt`. Frozen on 6 Dec 2026, 20:40 Dubai
time, before any validator run, from ClinicalTrials.gov API v2.0.5 (data timestamp 2026-12-04T10:00:05):
- cancer: condition "neoplasms", interventional, randomized, phase 3, primary purpose treatment, completed or
  terminated, primary completion 2010-2023, a drug/biologic/genetic/combination intervention, and posted results or a
  RESULT paper link: 1,492 eligible;
- ALS: "amyotrophic lateral sclerosis", interventional, randomized, phase 2 or 3, completed or terminated, primary
  completion up to 2023, a drug/biologic/genetic/combination/supplement intervention: 114 eligible (all kept);
- order: sha256("gen-for-med|v1|" + NCT) ascending; ALS up to 150, cancer fills to 1,000: **886 cancer + 114 ALS**.
  (Audit 3: 86 of the 886 are not cancer trials, because the "neoplasms" search reaches beyond cancer; they are
  labelled by a fixed word rule in `tools/noncancer.py` / `data/selection/non-cancer-v1.csv`, and rates are shown with
  and without them.)

The plan was 850 + 150; only 114 ALS trials exist under the rule, so the gap went to cancer (said openly in RULE.md).

## 7. Registry-derived features (code)

`facts_of` (contract) and `tools/freeze_selection.js` (selection) apply the same keyword rules, with two known
differences (audit M6): (a) a cancer trial whose conditions and title match no area word is OTHER_ONCOLOGY in the
selection (which knows the cohort) but OTHER on chain; (b) up to v2.2 the contract's plain rule looked at only the first
3 posted analyses (2 trials differed); v2.3 reads all of them, as the selection does. The dashboard groups trials by
the facts stored on chain, so the contract's own `tally` gives the same counts.
- endpoint type of the first primary outcome: OS, PFS (incl. time to progression), EFS_DFS, PCR, RESPONSE, FUNCTION
  (ALSFRS-R, vital capacity, strength), SURVIVAL_OTHER, SAFETY, SYMPTOM_SUPPORTIVE, PK, OTHER;
- area from conditions and title: ALS, BREAST, LUNG, COLORECTAL, PROSTATE, HEMATOLOGIC, GI_OTHER, GENITOURINARY,
  GYNECOLOGIC, HEAD_NECK, SKIN, BRAIN, SARCOMA, OTHER_ONCOLOGY;
- modality from intervention names, first match in this order: CELL, GENETIC, ADC, CHECKPOINT, ANTIBODY (-mab),
  KINASE_INHIBITOR (-nib), HORMONAL, CHEMO, VACCINE, OTHER;
- biomarker words in the title or inclusion criteria (HER2, EGFR, ALK, BRAF, KRAS, PD-L1, BRCA, MSI-H, SOD1, C9orf72 ...);
- non-inferiority words (non-inferior, equivalence) in titles, summary or primary outcomes; the registry's own
  hypothesis type of the first primary analysis;
- the plain rule: first PRIMARY outcome in the posted results, its first analysis with a p-value: MET if p < 0.05,
  NOT_MET otherwise, VOID if none ("<0.001" counts below its bound). This is the rule under test, never truth.
These are grouping labels, not clinical judgements.

## 8. Evaluation (the headline science)

The headline is **how often the validators and the plain p < 0.05 rule agree with an independent AI-made reference
on hard cases**, on a held-out set.
- Development set (60): drawn by a fixed rule from the frozen selection that over-samples hard cases
  (non-inferiority/equivalence 10, stopped early 13, co-primary or several primaries 10, primaries that disagree in the
  registry 4, posted results without a p-value 6, paper only 5, ALS 6, controls 6) (`eval/handcheck-draft-v1.csv`,
  `tools/freeze_files.py`). Labelled by two blind AI labelling agents and an AI adjudicator. Rulebook v2 and contract
  v2 to v2.2 were then tuned on it, so it is shown for comparison only.
- Held-out set (60, audit H1): the same strata, a new hash salt, excluding the development set, the live tests and
  the coverage pilot (`tools/heldout.py`); labelled by two blind AI agents and an AI adjudicator (all claude-opus-5-5,
  instructions in `eval/heldout/LABELLER-INSTRUCTIONS.md`), committed and pushed before the final contract read any
  of the 60. No one writing a rule saw a held-out label. Honest limit: all 1,000 trials, these included, had been read by validators
  in the v2.1/v2.2 development runs, and the v2.2 matcher fixes came from counting reason codes over those runs (10 of
  the 60 were in the v2.2 re-run; validators 5/10 on those, 31/45 on the rest).
- Report (`tools/accuracy.py`): the headline is met vs not met end to end (abstaining counts wrong) on the trials whose
  reference label is decided, because the plain rule can only answer met or not met; both error types (reference-MET
  trials called not met or left undecided; reference not-met trials called met); abstention by reference label;
  exact 8-class scores as secondary; run-to-run stability on the development set; validator dissent from the vote
  table (`docs/data/votes.json`).
- Benchmarks: Del Paggio et al. 2021 (298 phase 3 RCTs in breast, colorectal and lung cancer; 58% met, superiority
  trials alone 153 of 272 = 56%; among palliative superiority trials, PFS-primary 84/115 = 73% vs OS-primary 28/66 =
  42%) for rates, against a matched subset (`tools/dashboard.py`); the "no answer" correction is not applied to the
  matched groups (too few undecided trials for it to be valid). CTO labels: not used (no comparison was run). TOP/HINT
  labels are not used (non-commercial licence). FDA approval notices: offline sensitivity check only (they contain positives only).
- Already visible in the frozen selection: the plain rule gives **no answer for 477 of 1,000 trials (48%)**.

## 9. Outputs

- Rates by area, phase, endpoint type, biomarker words, modality and sponsor class, from `tally` counts, with Wilson
  95% intervals and the fixed line "linked to, not caused by; small numbers".
- A sealed forecast board for 15-20 ongoing trials that have finished enrolling, with explicit base rates (met-rates
  only, never BIO transition odds), scored by code later. No skill is claimed and no backtests are run (models know
  famous outcomes).
- Static site (`docs/`), a skill file (`SKILL.md`) and a CLI (`tools/gfm.py`) for apps and agents; the dataset as
  CSV/JSON under CC BY 4.0.

## 10. Limits and risks

- A true quote can still sit beside a wrong verdict; the checks narrow this, the reference sets measure it.
- The reference labels are AI-made (not clinicians), and AI labellers and AI validators may share blind spots.
- Models know famous outcomes and may "agree from memory"; the quote must still be on the fetched page.
- Coverage: registry results often have no analysis and many papers do not carry the NCT id; such trials end UNCLEAR.
  In live batches L1e and L1g (different leader models), the same 3 of 10 academic trials got a verdict (all NOT_MET, all with paper quotes). Europe PMC sometimes answers nothing (L1b, L1f); it gets one retry.
- Registry status lags reality: PHOENIX (Relyvrio's phase 3, NCT05021536) still shows status UNKNOWN and no posted
  results. Since v2.1 a lapsed status is read once the trial's own primary completion month has passed, so PHOENIX is
  read; with no results paper or posted results it cannot get a NOT_MET verdict from the record until evidence appears.
- The record lives on GenLayer Studio, a development network that can be reset; no funded Bradbury testnet key was
  available for this build.
- Europe PMC and ClinicalTrials.gov rate limits; Studio runs one contract's transactions one at a time.
- Neutral wording only ("did not meet its primary endpoint", never "failed drug"); sponsor names stay in the data,
  not in headlines.
