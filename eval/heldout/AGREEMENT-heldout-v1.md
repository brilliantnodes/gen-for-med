# Agreement between the two blind passes, held-out set v1 (60 trials)

Adjudicated 2026-12-07 10:27 Dubai time (UTC+4) by claude-opus-5-5 (agent adjudicator), under `docs/rulebook.md`
(v1) and `docs/rulebook-v2.md` (v2 wins). Inputs: `pass1.csv` and `pass2.csv` (pass 2 was labelled in reverse list
order; rows matched by NCT number). Output: `handcheck-heldout-v1.csv`.

The labellers and the adjudicator are AI agents (Claude models run separately), not clinicians. Both passes used
the same underlying model, so their agreement may be higher than two independent human labellers would reach.

## Agreement before adjudication

Cohen's kappa computed in Python (observed agreement po, chance agreement pe from each pass's own marginals,
kappa = (po - pe) / (1 - pe)).

| measure | agree | po | pe | Cohen's kappa |
|---|---|---|---|---|
| Verdict (8 categories) | 58 / 60 | 0.9667 | 0.2261 | 0.957 |
| Design (4 categories) | 60 / 60 | 1.0000 | 0.6689 | 1.000 |
| MET vs not-MET (STOPPED_EFFICACY counts as MET) | 59 / 60 | 0.9833 | 0.6011 | 0.958 |

Verdict counts before adjudication:

| verdict | pass 1 | pass 2 | adjudicated |
|---|---|---|---|
| MET | 16 | 15 | 15 |
| NOT_MET | 22 | 21 | 22 |
| MIXED | 6 | 6 | 6 |
| STOPPED_EFFICACY | 1 | 1 | 1 |
| STOPPED_FUTILITY | 5 | 5 | 5 |
| STOPPED_SAFETY | 1 | 1 | 1 |
| STOPPED_OTHER | 5 | 5 | 5 |
| UNCLEAR | 4 | 6 | 5 |

MET vs not-MET: pass 1 17 / 43, pass 2 16 / 44, adjudicated 16 / 44.
Designs (both passes and adjudicated): SUPERIORITY 48, NON_INFERIORITY 10, OTHER 2.

## Disagreements and how each was resolved

Both disagreements are about verdict only (designs agree), and both are Merck China extension studies whose
posted primary analyses are typed "Other" with a hazard ratio and 95% CI but no p-value.

### NCT03875092 (KEYNOTE-407 China extension), pass 1 MET, pass 2 UNCLEAR -> **UNCLEAR**

- Sources re-read: ClinicalTrials.gov record and posted results; PMID 34661177 (RESULT) abstract and the Europe PMC
  full text PMC8503629.
- The registry states superiority hypotheses for PFS and OS. Both posted analyses are typed "Other", with no p-value
  ("due to small sample size"). OS HR 0.44 (95% CI 0.28-0.70); PFS HR 0.35 (95% CI 0.24-0.52).
- The RESULT paper's Statistical Analysis section says: "No alpha was allocated to the China analysis."
- Rule: v2 (g) treats a 95% CI that excludes the null as significant only if no source states a different alpha for
  that analysis. Here a source says no alpha was set at all, so the CI has no level to be matched to, and (g) says
  UNCLEAR. The trial was completed, so (k) does not apply directly, but this result matches its rule that
  descriptive estimates do not count. The effect clearly favours pembrolizumab, but no formal success criterion was
  tested.

### NCT04924062 (KEYNOTE-966 China extension), pass 1 NOT_MET, pass 2 UNCLEAR -> **NOT_MET**

- Sources re-read: ClinicalTrials.gov record and posted results; PMID 42176183 (DERIVED, Adv Ther 2026) abstract. The
  full text is paywalled and was not read.
- The registry states the primary hypothesis: pembrolizumab plus chemotherapy is superior for OS. The posted primary
  analysis (type "Other") gives HR 0.74, two-sided 95% CI 0.51-1.08. The paper calls this only "a numeric
  improvement in OS".
- Rule: the trial was completed, so the (k) exclusion of estimates typed "Other" (which is for stopped trials,
  "label by the stop reason") does not apply. Under v2 (g) a 95% CI that includes 1 is not significant. No readable
  source states a smaller alpha, and a smaller alpha could not turn a 95% CI that includes 1 into a significant
  result. So the superiority primary was not met under any reading: NOT_MET.
- Why this differs from NCT03875092: a CI that includes the null fails at every alpha up to 0.05, so the verdict does
  not depend on the missing alpha. A CI that excludes the null passes only if the analysis had an alpha of at least
  0.05, and that is exactly what the KEYNOTE-407 China paper says it did not have.

## Quotes

For rows where the passes agree, the adjudicated row keeps the agreed verdict and design. The quote comes from
pass 1 unless a better word-for-word quote was available. Every quote kept was checked by script against the
registry record and the linked abstracts, and NCT00151242 and NCT03875092 against their Europe PMC full texts.
Changes:
- Pass 2 quotes kept, all checked word for word: NCT01023308 (pass 1 had cut off "; p<0·0001)"), NCT01339910,
  NCT01165281, NCT03285490 (registry values "<0.0001" and the 0.5% threshold), NCT00035815, NCT00796445,
  NCT01905657, NCT03635983, NCT00718549. Pass 2 noted that some of its early quotes lost text after a "<" sign. Each
  pass 2 quote kept here that contains "<" was checked against the source and is complete.
- NCT03039673: re-copied from the abstract ("IL-2LD", not "IL-2 LD" as in pass 1).
- Some quotes are registry result fields joined together (for example, comparison, p-value and method). This is
  allowed as a "registry value" under the instructions.

## Agreed rows the labellers flagged as arguable (not re-adjudicated: both passes agree)

- NCT04931862: STOPPED_FUTILITY under v2 (d), because the stop reason cites no clinical benefit in this trial. Both
  passes note that UNCLEAR is possible under (n), since the only primary is descriptive safety.
- NCT01339910: STOPPED_SAFETY, because the DSMB stopped accrual for excess relapse with the experimental regimen.
  The primary OS test at closure was not significant (p=0.07), so it would be NOT_MET if judged on that analysis.
  Not MET either way.
- NCT03039673: NOT_MET, based on the powered, unadjusted primary log-rank test. The covariate-adjusted analysis was
  significant.
- NCT00718549: MET under v2 (k). Accrual stopped early for low enrolment, but a formal primary log-rank test was
  posted (p=0.028).

## Final adjudicated verdicts (60)

MET 15, NOT_MET 22, MIXED 6, STOPPED_EFFICACY 1, STOPPED_FUTILITY 5, STOPPED_SAFETY 1, STOPPED_OTHER 5, UNCLEAR 5.
