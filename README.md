# Gen for Med

**Did this finished drug trial meet its main goal? One open record on GenLayer, checked by several AI validators,
with the number or sentence each answer rests on.**

Brilliant Nodes, December 2026. A GenLayer builder project. **Scientific research record, not medical advice.** It
reports what trials reported about their own main goal (primary endpoint); it does not say whether a treatment helps
anyone. No money, no token, no trading. Code: MIT (`LICENSE`). Data: CC BY 4.0 (`LICENSE-DATA`).

**Built by Brilliant Nodes on GenLayer.**

Website: `docs/` (static; to be served by GitHub Pages at https://brilliantnodes.github.io/gen-for-med/ once Pages is
switched on). The record: one contract on GenLayer Studio, `0xEa6ACaB6d5d60d9629e4124fD1De3363809e3F2E` (`docs/data/contract.json`).

## The problem, in plain words

There is no free, checkable list of which finished drug trials met their main goal. The well-known success rates are
paid and count drugs that moved on to the next phase, not trials that worked. Press releases can make a miss sound like
a win. A simple rule ("the first main result has p < 0.05") gives no answer for almost half of finished trials and
cannot read "not worse than" trials, several main goals, or trials stopped early.

## The solution, in plain words

Anyone sends finished trials by registry number. GenLayer validators, each with its own AI model, fetch the public
record themselves (ClinicalTrials.gov and the results paper) and must agree on one verdict per trial: met, not met,
mixed, stopped early (clear benefit, unlikely to work, safety, or another reason), or undecided. Each verdict stores the
number or sentence it rests on, shown in place (the whole posted analysis or the paper sentence), and code checks the
words are really on the record and about the main goal. When the record does not decide it, the answer is
"undecided": it refuses rather than guesses. Facts like phase, sponsor and disease come from the registry in code,
never from an AI. All 1,000 verdicts sit in **one** contract, written by one version of the code, that anyone can add
to.

## How often does it agree with an independent check?

On a **held-out set** of 60 hard trials that were never used to tune the rules (labels published before the final
contract read them):

| 60 held-out trials | Gen for Med validators | simple rule: first main result p < 0.05 |
|---|---|---|
| **said correctly whether it met its main goal** (no answer counts as wrong) | **36/55 = 66% (52-77)** | **21/55 = 38% (26-51)** |
| gave an answer at all | 37/60 = 62% (49-73) | 30/60 = 50% (38-62) |
| correct when it answered | 36/36 = 100% (90-100) | 21/30 = 70% (52-83) |
| trials that met their goal: called met | 9/16 = 56% (33-77) | 6/16 = 38% (18-61) |
| trials that met their goal: wrongly called not met | 0/16 = 0% (0-19) | 2/16 = 12% (4-36) |
| trials that met their goal: no answer | 7/16 = 44% (23-67) | 8/16 = 50% (28-72) |
| trials that did not meet it: wrongly called met | 0/39 = 0% (0-9) | 7/39 = 18% (9-33) |
| trials that did not meet it: no answer | 12/39 = 31% (19-46) | 17/39 = 44% (29-59) |
| trials that missed their goal called met (of those answered: 27 / 22) | 0/34 = 0% (0-10) | 7/34 = 21% (10-37) |

On the 60 **development** trials that the rules were tuned on (so this flatters the validators): validators
31/50, simple rule 18/50 (met vs not met, end to end). Run to run, 49 of 60 development verdicts were identical between v2.2 and v2.3 (the AI models asked afresh).

**Who made the reference answers: AI agents, not doctors.** For each set, two AI labelling agents worked blind to each
other and to Gen for Med, then an AI adjudicator settled disagreements under a written rulebook (`docs/rulebook-v2.md`).
On the held-out set all three were the same model (claude-opus-5-5), so their agreement (verdict 58/60, kappa 0.96)
may be inflated; the two disagreements were both China extension studies (`eval/heldout/AGREEMENT-heldout-v1.md`). AI
labellers and AI validators may share blind spots. No clinician has checked the labels yet. The trials over-sample hard
cases, so these numbers describe hard cases, not an average trial. Every trial: `eval/ACCURACY.md`.

Why "met vs not met": the simple rule can only answer met or not met, so an exact 8-way match would be unfair to it.

## How often trials met their main goal (all 1,000; `docs/rates.html`)

- 284 of 611 trials with a verdict met their main goal (46%, 95% range 43%-50%); 351 of 1000 stayed undecided. If every undecided trial had not met / had met, the rate would be 30% / 66%.
- Uneven "no answer": on the held-out check the validators gave no answer for 7 of 16 trials that met their goal and 7 of 34 that missed it. Corrected for that one effect, the estimate is 55% (rough; small counts).
- Del Paggio et al. 2021 found 173 of 298 (58%) in phase 3 drug trials in breast, bowel and non-small cell lung cancer published in seven major journals. Our closest matched group (phase 3, the same three cancers, anticancer efficacy goals, no supportive-care, biosimilar or non-inferiority trials): 60 of 136 (44%; 26 undecided; bounds 37%-53%). Advanced-cancer trials with "time before the cancer grew" as the main goal: 29 of 44 (Del Paggio 84 of 115, 73%); with "how long patients lived": 14 of 36 (Del Paggio 28 of 66, 42%). Del Paggio's two figures are for palliative superiority trials only. Differences remain (publication years and journals, registry-only trials, keyword filters), so read this as a rough check, not a replication.
- Rates by disease (cancer types and ALS), phase, main goal, tumour-marker selection, kind of drug, who ran the trial and design are on the dashboard with 95% ranges, the undecided count per group and how far it could move each rate.

**Linked to, not caused by.** None of this says whether a treatment helps anyone.

## Sealed forecast board

5 ongoing cancer trials with no published or presented main result, each with a plain base-rate probability sealed on the same record before the trial is judged in it, and scored by the contract later. The fixed rule left only 5 of 20 candidates; we did not loosen it. Board v1 (18 trials) was withdrawn because three of its trials had published results years earlier. No skill is claimed.

## Why GenLayer

The judgement "did this trial meet all its prespecified main goals" already decides real things: prediction markets on
trials resolve on exactly that rule, applied by one commercial firm. Gen for Med makes the same kind of judgement
public and checkable: several validators with different models must agree; each verdict carries its evidence in place;
anyone can add a trial without asking us; a recorded trial can be reopened only with new evidence, and every ruling
stays in the history; a failed AI call writes nothing. In the final run, 281 of 296 transactions reached agreement and 13 did not (sent again); in 119 of the agreed ones at least one validator disagreed.

The honest limit: a single off-chain script calling several AIs could produce similar labels. What it cannot give is
permissionless additions, public challenges and a record that no operator controls. The record is on GenLayer Studio,
a test network that can be reset (no funded Bradbury testnet key was available). The accuracy study itself is
off-chain science, published with the data.

## How it works (short)

1. `submit("NCT...,NCT...")`, 1 to 10 trials per transaction, by anyone.
2. Each validator fetches: 1 ClinicalTrials.gov request for the batch; 1 Europe PMC request for registry-linked papers;
   1 Europe PMC search per trial without a posted main p-value or linked paper; up to 3 open-access full texts per
   batch (each Europe PMC call gets one retry). Code cuts the record into short numbered pieces; the AI answers; code
   checks every answer.
3. Validators require identical registry facts, re-check the leader's quote and its context with code (no AI), then
   read with their own AI and require the same verdict and design.
4. Views give each trial with its full history, and whole-number counts per group for the rates.

**The run, honestly.** All 1,000 frozen trials were judged on the one contract between 07 Dec 2026 10:14 and 08 Dec 2026 15:56 Dubai time (296 submit transactions from the runner; PHOENIX was added separately by a fresh account, and the 5 forecast seals are on the same contract). Studio executes one contract's transactions strictly one after another (2-7 minutes each, longer when the leader rotates after a disagreement), so the run took about 30 hours, including about 7 hours when a workspace restart stopped the runner and the contract sat idle. In-flight transactions were waited for after each restart, not resent; two transactions were resent by a runner bug before it was fixed, and the contract refused both ("already recorded", nothing written). Details in `PROGRESS.md`.

Details: `DESIGN.md`. Rules for verdicts: `docs/rulebook.md`, `docs/rulebook-v2.md`. Audit and fixes: `PROGRESS.md`.

## Use it

```
python tools/gfm.py lookup NCT02429427      # one trial from the one record
python tools/gfm.py rates endpoint_type     # met-rates from the contract's own counts
python tools/gfm.py submit NCT...,NCT...    # add trials (throwaway Studio account, test GEN only)
```

`SKILL.md` tells an agent how to look up or add trials. Data: `docs/data/` (CSV and JSON, CC BY 4.0).

Run the tests and the mutation check:

```
python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest tests/direct -q
.venv/bin/python tools/mutate.py
```

33 of 33 mutations of the contract are caught by the tests (`eval/mutation-v2.3.json`), including the three the audit found uncaught.

## Prior art, with credit

| project | what it does | difference |
|---|---|---|
| metaremover/clinical-trial-endpoint-audit-escrow (GenLayer) | adjudicates "primary endpoint met" (p < 0.05, no safety hold) to release escrow | same per-trial question, with money and a p-value rule; we measure that rule's errors and keep money out |
| bars26/genlayer-trialpledge (GenLayer) | bonds that results are posted on time and the registered outcome is reported | transparency of one sponsor; we reuse its proven fetch pattern (ClinicalTrials.gov v2 + Europe PMC from GenVM) |
| registry-outcome-trace, trialign, trialtrace, trial-lens, trialproof (GenLayer) | whether reported outcomes match registered ones | reporting consistency, not whether the trial met its goal |
| Readout Ledger (kristjanreba) | forecasts for ~1,000 phase 3 trials, resolved by the first-primary p < 0.05 rule | its rule is the one we test |
| CT Open (UCSD/Elsevier, COLM 2026) | automatic outcome labels from one fixed GPT-5.4 pipeline; one physician checked 100 questions | no multi-model agreement, no per-label evidence trail, no challenge route |
| CTO (Gao et al.) | weak automated labels, MIT licence | not used here (no comparison was run) |
| Del Paggio et al., JAMA Oncol 2021 | 298 phase 3 cancer drug trials read by people: 58% met | our benchmark for rates (matched subset); its trial list is not open |
| Kalshi / AppliedXL | trial markets resolved on "all prespecified primary endpoints were met" | closed and commercial; we are open, neutral and money-free |

Settlement Calendar (Brilliant Nodes) supplied the repository layout, test harness and Studio tools.

## Limits

- We are not clinicians, and the reference labels were made by AI agents. Every number comes with its error rate.
- Coverage is limited by what is public: many registry results have no statistical test, and many papers do not carry
  the registry number. Those trials end undecided rather than guessed, and trials that met their goal end undecided
  more often than trials that missed it, which pushes the plain met-rate down (`docs/rates.html` shows bounds and a
  corrected estimate).
- Of 284 "met" verdicts, 72 rest on a registry p-value alone; the card shows the whole posted analysis next to it, and a registry hazard ratio above 1 with no stated direction cannot support "met" (2 such trials were left undecided).
- A true quote can sit beside a wrong verdict; the code checks narrow this and the reference sets measure it.
- AI models remember famous trials; the quote must still be on the fetched page. Forecasts are never tested on the past.
- Rates come from a sample of trials that told the registry something; that bias is reported.

Neutral wording throughout: "did not meet its primary endpoint", never "failed drug".
