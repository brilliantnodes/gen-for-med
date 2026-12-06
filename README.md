# Gen for Med

**Did this finished drug trial meet its main goal? An open record, checked by several different AIs, with the
sentence that proves each answer.**

Brilliant Nodes, December 2026. A GenLayer builder project. **Research record, not medical advice.** It reports what
trials reported about their own prespecified goal; it does not say whether a treatment helps anyone. No money, no
token, no trading. Code: MIT. Data: CC BY 4.0.

## The problem, in plain words

Thousands of drug trials finish every year. Yet there is no free list, open to checking, of which ones reached their
main goal (their "primary endpoint").
- The well-known success rates (BIO, Informa and QLS, *Clinical Development Success Rates 2011-2020*) come from paid
  databases, and they count whether a drug **moved to the next phase**, not whether a trial met its goal.
- Open machine-learning labels are weak (CTO: automated labels, partly trained to match another label set) or licensed
  for non-commercial use only (TOP).
- Press releases blur the line: spin was found in 47% of press releases about randomized trials (Yavchitz et al., 2012).
- Simple code is not enough either. A rule like "the first primary outcome has p < 0.05" gives **no answer for 477
  of the 1,000 trials** in our frozen sample (no posted results, or no p-value), and it cannot read non-inferiority
  trials, co-primary endpoints, single-arm trials or trials stopped early.

A real example of why "met its goal" matters: the ALS drug Relyvrio (AMX0035) was approved by the US FDA in September
2022 on the strength of a 137-patient phase 2 trial (CENTAUR, NCT03127514). The 664-patient phase 3 trial (PHOENIX,
NCT05021536) did not meet its primary endpoint (no significant difference on ALSFRS-R over 48 weeks, P = 0.667), and
the company withdrew the drug on 4 April 2024 ([NeurologyLive](https://www.neurologylive.com/view/amylyx-pharmaceuticals-discontinues-amx0035-after-failing-primary-end-point-phase-3-phoenix-trial);
[Alzforum](https://alzforum.org/node/3027811)). Today the registry still lists PHOENIX with status "unknown" and no
posted results.

## The solution, in plain words

Anyone sends a list of finished trials by their registry number (NCT...). Several GenLayer validators, each running
a **different AI model**, each fetch the public record themselves: the ClinicalTrials.gov entry and the results paper
from Europe PMC. They must **agree** on one plain verdict per trial:

MET · NOT_MET · MIXED · STOPPED_EFFICACY · STOPPED_FUTILITY · STOPPED_SAFETY · STOPPED_OTHER · UNCLEAR

and on the design (superiority, non-inferiority, single-arm, other). Every verdict carries a **quote**. Plain code
checks that the quote really is on the fetched record, word for word, and that it talks about the primary outcome,
not a secondary one, a subgroup or a "trend". If a check fails, the verdict becomes UNCLEAR and the reason is stored.

Everything that is not a judgement (phase, status, sponsor type, disease area, enrolment, dates, biomarker words, and
the plain p < 0.05 rule) is worked out by code from the registry, never by an AI.

Anyone can re-open a trial with new evidence (a new ruling; the old one is kept), and anyone can use GenLayer's own
appeal to have more validators re-judge a transaction.

## What is new

- A per-trial verdict **with its sentence**, an open method, a public way to challenge, and a published error rate.
- The headline science is **not** "what works". It is how often the plain p < 0.05 rule disagrees with the validators
  on hard cases, measured against a hand-checked set labelled with a written rulebook (`docs/rulebook.md`), with
  the agreement between our own two blind passes reported.
- Success rates by disease, endpoint type, biomarker selection, drug type and sponsor type, with 95% intervals and the
  line "linked to, not caused by; small numbers".
- A sealed forecast board: probabilities stored before results, scored by code later. No skill is claimed.

## Headline result (7 Dec 2026, contract v2.1)

On 60 hard trials (non-inferiority, stopped early, co-primary endpoints, results without p-values, paper-only, ALS),
labelled in two blind passes under a written rulebook (verdict agreement 55/60, kappa 0.90) and frozen before any
comparison, scored against the validators and the plain rule on the same trials (`eval/ACCURACY.md`):

| | validators (several AI models agreeing) | plain rule: first primary p < 0.05 |
|---|---|---|
| right overall (an abstention counts wrong unless the label is UNCLEAR) | **42/60 = 70%** (95% CI 57-80) | **18/60 = 30%** (95% CI 20-42) |
| gives a verdict at all | 34/60 = 57% (44-68) | 25/60 = 42% (30-54) |
| exact verdict when it gives one | 32/34 = 94% (81-98) | 11/25 = 44% (27-63) |
| met vs not met, when it gives one | 34/34 = 100% (90-100) | 18/22 = 82% (62-93) |
| trials that did not meet their goal but were called met | 0 of 24 | 4 of 15 |

The validators abstain often (UNCLEAR), but when they answer they are almost always right on these hard cases; the
plain rule answers less often and is wrong more than half the time when it does. **The labels were made by two
separate AI labelling agents and an AI adjudicator, not by clinicians**; AI labellers and AI validators may share
blind spots. These are hard cases on purpose, not an average trial. Clinicians are invited to challenge any label.

## Status

- **Selection frozen before any AI run:** 1,000 trials = 886 cancer phase 3 + 114 ALS (every eligible ALS trial),
  chosen by a published rule and hash (`data/selection/`). The plan was 850 + 150; only 114 ALS trials exist under
  the rule.
- **Contract v2.1:** `contracts/gen_for_med.py` (prompt and checks follow `docs/rulebook-v2.md`; earlier versions in
  `contracts/archive/`; every ruling stores its version). **268 direct-mode tests**, including the traps "met a key
  secondary endpoint", "positive trend", non-inferiority margins, co-primary MIXED, overall survival never formally
  tested, stopped early for efficacy versus futility, another trial's stop, CI-only results, wrong registry paper
  links, and lying leaders.
- **Live on GenLayer Studio: all 1,000 judged** on contract v2.1 (8 contracts in parallel, 5 trials per transaction;
  every transaction hash in `examples/run-full-v21.json`): MET 244, NOT_MET 207, MIXED 29, stopped early 88, UNCLEAR 410
  (41%), no evidence 22. Data: `docs/data/verdicts.csv` (CC BY 4.0).
- **Relyvrio:** CENTAUR (phase 2) MET, quoting the NEJM result (P = 0.03). PHOENIX (phase 3) is UNCLEAR in the record:
  its miss was announced by the company and reported by the press, but no peer-reviewed paper or posted registry
  result was found, and the registry still says "unknown".

## Why GenLayer

The judgement "did this trial meet all its prespecified primary endpoints" already decides real things. Prediction
markets on trials resolve on exactly that rule, applied by one commercial firm. Gen for Med makes the same kind of
judgement neutral and public: no single operator decides; several different models must agree; each verdict carries
its sentence; anyone can add a trial or challenge one without asking us; and the record cannot be quietly relabelled
between dataset versions. The resolution rule (code and prompt) is fixed before results are scored.

The honest limit: a single off-chain script calling several AIs could produce similar labels. What it cannot give is
permissionless re-runs, public challenges and a record that no operator controls. The accuracy study itself is
off-chain science, published with the data.

## How it works (short)

1. `submit("NCT...,NCT...")`, 1 to 10 trials per transaction.
2. Each node: 1 registry request for the batch, at most 2 Europe PMC requests; code cuts the record into short
   numbered segments; one model call per group of trials; code checks every answer.
3. Validators require identical registry facts, re-check the leader's quotes with no model, then read with their own
   model and require the same verdict and design (a leader's UNCLEAR is accepted by anyone).
4. Views give each trial with its full history, and integer counts per group for the rates.

Details: `DESIGN.md`. Rules for labels and verdicts: `docs/rulebook.md`.

## Use it

- Website (static, `docs/`): search by NCT, verdict cards with quotes and sources, rates dashboard, method page.
- `SKILL.md`: how an agent looks up or submits trials.
- `tools/gfm.py`: a small command line tool (`lookup`, `submit`, `tally`, `export`).
- Data: `data/selection/` now; verdicts are exported to `docs/data/` as CSV and JSON (CC BY 4.0).

Run the tests:

```
python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest tests/direct -q
```

## Prior art, with credit

| project | what it does | difference |
|---|---|---|
| metaremover/clinical-trial-endpoint-audit-escrow (GenLayer) | adjudicates "primary endpoint met" (p < 0.05, no safety hold) to release escrow | same per-trial question, with money and a p-value rule; we measure that rule's errors and keep money out |
| bars26/genlayer-trialpledge (GenLayer) | bonds that results are posted on time and the registered outcome is reported | transparency of one sponsor; we reuse its proven fetch pattern (ClinicalTrials.gov v2 + Europe PMC from GenVM) |
| registry-outcome-trace, trialign, trialtrace, trial-lens, trialproof (GenLayer) | whether reported outcomes match registered ones | reporting consistency, not whether the trial met its goal |
| Readout Ledger (kristjanreba) | forecasts for ~1,000 phase 3 trials, resolved by the first-primary p < 0.05 rule | its rule is the one we test |
| CT Open (UCSD/Elsevier, COLM 2026) | automatic outcome labels from one fixed GPT-5.4 pipeline; one physician checked 100 questions | no multi-model agreement, no per-label evidence trail, no challenge route |
| CTO (Gao et al.) | weak automated labels, MIT licence | used for comparison only, never as truth |
| Del Paggio et al., JAMA Oncol 2021 | 298 oncology phase 3 trials hand-read: 58% met; PFS 73% vs OS 42% | our benchmark for rates; its trial list is not open |
| Kalshi / AppliedXL | trial markets resolved on "all prespecified primary endpoints were met" | closed and commercial; we are open, neutral and money-free |

Settlement Calendar (Brilliant Nodes) supplied the repository layout, test harness and Studio tools.

## Limits

- We are not clinicians. Labels follow a written rulebook, and every number comes with its error rate.
- Coverage is limited by what is public: many registry results have no statistical test, and many papers do not
  carry the registry number. Those trials end UNCLEAR rather than guessed.
- A true quote can sit beside a wrong verdict; the code checks narrow this and the hand-check set measures it.
- AI models remember famous trials; the quote must still be on the fetched page. Forecasts are never backtested.
- Rates come from a sample of trials that told the registry something; that bias is reported.

Neutral wording throughout: "did not meet its primary endpoint", never "failed drug".
