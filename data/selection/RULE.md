# Gen for Med: the frozen selection rule (v1)

Written and frozen on 6 Dec 2026 at 20:40 Dubai time (16:40 UTC), **before any validator run**. The list, the query,
the registry timestamp and the hashes are in `FREEZE.json`. The script that made the list is `tools/freeze_selection.js`
(run it in a browser console on clinicaltrials.gov to repeat it); `tools/freeze_files.py` writes the CSV, the manifest
and the draft development (reference) list from its output. No model was used anywhere in the selection or the features.

## The rule in plain words

**Cancer (oncology) cohort.** From ClinicalTrials.gov, every study that:
1. matches the condition search "neoplasms" (the registry expands it to its cancer terms);
2. is interventional, randomized, phase 3, with "treatment" as its primary purpose;
3. is marked completed or terminated;
4. reached its primary completion date between 1 Jan 2010 and 31 Dec 2023;
5. tests at least one drug, biologic, genetic product or combination product (not surgery or radiation alone);
6. has something to read: results posted on the registry, or at least one registry link to a results paper (PubMed id).

That gave **1,492** eligible trials (from 2,648 that match steps 1-4).

**ALS cohort.** Every study that matches "amyotrophic lateral sclerosis", is interventional, randomized, phase 2 or 3
(phase 1/2 and 2/3 count), completed or terminated, with primary completion on or before 31 Dec 2023, and tests a drug,
biologic, genetic product, combination product or dietary supplement. That gave **114** trials.

**Sampling.** Each eligible trial gets the number sha256("gen-for-med|v1|" + NCT id). Trials are sorted by that number.
The ALS cohort takes up to 150 trials in that order; the cancer cohort fills the rest of the 1,000.

## What changed from the plan, and why (said openly)

- The plan agreed with the project owner was about 850 cancer + 150 ALS. **Only 114 ALS trials exist under any rule close to
  this one** (121 match the search; 114 test a drug or supplement). Only 66 of them have posted results or a linked
  results paper. So the ALS cohort keeps **all 114**, with no evidence filter, and the cancer cohort fills the
  remainder: **886 cancer + 114 ALS = 1,000**. ALS trials with nothing to read will be recorded by code as
  NO_EVIDENCE; how many there are is itself a finding (finished ALS trials that never told anyone their result).
- Phase 2 was not needed for cancer: 1,492 eligible phase 3 trials are more than enough.
- The plan mentioned "randomized phase 2 if needed" for cancer; it was not needed.

## What the selection does not claim

- It is a random sample (by a published hash) of trials that **told the registry something**. Trials that never posted
  results and never linked a paper are under-counted in the cancer cohort. That bias is reported with every rate.
- Area, endpoint type, modality, biomarker and non-inferiority columns are **keyword rules over registry text**
  (listed in `DESIGN.md` section 7). They are labels for grouping, not clinical judgements, and they make mistakes.
- The `naive` column is the plain rule under test (first primary outcome, first p-value, p < 0.05). It is not truth.
- **Added 9 Dec 2026, after the freeze (audit 3):** not every trial in the cancer cohort is a cancer trial. The
  registry's "neoplasms" search (step 1) reaches beyond cancer, so the frozen list also holds 86 trials of other
  conditions (psoriasis, myasthenia gravis, Crohn's disease, uterine fibroids, polycystic ovary syndrome and others; 53
  not tumour conditions at all, 33 benign or pre-cancerous growths). A fixed word rule labels them, without changing
  the list: no cancer word in the registry conditions or title (`tools/noncancer.py`; each trial and the reason in
  `non-cancer-v1.csv`). Every rate is published with and without them.

## Selection numbers (v1)

| | cancer | ALS | total |
|---|---|---|---|
| selected | 886 | 114 | 1,000 |
| completed / terminated | 726 / 160 | 101 / 13 | 827 / 173 |
| results posted | 817 | 58 | 875 |
| plain rule: MET / NOT_MET / no answer (VOID) | 275 / 223 / 388 | 5 / 20 / 89 | 280 / 243 / 477 |

The plain p < 0.05 rule gives **no answer for 477 of 1,000 trials (48%)**: no posted results, or no p-value on the
first primary outcome. That is before asking whether its answers are right.
