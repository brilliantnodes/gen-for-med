# Development set: agreement and adjudication (60 trials, AI labellers)

Two blind passes by two separate AI labelling agents under rulebook v1 (pass 1: `eval/blind-pass1.csv`; pass 2:
`eval/blind-pass2.csv`). Adjudicated by an AI adjudicator under rulebook v2 (`docs/rulebook-v2.md`; v1 unchanged).
Final set: `eval/handcheck-final-v1.csv`. The labellers and the adjudicator were AI agents, not clinicians; their
model names were not recorded at the time (the held-out set records them). This set was later used to tune the
rulebook and the contract checks, so it is the **development** set; the headline uses the held-out set
(`eval/heldout/`).
The AI adjudicator stayed blind to validator outputs. Sources were re-read from the ClinicalTrials.gov API v2 and Europe PMC on
6 Dec 2026. We are not clinicians. In the binary kappa, UNCLEAR counts as not-MET.

## Agreement before adjudication (recomputed from the two files)

| measure | agree | % | Cohen's kappa |
|---|---|---|---|
| verdict (8 classes) | 55/60 | 91.7 | 0.90 |
| design (4 classes) | 56/60 | 93.3 | 0.86 |
| MET (MET or STOPPED_EFFICACY) vs not-MET | 59/60 | 98.3 | 0.96 |

## Verdict disagreements (5)

| nct | pass 1 | pass 2 | final | v2 rule | reason |
|---|---|---|---|---|---|
| NCT00689936 | MIXED | MET | MET | (e) | RESULT paper: primary comparison was Rd continuous vs MPT; study not powered for Rd18 comparisons. Both registered PFS primaries significant for Rd vs MPT. |
| NCT02119663 | STOPPED_FUTILITY | STOPPED_OTHER | STOPPED_OTHER | (a), (k) | Stopped on the sister trial JANUS 1's interim, not its own. Posted OS HR 1.584 (0.886-2.830) is typed "Other", no test, at truncation (n=86). |
| NCT02752035 | STOPPED_FUTILITY | NOT_MET | STOPPED_FUTILITY | (b) | Registry says COMPLETED, but the paper says the study was closed at the protocol-specified futility boundary at the interim. |
| NCT04055623 | UNCLEAR | NOT_MET | NOT_MET | (l), (k) | RESULT link is the earlier phase 1 study. The DERIVED main paper reports the prespecified primary test: p=0.16 vs 2-tailed 0.05. A small sample does not change the verdict. |
| NCT04428333 | UNCLEAR | STOPPED_OTHER | UNCLEAR | (d), (k) | Stop reason ("assessment of the clinical data") cites the trial's own data without the finding. All primary analyses are labelled nominal. |

Pass 1 matched the final verdict in 2/5 disagreements, pass 2 in 3/5. All 5 are not-MET in both passes except
NCT00689936. That case is the only MET-vs-not-MET disagreement and was resolved as MET.

## Design disagreements (4)

| nct | pass 1 | pass 2 | final | v2 rule | reason |
|---|---|---|---|---|---|
| NCT02494583 | non-inferiority | other | non-inferiority | (j) | One of 5 primaries is a prespecified NI hypothesis (margin HR 1.2). |
| NCT04251533 | other | superiority | superiority | (j) | Randomised Part A PFS comparison; single-arm Part B1 noted. |
| NCT04124965 | single-arm | other | other | (n), (j) | Safety-only descriptive primaries in an extension study. |
| NCT02085408 | superiority | non-inferiority | non-inferiority | (j) | Paper methods: protocol NI design (null HR >= 1.12). The registry analysis-type field is overruled. |

## v2 changes to the 55 agreed verdicts

Two agreed labels changed, both MET to STOPPED_EFFICACY under v2 (c). Both still count as met, so no MET-vs-not-MET
count changes:
- **NCT01419197**: DERIVED paper (PMID 28526538) says OS crossed the stopping boundary at the 2nd interim and "the study
  was terminated according to the protocol". The co-primary PFS was already met.
- **NCT01103323**: registry limitations field says the O'Brien-Fleming efficacy boundary was crossed at the 2nd interim
  and the DMC recommended unblinding. Placebo patients then switched.

Agreed labels checked against v2 and kept, with the rule noted in each row: NCT02641639, NCT00500240,
NCT03151408 (d); NCT01402908 (d, UNCLEAR); NCT03829332, NCT01482962 (b, STOPPED_FUTILITY although COMPLETED);
NCT01117051 (k); NCT01732913, NCT03361865, NCT04969861 (a); NCT02383966 (g); NCT03102606 (h, borderline); NCT00976456
(m); NCT00064116, NCT01610284 (f); NCT01241591 (e/j); NCT02105636 (c: the boundary was crossed but no source we read
says the trial stopped, so MET kept); NCT02469896, NCT00983983, NCT03357952, NCT00647296 (n).
No agreed design label changed.

## Final distribution

Verdicts: MET 15, NOT_MET 12, UNCLEAR 10, STOPPED_FUTILITY 8, STOPPED_OTHER 8, MIXED 3, STOPPED_SAFETY 2,
STOPPED_EFFICACY 2. Designs: superiority 41, non-inferiority 12, other 7.
