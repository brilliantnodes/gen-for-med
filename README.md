# Gen for Med

**Did this finished drug trial meet its main goal? An open record, checked by several different AIs, with the
sentence that proves each answer.**

Brilliant Nodes, December 2026. A GenLayer builder project. **Research record, not medical advice.** It reports what
trials reported about their own prespecified goal; it does not say whether a treatment helps anyone. No money, no
token, no trading. Code: MIT. Data: CC BY 4.0.

**Built by Brilliant Nodes on GenLayer.**

## The problem, in plain words

There is no free, checkable list of which finished drug trials met their main goal (their primary endpoint). The
well-known success rates are paid and count drugs that moved to the next phase, not trials that worked. Press
releases blur misses into wins. A simple rule ("the first main result has p < 0.05") gives no answer for almost half
of finished trials and cannot read non-inferiority trials, several main goals or trials stopped early.

## The solution, in plain words

Anyone sends finished trials by registry number. GenLayer validators, each running a different AI model, fetch the
public record themselves (ClinicalTrials.gov and the results paper) and must agree on one verdict per trial: MET,
NOT_MET, MIXED, STOPPED early (for efficacy, futility, safety or another reason) or UNCLEAR. Every verdict carries a
quote that code checks is word for word on the record and about the main goal. When the record does not decide it,
the answer is UNCLEAR: it refuses rather than guesses. Facts like phase, sponsor and disease come from the registry in
code, never from an AI.

## How often is it right? (60 hard, hand-checked trials, final contract v2.2)

| | Gen for Med validators | simple rule: first main result p < 0.05 |
|---|---|---|
| right overall (a refusal counts wrong unless the label is UNCLEAR) | **40/60 = 67%** (95% CI 54-77) | **18/60 = 30%** (20-42) |
| gives a verdict | 33/60 = 55% (42-67) | 25/60 = 42% (30-54) |
| exact verdict when it gives one | 30/33 = 91% (76-97) | 11/25 = 44% (27-63) |
| met vs not met when it gives one | 31/33 = 94% (80-98) | 18/22 = 82% (62-93) |
| trials that missed their goal but were called met | **0 of 24** | 4 of 15 |

The 60 trials over-sample hard cases (non-inferiority, stopped early, several main goals, results without p-values,
paper only, ALS). Labels: two blind AI labelling agents (verdict agreement 55/60, kappa 0.90) and an AI adjudicator
under a written rulebook (`docs/rulebook-v2.md`), frozen before any comparison. **Not clinicians**; AI labellers and AI
validators may share blind spots. Every trial: `eval/ACCURACY.md` (the earlier v2.1 table, 42/60, is in
`eval/ACCURACY-v2.1.md`).

## What works (all 1,000 trials; `docs/rates.html`)

- 287 of 622 decided trials met their main goal (46%, 95% CI 42-50); 335 of 1,000 stayed undecided.
- In our breast, colorectal and lung cancer phase 3 trials: 47% met (Del Paggio et al. 2021 found 58% in a similar set).
  Progression-free survival as the main goal: 59% met (Del Paggio 73%); overall survival: 27% (Del Paggio 42%). The same
  pattern, a little lower.
- Rates by cancer type, ALS, phase, endpoint, biomarker selection, drug type, sponsor and design are on the dashboard,
  with 95% intervals, small groups greyed out, and how many trials were undecided in each group (a bias risk).
  **Linked to, not caused by.**
- A sealed forecast board: 18 ongoing trials with plain base-rate probabilities, sealed on GenLayer, scored later. No
  skill claimed.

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
