# Gen for Med

**Did this finished drug trial meet its main goal? One open record on GenLayer, checked by several AI validators,
with the number or sentence each answer rests on.**

Brilliant Nodes, December 2026. A GenLayer builder project. **Scientific research record, not medical advice.** It
reports what trials reported about their own main goal (primary endpoint); it does not say whether a treatment helps
anyone. No money, no token, no trading. Code: MIT (`LICENSE`). Data: CC BY 4.0 (`LICENSE-DATA`).

**Built by Brilliant Nodes on GenLayer.**

Website: https://brilliantnodes.github.io/gen-for-med/ (served from `docs/`). The record: one contract on GenLayer
Studio, `0xEa6ACaB6d5d60d9629e4124fD1De3363809e3F2E` (`docs/data/contract.json`).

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

On a **held-out set** of 60 hard trials whose labels no one writing a rule ever saw (labels published before the final
contract read them). They are not untouched: all 1,000 trials, these included, were read by earlier development
versions, and the v2.2 matching fixes came from counting why those runs gave no answer (10 of these 60 were in that
re-run). On those 10 the validators scored 5/10, against 31/45 on the rest.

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

Paired, on the same 55 trials: the validators were right where the simple rule was wrong 18 times, and the reverse 3
times (all 3 were trials the validators left undecided); exact McNemar test p = 0.0015. The 0/39 "wrongly called met"
is for the held-out set: the full record has at least one known wrong "met", KEYNOTE-040 (see Limits), which is in
neither reference set.

Trials stopped for a reason unrelated to the drug count as "not met" in this table (5 held-out trials, all left
undecided by the validators). Leaving them out would give 36/50 vs 21/50. In the met-rates below they are left out.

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

- 284 of 611 trials met their main goal (46%, 95% range 43%-50%). "611" counts trials with a met / not-met verdict; 649 trials have a verdict of some kind, and the other 38 were stopped for a reason unrelated to the drug, which says nothing either way. 351 of 1000 stayed undecided. If every undecided trial had not met / had met, the rate would be 30% / 66%.
- Uneven "no answer": on the held-out check the validators gave no answer for 7 of 16 trials that met their goal and 7 of 34 that missed it. Corrected for that one effect, the estimate is about 55% (rough range 44%-69%; it rests on 16 and 34 held-out trials). The range comes from 200,000 draws of the three proportions from their Jeffreys posteriors (`tools/dashboard.py`, `adjusted_range`). It also assumes that the held-out trials, which over-sample hard cases, are left undecided as often as other trials that met or missed their goal.
- Del Paggio et al. 2021 found 173 of 298 (58%) in phase 3 drug trials in breast, bowel and non-small cell lung cancer published in seven major journals; that includes "not worse than" trials. Their superiority trials alone: 153 of 272 (56%), the fairer figure for our group, which leaves "not worse than" trials out. Our closest matched group (phase 3, the same three cancers, anticancer efficacy goals, no supportive-care, biosimilar or non-inferiority trials): 60 of 136 (44%; 26 undecided; bounds 37%-53%). Advanced-cancer trials with "time before the cancer grew" as the main goal: 29 of 44 (Del Paggio 84 of 115, 73%); with "how long patients lived": 14 of 36 (Del Paggio 28 of 66, 42%). Del Paggio's two figures are for palliative superiority trials only. The "no answer" correction is not applied to these groups: they have far fewer undecided trials (8%-15%) than the held-out check implies (at least 21%), so it would not be valid. Differences remain (publication years and journals, registry-only trials, keyword filters, and 8 trials of drugs first made for other uses, such as aspirin and metformin, 7 of which did not meet their goal), so read this as a rough check, not a replication.
- **Not all 886 "cancer" trials are cancer trials.** The registry's "neoplasms" search, step 1 of the frozen rule, also returned 86 trials of other conditions (psoriasis, myasthenia gravis, Crohn's disease, uterine fibroids, polycystic ovary syndrome and others; 53 not tumour conditions at all, 33 benign or pre-cancerous growths). A fixed word rule picks them out: no cancer word in the registry's conditions or title (`tools/noncancer.py`; the list with the reason for each is `data/selection/non-cancer-v1.csv`). They stay in, because the list was frozen before any run, but they met their goal far more often (43 of 51 with a verdict). Without them, 241 of 560 trials met their main goal (43%, 95% range 39%-47%), against 284 of 611 (46%); cancer trials alone (also leaving out ALS): 233 of 521 (45%). The forecast base rates and the Del Paggio matched group contain none of them, so both are unchanged. On the rates page they have their own row in the disease table.
- Rates by disease (cancer types and ALS), phase, main goal, tumour-marker selection, kind of drug, who ran the trial and design are on the dashboard with 95% ranges, the undecided count per group and how far it could move each rate.

**Linked to, not caused by.** None of this says whether a treatment helps anyone.

## Sealed forecast board

5 ongoing cancer trials with no published or presented main result (last checked 7 Dec 2026), each with a plain base-rate probability sealed on the same record before the trial is judged in it (sealed 8 Dec 2026, 16:10 Dubai time, UTC+4), and scored by the contract later. The fixed rule left only 5 of 20 candidates; we did not loosen it. The base rates pool cancer phase 3 and phase 2/3 trials, company and academic; all 5 board trials are academic, and in this record trials not run by a company met their goal less often (2 of 40 for "how long patients lived", where the board uses 31%). Board v1 (18 trials) was withdrawn because three of its trials had published results years earlier. No skill is claimed.

## Why GenLayer

The judgement "did this trial meet all its prespecified main goals" already decides real things: prediction markets on
trials resolve on exactly that rule, applied by one commercial firm. Gen for Med makes the same kind of judgement
public and checkable: several validators with different models must agree; each verdict carries its evidence in place;
anyone can add a trial without asking us; every ruling stays in the public history; a failed AI call writes nothing. A
reopen needs a page not used before that names the trial, or a newer registry record. In v2.3, the record's contract,
this is a weak check: today any new link that names the trial counts as new evidence, so a decided verdict could be
asked again from new accounts. Reopen has also never been run on the live record, and it reads the stored record twice
in one call, a known Studio risk; v2.4 reads it once and closes the query-string trick, v2.4.1 also closes the dot-segment and known-mirror tricks, and both were run live on separate demo contracts (see "Contract versions" below). In the final run, 281 of 296
transactions reached agreement and 13 did not (sent again); in 119 of the agreed ones at least one validator disagreed.
131 trial readings got no answer from the leader's AI (nothing written) and were sent again; 5 trials were sent 5 times.

The honest limit: a single off-chain script calling several AIs could produce similar labels. What it cannot give is
permissionless additions, public challenges and a record that no operator controls. The record is on GenLayer Studio,
a test network that can be reset (no funded Bradbury testnet key was available). The accuracy study itself is
off-chain science, published with the data.

## Contract versions

- **v2.3** (`contracts/gen_for_med.py`; its hash is in `docs/data/contract.json`): the one record of 1,000 trials plus
  PHOENIX, and the forecast board. A deployed contract cannot be changed, so the record stays on v2.3.
- **v2.4** (`contracts/gen_for_med_v24.py`), on a separate demo contract,
  `0xD68512bA12d375fc67e8d6350CBCd93AF1de73dA` (https://explorer-studio.genlayer.com/address/0xD68512bA12d375fc67e8d6350CBCd93AF1de73dA).
  It reads each stored record once per call; ignores anything after `?` or `#` in a reopen link when deciding whether
  the page is new; lets a new reading replace the current verdict only when it rests on words that are on the new page
  and not on the registry or the papers read in that same reading (or, with no link, on registry text that changed);
  refuses quotes that are only a
  goal's registered definition (`Q_DEFINITION`); refuses a superiority "met" when every quoted 95% range includes "no
  difference" (`Q_RANGE`); caps forecasts at 50 per account. Applied to the record, the two new checks would have left
  4 of its 649 verdicts undecided (`eval/v24-would-change.json`).
  v2.4 compares text, not meaning: the same paper under another address, or a page that restates numbers the record
  has already read, still counted as new (audit 3). v2.4.1 narrows the first route (below).
- **The v2.4 demo** (8 Dec 2026, Dubai time; `examples/demo-v24.json`), 3 trials on the demo contract:
  - deploy `0x2b26f210d98bba78a6683b2024d65f6855d775fdb4c011bf498d4c278bd7eb46` (22:42);
  - submit `0x9deb652f910afc2b261cc3570492d35988ef486bb0b0b1d73e183a0fa42bbab1` (22:48): VISION (NCT03511664) met,
    NCT02252042 undecided by the new range check, NCT02420821 mixed (an earlier try at 22:43 got no AI answer and wrote nothing);
  - **genuine reopen** `0x891833489651dbadb0232c91b28535c37a569ff5d1b74ea09260ba39f5bdd21e` (22:52), from a fresh
    account: VISION read again with its NEJM 2021 results paper (NCBI's BioC text of PubMed 34161051), which the record
    had not read; the new reading rests on the paper's sentence and became current (met, as before). An earlier try at
    22:50 was refused because the leader's copy of the page did not load;
  - **query-string trick, refused** `0x5e76203496cf4a99e8bb046584065a7da6b70a20f00bf3f185233aa855722b36` (22:53), from
    another fresh account: the same page with `?v=1`, refused as "already used".
  - PubMed's own pages answer GenLayer nodes with a robot check (HTTP 203), so they cannot serve as reopen pages
    (`examples/probe-reopen-pages.json`).
- **v2.4.1** (`contracts/gen_for_med_v241.py`), the newest code, on a fresh demo contract,
  `0x3dEe32102D8ee41DF872D92f6fFa0C2eB7e0bAC5` (https://explorer-studio.genlayer.com/address/0x3dEe32102D8ee41DF872D92f6fFa0C2eB7e0bAC5).
  Changes from v2.4, all from the third audit (9 Dec 2026) and its own demo:
  - a reopen link's `.` and `..` parts are resolved, and the known addresses of one paper (PubMed, NCBI's BioC text,
    Europe PMC, PMC copies) count as one page per PubMed or PMC number;
  - a reopen reading whose quote contains, or is contained in, words already used for the trial (from an earlier
    reopen page) does not replace the verdict; a quote that only partly overlaps earlier words is not blocked;
  - the definition check also covers the results header (`R.result.N`, which repeats the outcome's title and definition);
  - the range check also reads intervals written without "CI" before the numbers, "95 percent", and "CI" after the
    numbers; it applies to "stopped early for clear benefit"; and a superiority "met" is refused when the first posted
    analysis of **any** main result has a range that includes "no difference";
  - a "met" or "mixed" cannot rest on a posted analysis that calls itself nominal, descriptive or exploratory;
  - at most 10 reopens per trial, so many fresh accounts cannot fill the record with one trial;
  - when a paper quote's sentence cannot be found, the stored context is the text around the quote, not the start of
    the page.
  Applied to the record, its checks would leave the same 4 of 649 verdicts undecided (`eval/v241-would-change.json`;
  the all-main-results range rule needs every posted analysis, which the record does not store, so its effect on the
  record is not counted).
  **What v2.4.1 still does not stop:** it compares text, not meaning. A page that restates, in other words, numbers the
  registry already shows still counts as new; so does the same paper under its PubMed number and then its PMC number,
  or at an address the contract does not know. A preprint indexed by Europe PMC can still be given as a reopen page.
  So v2.4.1 makes re-asking harder but does not end it; the agreement of independent validators is the real guard, and
  every ruling stays in the public history.
- **The v2.4.1 demo** (9 Dec 2026, Dubai time; `examples/demo-v241.json`), 3 trials, 4 fresh accounts:
  - deploy `0x8a457859da52bfa5dd0883018a2177d4897bc24fc7db0037e282dc9ab5245bc9` (15:46);
  - submit `0x9216813f8d2dd83058c946f0a87e3a983120c453fea1b1fea305b613bd01e095` (15:47): VISION met; KEYNOTE-040
    (NCT02252042) undecided: the AI quoted its second main result, which the registry marks "nominal", and code refused
    it; NCT02420821 mixed;
  - **genuine reopen** `0xbc31c32c0cd56f9d176da2ee7a04d964b433109f6f02fc36b47ab0c1df24057b` (15:48): VISION read again
    with its NEJM 2021 paper; the reading rests on the paper's conclusion sentence and became current (met, as before;
    3 validators agreed, 1 disagreed);
  - **refused**: the same page with `?v=1`, `0xbd82df69b013e13fc19a22351b94ca27c99415aa85b74f9325d4e624b15d745d` (15:49);
    the same page with a `x/../` dot segment, `0xf7cd277e9f6757dbdf8b787f59434b4832de1abc7a4ed0102bba2bd5bebdc290` (15:50);
    the same paper at another NCBI address (BioC XML), `0x89bc8f951cb4b0d58de7c63dd80d866d77f04d90443427f99dd6705845fe6597` (15:50).
    All three: "this page was already used for this trial".
  - A first v2.4.1 deployment the same afternoon (`0x4650Cbe31E29596F52931baCc4F2292dC849B277`, 15:42-15:43) recorded
    KEYNOTE-040 as **met** by quoting that nominal second result. That gap was closed (the nominal and all-main-results
    rules above) and the contract deployed afresh; the first one is kept in the demo file.

## How it works (short)

1. `submit("NCT...,NCT...")`, 1 to 10 trials per transaction, by anyone.
2. Each validator fetches: 1 ClinicalTrials.gov request for the batch; 1 Europe PMC request for registry-linked papers;
   1 Europe PMC search per trial without a posted main p-value or linked paper; up to 3 open-access full texts per
   batch (each Europe PMC call gets one retry). Code cuts the record into short numbered pieces; the AI answers; code
   checks every answer.
3. Validators require identical registry facts, re-check the leader's quote and its context with code (no AI), then
   read with their own AI and require the same verdict and design.
4. Views give each trial with its full history, and whole-number counts per group for the rates.

**The run, honestly.** All 1,000 frozen trials were judged on the one contract between 07 Dec 2026 10:14 and 08 Dec 2026 15:56 Dubai time (296 submit transactions from the runner; PHOENIX was added separately by a fresh account, transaction `0xdab7307889ddc0aee2b87d86dfb4374a4f24281d7546e00074f091b62703d549` on 8 Dec 2026 at 16:04 Dubai time, sender `0x5842ef97e306099fc329fc1d2e4afa82caf82313`, record entry 1000 (an earlier try on 7 Dec got no AI answer and wrote nothing; `examples/phoenix-submit.json`); the 5 forecast seals are on the same contract). Studio executes one contract's transactions strictly one after another (2-7 minutes each, longer when the leader rotates after a disagreement), so the run took about 30 hours, including about 7 hours when a workspace restart stopped the runner and the contract sat idle. In-flight transactions were waited for after each restart, not resent; two transactions were resent by a runner bug before it was fixed, and the contract refused both ("already recorded", nothing written). Details in `PROGRESS.md`.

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
.venv/bin/python -m pytest tests/direct -q                                                 # on v2.4.1 (newest)
GFM_CONTRACT=$PWD/contracts/gen_for_med_v24.py .venv/bin/python -m pytest tests/direct -q  # on v2.4
GFM_CONTRACT=$PWD/contracts/gen_for_med.py .venv/bin/python -m pytest tests/direct -q      # on v2.3, the record's code
.venv/bin/python tools/mutate.py                                                            # mutations of v2.4.1
```

On v2.4.1: 407 tests pass, plus the second audit's two probes, which must fail and do (strict expected failures); 2
tests of older behaviour are skipped. The third audit's probes are rewritten as tests that must not find the weakness
(dot segments, words repeated at a second address, the results header, range wordings); one remaining limit (a page
restating the registry in other words) is pinned by a test and stated above. On v2.4: 357 pass, 2 strict expected
failures, 52 skipped (v2.4.1-only). On v2.3: 316 pass (both second-audit probes pass there, showing the weaknesses v2.4
fixed), 95 skipped. Mutation testing: 75 of 75 mutations of v2.4.1 are caught (`eval/mutation-v2.4.1.json`), 55 of 55
of v2.4 (`eval/mutation-v2.4.json`) and 33 of 33 of v2.3 (`eval/mutation-v2.3.json`).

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
- A true quote can sit beside a wrong verdict. **One known wrong verdict:** NCT02252042 (KEYNOTE-040) is recorded as
  met, but its sponsor announced on 24 July 2017 that it did not meet its primary endpoint (overall survival, hazard
  ratio 0.82, 95% range 0.67 to 1.01, one-sided p = 0.03;
  [Merck](https://www.merck.com/news/merck-provides-update-on-phase-3-study-of-keytruda-pembrolizumab-monotherapy-in-patients-with-previously-treated-recurrent-or-metastatic-head-and-neck-squamous-cell-carcinoma-hnscc/),
  [OncLive](https://www.onclive.com/view/pembrolizumab-falls-short-in-phase-iii-head-and-neck-cancer-trial)). The
  validators' one-line reason says the range excludes 1, which is false; the simple p < 0.05 rule also says met. It is
  in neither reference set, so the accuracy numbers do not include it. Three more rest on weak ground
  (`eval/v24-would-change.json`): NCT02420821 (mixed) rests on the registered outcome definition, and NCT00002784 and
  NCT00960440 (met) rest on ranges that touch "no difference". Version 2.4's range check left KEYNOTE-040 undecided
  when the reading quoted its first main result; version 2.4.1 also refuses it when the reading quotes the second,
  "nominal" result (both shown live on the demo contracts). The record's contract (v2.3) cannot be changed.
- Reopen (asking again with new evidence) has never been run on the live record (v2.3); it ran live only on the v2.4
  and v2.4.1 demo contracts.
- AI models remember famous trials; the quote must still be on the fetched page. Forecasts are never tested on the past.
- Rates come from a sample of trials that told the registry something; that bias is reported.

Neutral wording throughout: "did not meet its primary endpoint", never "failed drug".
