---
name: gen-for-med
description: Look up or submit whether a finished clinical trial met its primary endpoint, using the Gen for Med GenLayer contract (a consensus-checked research record with a quote per verdict). Use for questions like "did NCT02429427 meet its primary endpoint?", "add these trials to the record", or "what share of PFS-primary phase 3 trials met their goal?". Research record, not medical advice.
---

# Gen for Med skill

Gen for Med is an Intelligent Contract on GenLayer. For each finished trial (by ClinicalTrials.gov number) several
validators running different AI models agree on a verdict and a design type, each with a quote that code checked is
on the fetched record and about the primary outcome. Registry facts (phase, status, sponsor class, area, enrolment,
dates, the plain p < 0.05 rule) are computed by code.

## Where

- Network: GenLayer Studio (studionet), RPC `https://studio.genlayer.com/api`.
- Contract address: `docs/data/contract.json` in https://github.com/brilliantnodes/gen-for-med (field `address`).
- Dataset: `docs/data/verdicts.csv` and `verdicts.json` (CC BY 4.0); the frozen selection in `data/selection/`.

## Read (no key needed)

With genlayer-py 0.19 (`pip install genlayer-py==0.19.2`):

```python
from genlayer_py import create_account, create_client
from genlayer_py.chains import studionet
c = create_client(chain=studionet, account=create_account())
t = c.read_contract(address=ADDR, function_name="get_trial", args=["NCT02429427"])
# t["state"]: RULED | NO_EVIDENCE | NOT_ELIGIBLE | NOT_FOUND
# t["verdict"]: MET | NOT_MET | MIXED | STOPPED_EFFICACY | STOPPED_FUTILITY | STOPPED_SAFETY | STOPPED_OTHER | UNCLEAR
# t["rulings"][-1]["quote"], ["segment"] (R.* = registry, P<pmid>.* = paper), ["why"], ["code"] (why code made it UNCLEAR)
```

Or the CLI: `python tools/gfm.py lookup NCT02429427`, `python tools/gfm.py rates endpoint_type`.

Other views: `list_trials(start, count)`, `totals()`, `tally(dimension)` with dimension one of area, phase,
endpoint_type, modality, sponsor_class, biomarker_words, ni_words, design, status, has_results, enrollment_band,
primary_completion_year; `forecast_board()`; `check_preview(study_json, paper_json, answer_json)`.

## Write

- `submit("NCT...,NCT...")`: 1-10 finished trials not yet recorded. One transaction; takes 1-6 minutes on Studio.
- `reopen("NCT...", "https://pubmed.ncbi.nlm.nih.gov/...")`: new evidence for a recorded trial (once a day, at most 5
  times; allow-listed hosts only; the page must name the NCT id). The old ruling is kept.
- `seal_forecast("NCT...", prob_bp, "formula in words")`: before the trial is ruled; scored by code later.

## How to answer people

- Say "met its primary endpoint" / "did not meet its primary endpoint". Never "the drug works" or "failed drug".
- Always give the quote and its source, and say UNCLEAR plainly when that is the record.
- For rates, give the interval and say "linked to, not caused by; small numbers".
- Add: "Research record, not medical advice."
