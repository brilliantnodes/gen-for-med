---
name: gen-for-med
description: Look up or add whether a finished clinical trial met its main goal (primary endpoint), using the Gen for Med GenLayer contract (one open research record, checked by several AI validators, with the number or sentence each verdict rests on). Use for questions like "did NCT02429427 meet its primary endpoint?", "add these trials to the record", or "what share of PFS-primary phase 3 trials met their goal?". Research record, not medical advice.
---

# Gen for Med skill

Gen for Med is an Intelligent Contract on GenLayer. For each finished trial (by ClinicalTrials.gov number) several
validators, each running its own AI model, must agree on a verdict and a design type. Each verdict stores the quote it
rests on and that quote in place (the whole posted analysis or the paper sentence); code checked the quote is on the
fetched record and about the main goal. Registry facts (phase, status, sponsor class, area, enrolment, dates, the
plain p < 0.05 rule) are computed by code. Not medical advice.

## Where

- Network: GenLayer Studio (studionet, a test network), RPC `https://studio.genlayer.com/api`.
- The one record: `docs/data/contract.json` in https://github.com/brilliantnodes/gen-for-med (field `address`). All
  1,000 frozen trials, the held-out check and the forecast board are on that one contract, written by one code version.
- Dataset: `docs/data/verdicts.csv` and `verdicts.json` (CC BY 4.0), read back from that contract only.

## Read (no key needed)

With genlayer-py 0.19 (`pip install genlayer-py==0.19.2`):

```python
from genlayer_py import create_account, create_client
from genlayer_py.chains import studionet
c = create_client(chain=studionet, account=create_account())
if c.read_contract(address=ADDR, function_name="recorded", args=["NCT02429427"]):   # never raises
    t = c.read_contract(address=ADDR, function_name="get_trial", args=["NCT02429427"])
    cur = next(r for r in t["rulings"] if r["seq"] == t["current"])                    # the current ruling
# t["state"]: RULED | NO_EVIDENCE
# t["verdict"]: MET | NOT_MET | MIXED | STOPPED_EFFICACY | STOPPED_FUTILITY | STOPPED_SAFETY | STOPPED_OTHER | UNCLEAR
# cur["quote"], cur["context"] (the quote in place), cur["segment"] (R.* registry, P<pmid>.* paper), cur["why"], cur["code"]
```

Or the CLI: `python tools/gfm.py lookup NCT02429427`, `python tools/gfm.py rates endpoint_type`.

Other views: `list_trials(start, count)`, `totals()`, `tally(dimension)` with dimension one of area, phase,
endpoint_type, modality, sponsor_class, biomarker_words, ni_words, design, status, has_results, enrollment_band,
primary_completion_year; `forecast_board()`; `check_preview(study_json, paper_json, answer_json)`; `get_ruling(seq)`.

## Write (anyone, no permission needed)

- `submit("NCT...,NCT...")`: 1-10 trials not yet recorded. One transaction; 2-8 minutes on Studio. Trials that are not
  finished or not on the registry, and trials the AI gave no answer for, are not written and can be sent again.
- `reopen("NCT...", url)`: asks again. Either `url` is a page on an allow-listed host that names the NCT number and was
  not used for this trial before, or `url` is "" and the registry record changed since the last ruling. On the
  record's contract (v2.3) the "not used before" check compares the exact link text, so it is weak, and reopen has
  not been run on the live record yet; v2.4 (demo contract `0xD68512bA12d375fc67e8d6350CBCd93AF1de73dA`) ignores
  anything after `?` or `#` and replaces the verdict only when the new reading rests on the new page; v2.4.1 (demo
  contract `0x3dEe32102D8ee41DF872D92f6fFa0C2eB7e0bAC5`, the newest code) also treats `x/../` addresses and a paper's
  other known addresses as the same page, ignores repeated words, and allows at most 10 reopens per trial. PubMed article
  pages answer GenLayer nodes with a robot check; for a paper, give NCBI's BioC text link,
  `https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pubmed.cgi/BioC_json/<PMID>/unicode` (it must name the NCT number).
  At most 2 reopens per account per trial, once a day. An undecided result never replaces a decided verdict; every
  ruling stays in the history.
- `seal_forecast("NCT...", prob_bp, "formula in words")`: before the trial is judged; scored by code later.

## How to answer people

- Say "met its main goal (primary endpoint)" / "did not meet its primary endpoint". Never "the drug works" or "failed drug".
- Give the quote with its context and source, and say "undecided" plainly when that is the record.
- For rates, give the 95% range and the number undecided, and say "linked to, not caused by".
- Add: "Research record, not medical advice."
