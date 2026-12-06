# Gen for Med: design

Brilliant Nodes, December 2026. A GenLayer Intelligent Contract and an open dataset. Research record, not medical
advice. Test GEN only; no money, no token, no trading.

## 1. In one screen

```
submit("NCT02429427,NCT01806259,...")      ->  per trial: state, verdict, design, quote, segment, ruling number
get_trial("NCT02429427")                   ->  registry facts (code) + every ruling with its quote and evidence hash
tally("endpoint_type")                     ->  {"PFS": {"MET": 61, "NOT_MET": 40, ...}, "OS": {...}}
reopen("NCT01404260", "https://pubmed.ncbi.nlm.nih.gov/.../")   ->  a new ruling; the old one stays in history
seal_forecast("NCT0XXXXXXX", 5800, "Del Paggio PFS base rate ...")   ->  sealed now, scored by code later
```

**Problem.** No open, checkable record says which finished drug trials met their main goal. The standard success
rates (BIO/Informa/QLS) come from paid databases and count whether a drug moved to the next phase, not whether a trial
met its endpoint. Open machine-learning labels are weak (CTO: automated, partly trained to match TOP) or licensed for
non-commercial use only (TOP). Press releases blur misses into wins (spin in 47% of press releases, Yavchitz 2012).

**Solution.** Anyone submits finished trials by registry number. Each GenLayer validator, running its own model,
fetches the record itself (ClinicalTrials.gov API v2; the results paper from Europe PMC) and must agree a verdict and
a design type per trial. Each verdict carries a quote that code verifies is inside one evidence segment AND is about
the primary outcome. Everything that is not judgement (phase, status, sponsor class, area, enrolment, dates,
biomarker words, the plain p < 0.05 rule) is computed by code from the registry record.

## 2. Verdicts, designs and states

| verdicts (validators) | designs (validators) | states (code, no model) |
|---|---|---|
| MET, NOT_MET, MIXED, STOPPED_EFFICACY, STOPPED_FUTILITY, STOPPED_SAFETY, STOPPED_OTHER, UNCLEAR | SUPERIORITY, NON_INFERIORITY (equivalence too), SINGLE_ARM, OTHER | RULED (read by validators), NO_EVIDENCE (no posted results, no paper, no stop reason), NOT_ELIGIBLE (not interventional; or not completed/terminated, except a registry status that lapsed to "unknown" or "active, not recruiting" after the trial's own primary completion month), NOT_FOUND |

Definitions are in `docs/rulebook.md` (v1) and `docs/rulebook-v2.md` (v2 adds 14 rules written after the two blind
labelling passes); the prompt of contract v2 and later carries a short form of v2. Every ruling stores the contract
version (`version` view). Earlier versions are in `contracts/archive/`.

## 3. Interface

Writes:
- `submit(ncts)`: a comma list of 1-10 registry numbers (NCT + 8 digits, distinct, not yet recorded). One
  `gl.vm.run_nondet_unsafe` per transaction. A registry failure writes nothing (`FETCH_FAILED`), so the trials stay open.
- `reopen(nct, extra_url)`: a recorded trial, at most 5 times, at most once a day. Optional `extra_url` on an
  allow-list (clinicaltrials.gov, www.ebi.ac.uk, europepmc.org, pubmed / pmc / www.ncbi.nlm.nih.gov, www.fda.gov,
  www.ema.europa.eu); its text is used only if it names the trial's NCT id. The new ruling becomes current; the old
  ruling stays in the history.
- `seal_forecast(nct, prob_bp, formula)`: deterministic. A probability (basis points) that the trial will be MET, with
  the formula in words, only before the trial is ruled; one per account per trial.

Views: `get_trial`, `get_ruling`, `list_trials(start, count)`, `totals`, `tally(dimension)` (integer counts per
group: area, phase, endpoint_type, modality, sponsor_class, biomarker_words, ni_words, design, status, has_results,
enrollment_band, primary_completion_year), `forecast_board` (Brier score in units of 1e-8 once ruled; MET and
STOPPED_EFFICACY score 1; NOT_MET, MIXED, STOPPED_FUTILITY, STOPPED_SAFETY score 0; STOPPED_OTHER and UNCLEAR stay
unscored), `check_preview(study_json, paper_json, answer_json)` (the code checks with no model or fetch).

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
   - `S_SCHEMA` / `S_MISSING`: not a valid verdict and design, or no answer for the trial;
   - `Q_SHORT`: the quote is under 12 or over 320 characters;
   - `Q_NOT_ON_PAGE`: the quote's words are not, in order, inside one segment (the segment id is a hint: if the words
     are inside another segment, that segment is used);
   - `Q_NOT_PRIMARY`: the quote is not about a primary outcome (it must come from a primary-outcome segment, say
     "primary endpoint/outcome", use the name of a primary endpoint type such as "progression-free", or share a
     distinctive word with a registered primary outcome);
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
   - `C_REGISTRY_CONFLICT`: MET with design SUPERIORITY while every posted primary p-value is 0.05 or higher.
   The model's own verdict is kept as `model_verdict`, so every downgrade is visible.

## 5. Consensus

`gl.vm.run_nondet_unsafe(leader_fn, validator_fn)`. The validator:
1. checks the leader's result shape (`well_formed`: known states, verdicts, designs and codes; bounded strings; no
   extra keys; the trial list exactly the submitted list in order);
2. accepts a leader `FETCH_FAILED` (nothing is written);
3. fetches the batch itself; its registry **facts and state** for each trial must equal the leader's exactly;
4. checks each leader quote on its own copy of the evidence, with no model: the code must give the leader's verdict,
   design and segment (a leader cannot store a quote that is not on the page or not about the primary outcome);
5. reads with its own model, applies the same checks, and requires, for every trial the leader did not mark UNCLEAR,
   the **same verdict and the same design**. A leader's UNCLEAR is accepted by anyone: abstaining only costs coverage
   and the trial can be reopened.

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

The plan was 850 + 150; only 114 ALS trials exist under the rule, so the gap went to cancer (said openly in RULE.md).

## 7. Registry-derived features (code)

`facts_of` (contract) and `tools/freeze_selection.js` (selection) apply the same keyword rules:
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

The headline is **how often the plain p < 0.05 rule disagrees with the validators on hard cases**, measured against a
hand-checked set, not "what works".
- Hand-check set: 60 trials drawn by a fixed rule from the frozen selection that over-samples hard cases
  (non-inferiority/equivalence 10, stopped early 13, co-primary or several primaries 10, primaries that disagree in the
  registry 4, posted results without a p-value 6, paper only 5, ALS 6, controls 6), skipping any trial a validator has
  already read (`eval/handcheck-draft-v1.csv`, `tools/freeze_files.py`). Labelled later with the rulebook, two blind
  passes, agreement (kappa) reported before adjudication.
- Report: coverage and accuracy of the plain rule and of the validators; confusion matrix; MET sensitivity and
  specificity separately; validator disagreement from transaction votes.
- Benchmarks: Del Paggio et al. 2021 (298 phase 3 RCTs in breast, colorectal and lung cancer; 58% met; PFS-primary
  73% vs OS-primary 42%) for rates; CTO labels (MIT licence) for agreement only, never as truth. TOP/HINT labels are not
  used (non-commercial licence). FDA approval notices: offline sensitivity check only (they contain positives only).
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

- A true quote can still sit beside a wrong verdict; the checks narrow this, the hand-check set measures it.
- Models know famous outcomes and may "agree from memory"; the quote must still be on the fetched page.
- Coverage: registry results often have no analysis and many papers do not carry the NCT id; such trials end UNCLEAR.
  In live batches L1e and L1g (different leader models), the same 3 of 10 academic trials got a verdict (all NOT_MET, all with paper quotes). Europe PMC sometimes answers nothing (L1b, L1f); it gets one retry.
- Registry status lags reality: PHOENIX (Relyvrio's phase 3, NCT05021536) still shows status UNKNOWN and no posted
  results, so the code records it NOT_ELIGIBLE until the registry changes or a reopen brings the paper.
- Europe PMC and ClinicalTrials.gov rate limits; Studio runs one contract's transactions one at a time.
- Neutral wording only ("did not meet its primary endpoint", never "failed drug"); sponsor names stay in the data,
  not in headlines.
