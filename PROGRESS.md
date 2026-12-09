# Progress (Dubai time, UTC+4)

Project week: Mon 7 Dec 04:00 to Mon 14 Dec 03:59. Build by Tue 8 Dec; trial runs Wed to Fri.

## Sunday 6 Dec

- 20:33 Start. ClinicalTrials.gov API v2 reached from the built-in browser (v2.0.5, data timestamp 2026-12-04 10:00).
- 20:40 **Selection frozen** (`data/selection/`, commit 2607a1d at 20:44), before any validator run: 886 cancer
  phase 3 + 114 ALS = 1,000. Only 114 ALS trials exist under the rule, so the planned 150 could not be met; the gap
  went to cancer (RULE.md). The plain p < 0.05 rule gives no answer for 477 of the 1,000.
- 20:53 Contract and 207 direct-mode tests (d345575).
- 20:55 Smoke run s1 on Studio (1 trial, 15 s): validators fetched ClinicalTrials.gov themselves. Confirmed day-1
  question: GenVM fetches ClinicalTrials.gov API v2 and Europe PMC (papers came back in L1).
- Pre-registered live batch **L1** (tools/live.py `l1()`): the first 10 cancer-cohort trials in hash order with
  posted results and a non-industry lead sponsor. Run five times while fixing what each run showed:

| run | Dubai | contract | tx | seconds | votes | verdicts (not UNCLEAR) | what it showed / fix |
|---|---|---|---|---|---|---|---|
| s1 | 20:55 | 0xecab5a116aa70E58d77c30bB86dDc7eCCAB6C62E | 0x92fbb9de...9a87b41 | 15 | 3 agree, 1 disagree, 1 timeout | 1 of 1 | works |
| l1 | 20:59 | 0xcCA0B60688BcB2560C82f3d06D90F002f23f95Cd | 0x354d0753...60c28fb | 233 | 3 agree, 2 idle | 2 of 10 | journal field missing; no audit trail of segments |
| l1b | 21:04 | 0x6F46d88d80F777e9a7442949c5B72A8812Ed437f | 0x7718b11e...0ee4455 | 114 | 3 agree, 2 idle | 0 of 10 | models merged long rendered lines (misquotes caught by code); per-trial paper searches returned nothing |
| l1c | 21:07 | 0xd8c6b06af2e118002f22f8F3d5c3C11F0D93Df10 | 0xf57941cf...51725df8 | 76 | 3 agree, 2 idle | 0 of 10 | models wrote the quote into the segment field; MET/NOT_MET from group medians alone |
| l1d | 21:11 | 0x85F02885DD3d26Ef78c721c2DfceE94b23A4EC53 | 0x66f6aa67...fa88b474 | 132 | 3 agree, 2 idle | 2 of 10 | stable; coverage limited by missing papers |
| l1e | 21:18 | 0x8a023cA31787918fBA7229d1e5Eafe5969f2Dc45 | 0x256939c1...ded74 | 326 | 3 agree, 2 disagree | 3 of 10 | DERIVED registry links found the Ewing sarcoma paper (JCO 2021) |
| relyvrio | 21:21 | 0x8E9f07236365B4a4D6D15FEaF605AC4468523883 | 0xe9aa16ff...e2d5e7 | 122 | 3 agree, 2 idle | 0 of 1 (+ PHOENIX NOT_ELIGIBLE) | CENTAUR UNCLEAR: safety outcomes registered as primary; prompt now says they are descriptive |
| relyvrio2 | 21:24 | 0xE737fCe34Da53A273fDb59aC5C3547080d2eDeFf | 0x95febc7d...79068 | 139 | 3 agree, 2 idle | 1 of 1 | CENTAUR MET, but quoted the alpha rule, not the result: new check Q_CRITERION |
| relyvrio3 | 21:28 | 0x36911074f3498bFe27123C56492B4B86D17891A4 | 0xbb1da5ac...06782df3 | 102 | 3 agree, 2 idle | 0 of 1 | Q_CRITERION caught the same rule quote; prompt now asks for the result sentence |
| l1f | 21:31 | 0xE0b5681188Aa1B3079508527edEa2433ECB0e654 | 0x3ffe3023...d7ca85f6 | 45 | 3 agree, 2 disagree | 1 of 10 | final prompt; Europe PMC answered nothing to the leader: one retry added |
| **l1g** | 21:33 | 0x7db5a24af22efa58D5a00897cB211115FC792a63 | 0x4c104ad2...f99d868cb | 32 | 3 agree, 2 idle | 3 of 10 | **final contract**: same 3 NOT_MET as L1e (another leader model), 7 UNCLEAR |
| relyvrio4 | 21:30 | 0xfCEe14c766938aF12A607D85D100a73A96526872 | 0x6c259392...adbc42b4 | 54 | 3 agree, 2 idle | 1 of 1 | **CENTAUR MET** quoting the NEJM abstract's ALSFRS-R result; **PHOENIX NOT_ELIGIBLE** (registry status still "unknown") |

  L1e and L1g verdicts (the same three, all with paper quotes, all "did not meet its primary endpoint"): NCT02429427 (REACT, celecoxib, JAMA
  Oncol 2021), NCT01231906 (Ewing sarcoma VTC, JCO 2021), NCT01806259 (ketorolac, PLoS One 2019). The other 7 posted
  results with no statistical test and no paper was found: UNCLEAR, as the rulebook requires.
- 21:22 Rulebook v1 and DESIGN.md. 21:26 README, SKILL.md, CLI, site skeleton. Hand-check draft regenerated so that
  no trial any validator has read is in it (12 such trials excluded; strata unchanged).

- 21:36-22:06 Coverage work (project owner's request): a second paper from each trial's own Europe PMC search,
  open-access full-text Results paragraphs, single-arm threshold rule, per-protocol/subgroup trap, lapsed registry
  status read after the trial's own completion month. Checkpointed runner `tools/run.py` (several contracts in
  parallel, resumable in short chunks, every tx hash recorded in `examples/run-<tag>.json`).
- Coverage pilot (pre-registered: first 30 trials in hash order outside the hand-check set and never read before):
  **pilot-before** (contract as of 21:33, 3 contracts): 10 UNCLEAR of 30 (33%), 2 NO_EVIDENCE, so 12 of 30 (40%)
  without a verdict. **pilot-after** (coverage changes, 21:48): 20 of 30 judged, 6 UNCLEAR (30%); the third batch went
  through three leader rotations and never finished. Both are on `examples/run-pilot-*.json`.
- 22:19 **Hand labels frozen** (commit 4b4c47b) before any comparison: two blind passes (verdict kappa 0.90; MET vs
  not-MET kappa 0.96), adjudicated under rulebook v2. Copied to `eval/` and `docs/rulebook-v2.md`.
- 22:21 **Contract v2**: prompt and code checks follow rulebook v2 (14 new rules), v1 archived. First v2 batches
  (run full-v2 / full-v2s5, 22:22-22:50) showed three checks too strict (a "similar trial" stop, "low probability" of
  success, a stop reason in the clause next to the quote): **v2.1** fixed them (22:50); v2 archived. v2 results are kept
  in `examples/run-full-v2*.json` and marked by version; nothing from v2 is used for the numbers below.
- 22:51 **Full run on v2.1** (`run-full-v21`): 8 contracts in parallel, 5 trials per transaction (10 with full texts
  timed validators out). Order: the 60 hand-check trials, then pilot30, then the rest in hash order. When the
  leader's model call fails, the contract records abstentions (S_MISSING); the runner redoes those trials in pairs on
  a fresh contract of the same version.

- 7 Dec 01:40 Dubai: **full run complete on contract v2.1**: all 1,000 judged (270 batches incl. redos, 322 Gen for
  Med transactions in total, 57 contract deploys, about 38 test GEN at Studio's 0.1 fee estimate). Verdicts: MET 244,
  NOT_MET 207, MIXED 29, STOPPED_FUTILITY 33, STOPPED_OTHER 45, STOPPED_SAFETY 7, STOPPED_EFFICACY 3, UNCLEAR 410
  (41%), NO_EVIDENCE 22. Met-rate among decided verdicts: 247/523. 10 trials accepted on 0x4C8A462c were missing from
  that contract's state when read back and were re-judged on fresh v2.1 contracts (noted in the run file).
- Coverage pilot on v2.1: 10/30 UNCLEAR (33%), the same as before the coverage work (10/30), under the stricter
  rulebook v2. The project target (35% or less) is met on the pilot but not across the 1,000 (41%). Main UNCLEAR
  reasons: the models abstain (M_UNCLEAR, about half), quotes not word for word on the page, quotes not about the
  primary outcome.
- Accuracy on the 60 hand-checked trials (eval/ACCURACY.md): validators right overall 42/60 (70%), plain rule 18/60 (30%).

- 7 Dec 02:00-02:20 Dubai: **contract v2.2** (matcher fixes found by classifying the 410 UNCLEARs: quotes run across
  one rendered analysis, ellipsis pieces, decimal middle dots, HTML entities and inline tags, the quote's own sentence
  naming the endpoint, survival/response aliases; evidence rules unchanged). Re-run on v2.2 (`run-rerun-v22`): the
  171 trials marked "not on page", "not about the primary outcome" or "model call failed", plus the 60 hand-checked
  trials. **No verdict: 432 -> 335 of 1,000** (UNCLEAR 410 -> 313). Accuracy on v2.2: 40/60 right overall (v2.1: 42/60;
  two co-primary trials labelled MET or STOPPED_EFFICACY were now called MIXED), still 0 of 24 missed-goal trials called
  met. 5 hand-check trials accepted on 0x7AF90E47 were missing from that contract's state and were re-judged.
- 02:30 Forecast board v1 sealed: 18 trials on 0x61F9010a7b3ccCAAF0134Bfd91475b21BD6dd3f0, probabilities 30% (OS,
  EFS/DFS main goals) to 60% (PFS, other), from our own met-rates; seal transactions in `data/forecast/board-v1.json`.

## Monday 7 Dec: independent audit, contract v2.3 and one record

An independent audit of commit cd93cc9 (7 Dec) found the project NOT READY: 2 critical, 9 high, 10 medium and 8 low
findings. What was done about each one, in the order of the audit:

- **C1, no single record.** The v2.1/v2.2 verdicts sat on 33 throwaway contracts merged by our script. Now ONE
  contract of the final version holds every verdict: `0xEa6ACaB6d5d60d9629e4124fD1De3363809e3F2E` (deployed 7 Dec 10:14 Dubai; a first deploy four
  minutes earlier held 0 trials and was replaced because the runner's read-back needed a `recorded` view). The site,
  the CLI (`lookup`, `rates`) and `docs/data/` read only that contract (`tools/readback.py`). The old contracts are
  listed in `data/dev-runs/`.
- **C1 / H3, the runner.** `tools/run_canonical.py` counts a transaction only if `result_name` is MAJORITY_AGREE; the
  old runner counted any FINALIZED status (three batches without agreement had slipped through). Contract v2.3 never
  writes a failed AI call: the trial is NO_ANSWER and can be sent again.
- **C2, forecast board.** Board v1 is withdrawn (ATLAS, ALTERNATE and PCS IV had published results years ago). Board
  v2: 5 trials (from 20 candidates checked on 7 Dec; 15 excluded by a fixed rule, each with its reason), sealed on the canonical contract on 8 Dec at 16:10 Dubai with base rates from the final record. Early submission can no longer block scoring (unfinished trials are not written, so
  anyone can submit a finished trial later).
- **H1, development vs held-out.** A held-out set of 60 (same strata, new hash) was drawn at 10:00, labelled by two
  blind AI agents and an AI adjudicator (all claude-opus-5-5), committed and pushed at 10:28:49 (55756a5) before the
  final contract read any of them. "Hand-checked" wording was replaced everywhere with an accurate description.
  (Audit 2: the held-out labels were never seen by anyone writing a rule, but 10 of the 60 trials were in the v2.2
  re-run whose "no answer" reasons drove the v2.2 matcher fixes; validators 5/10 on those, 31/45 on the rest.)
- **H2, the "..." quotes and aliases.** One sentence, at most 80 characters skipped, no negation in the gap; OS alias
  needs "death from any cause" and never counts with progression words; quote context at most two sentences. The
  auditor's probes A1-A3 are now tests that must fail to reproduce; mutations M1, M10, M13 are killed.
- **H4, version mix.** One pass of v2.3 over all 1,000 (+ the held-out 60, which are part of the 1,000).
- **H5, H6, uneven abstention and fair comparisons.** Headline is met vs not met end to end; both error types shown;
  STOPPED_OTHER is not counted as a missed goal; rates show bounds and an abstention-adjusted estimate; the Del Paggio
  comparison uses a matched subset and labels its PFS/OS figures as palliative superiority trials.
- **H7, bare numbers.** Every verdict stores its quote in place (the whole posted analysis or the paper sentence);
  a registry hazard ratio above 1 with no stated direction can no longer support MET (Q_DIRECTION). Of 284 MET verdicts, 72 rest on a registry p-value alone (the card shows the whole analysis); 2 trials were left undecided by the direction check.
- **H8, reopen.** A page not used before that names the trial, or a newer registry record; 2 reopens per account;
  UNCLEAR never replaces a decided verdict. (Audit 2: in v2.3 this is a weak check, since any new link that names the
  trial counts, and reopen has never been run on the live record; v2.4 tightens it.)
- **H9, live.** The site is live on GitHub Pages: https://brilliantnodes.github.io/gen-for-med/ (served from `docs/`).
  Bradbury: no funded key, so the record stays on Studio (said on every page).
- **Mediums and lows.** Vote table published and consensus wording corrected (M1); stale text fixed (M2); "AI labels,
  not clinicians" everywhere (M3); "What works" renamed (M4); plain words with codes in small print (M5); dashboard
  uses the contract's own facts and the plain rule reads all analyses (M6); no sideways scrolling at 390 px (M7);
  forecast details (M8); run-to-run stability reported (M9); each reason code has its own label (M10); FREEZE.json
  restored with amendments in a separate file (L1); internal names removed (L2); LICENSE and LICENSE-DATA (L3);
  Relyvrio withdrawal wording (L4); favicon (L5); check_preview month rule (L6); stored context (L7); sponsor caveat (L8).

The run, honestly: Studio executes one contract's transactions strictly one after another. The final run started
7 Dec 10:14 and ended 8 Dec 15:56 Dubai time (296 transactions; 13 without agreement, all re-sent). Gaps (all in
`runlogs`, summarised here): the workspace restarted at about 13:03, 17:22-17:29 and 22:24-22:50 on 7 Dec, and the
runner was stopped from about 03:41 to 10:35 on 8 Dec (about 7 hours with the contract idle); after each restart the
in-flight transactions were polled, never re-sent. Two transactions were re-sent by a runner bug (a local-time slip)
before it was fixed; the contract refused both ("already recorded", nothing written). For one hour (15:47-16:47 on 7 Dec)
unsent work was split into batches of 3 to cut leader rotations; it was slower per trial, so it went back to 5. Every
batch with a held-out trial was sent after the held-out labels were pushed (first held-out send 8 Dec 10:56).

Final numbers (from the one contract, read back 8 Dec):
- 1,000 trials: MET 281, NOT_MET 259, MIXED 31, STOPPED_EFFICACY 3, STOPPED_FUTILITY 29, STOPPED_SAFETY 8,
  STOPPED_OTHER 38, UNCLEAR 328, NO_EVIDENCE 23. Met-rate 284/611 = 46% (43-50); 351 undecided; bounds 30%-66%;
  abstention-adjusted estimate about 55% (rough range 44%-69%).
- Held-out (55 decided reference labels): validators 36/55 = 66% (52-77) vs simple rule 21/55 = 38% (26-51), met vs not
  met end to end. Validators called 0/39 not-met trials met and 0/16 met trials not met; no answer on 7/16 met vs 12/39
  not-met. Simple rule called 7/39 not-met trials met.
- Development (tuned on): 31/50 vs 18/50. Run to run (v2.2 vs v2.3): 49/60 identical.
- Consensus: 281 of 296 submit transactions agreed (13 without agreement, 2 refused duplicates); 119 of the 281 had at
  least one dissenting validator.
- Tests: 314 pass; mutation testing 33/33 killed. (After the second audit: v2.3 316 pass, v2.4 356 pass plus 2 strict
  expected failures; mutations 55/55 on v2.4.)

## Tuesday 8 Dec: second independent audit (b0d6901, 22:07 Dubai)

Verdict READY AFTER FIXES: every headline number reproduced from the raw files, on-chain state matches the site, the
held-out labels were frozen before the final contract read them, 314 tests and 33/33 mutations. What was fixed:

- The "adjusted for uneven no answer" column was removed from the Del Paggio table: the correction assumes at least
  about 21% of a group is undecided and the matched groups have 8%-15%, so it pushed our numbers towards the
  benchmark by construction. Del Paggio's superiority-only figure (153 of 272, 56%; checked on PMC7995135) is now the
  comparator for our group, and the 8 repurposed-drug trials in our group are named as a remaining difference.
- Reopen is described honestly: in v2.3 any new link that names the trial counts as new evidence; reopen has never
  been run on the live record, and it reads the stored record twice in one call (a known Studio risk).
- The forecast board shows when it was sealed: 8 Dec 2026, 16:10 Dubai time (5 seal transactions created 12:10:30 to
  12:10:57 UTC, read back from Studio; `sealed_at` 29945530 = 12:10 UTC). Base rates are labelled phase 3 including
  phase 2/3, and the page says trials not run by a company met their goal less often (2 of 40 for overall survival vs
  the board's 31%).
- Held-out disclosure (above, under H1); a range for the 55% estimate (44%-69%, Jeffreys posterior draws).
- PHOENIX: added by a separate, fresh account that the team made. Transaction
  `0xdab7307889ddc0aee2b87d86dfb4374a4f24281d7546e00074f091b62703d549`, 8 Dec 16:04 Dubai, sender
  `0x5842ef97e306099fc329fc1d2e4afa82caf82313`, record entry 1000; an earlier send on 7 Dec 13:34 Dubai
  (`0x63f0dff7074841d46d7bb9d713ae41349d2154356e3fe996c2069d3e917e891a`) got no AI answer and wrote nothing
  (`examples/phoenix-submit.json`).
- Retries disclosed: 131 trial readings got no answer from the leader's AI (nothing written) and were sent again
  (75 retry batches; 28 agreed transactions wrote nothing); 5 trials were sent 5 times.
- Small fixes: stale Pages text, "record entry 1000 of 1", 649 vs 611 defined, a plain definition instead of a shell
  command on the rates page, interval label in `unclear.json`, a footnote on how "stopped for another reason" is
  counted, plain words in the forecast exclusion table, DESIGN.md benchmark scope and CTO line.

### Contract v2.4 and its live demo (8 Dec, 22:42-22:53 Dubai)

The record stays on v2.3; nothing was sent to it. v2.4 (`contracts/gen_for_med_v24.py`) reads each stored record once
per call in `reopen` and `forecast_board`; compares reopen pages without query string or fragment (`url_key`); lets a
decided reopen ruling replace the current verdict only when it rests on new substance (its quote on the new page and
nowhere else in the record, re-checked by every validator in code; or changed registry text); adds `Q_DEFINITION`
(no verdict on a registered definition, case NCT02420821) and `Q_RANGE` (no superiority MET when every quoted 95%
range includes no difference, case NCT02252042); and caps forecasts at 50 per account. Tests: on v2.4 356 pass plus the
audit's two probes as strict expected failures (they must fail on v2.4, and do); on v2.3 316 pass (the probes pass
there). Mutation testing: 55 of 55 killed on v2.4 (`eval/mutation-v2.4.json`, run in the background with a resumable
log). Applied to the record, the two new checks would have left 4 of 649 verdicts undecided (`eval/v24-would-change.json`).

Demo on its own throwaway contract `0xD68512bA12d375fc67e8d6350CBCd93AF1de73dA` (`examples/demo-v24.json`):
- 22:42 deploy `0x2b26f210d98bba78a6683b2024d65f6855d775fdb4c011bf498d4c278bd7eb46`.
- 22:43 submit of VISION (NCT03511664), NCT02252042 and NCT02420821: no answer from the leader's AI for all three
  (`0x5b1b3f2834b9f6aadea6b9dfe6cdc2b086146573ee58b013e90badc27c0e5802`), nothing written; sent again at 22:48
  (`0x9deb652f910afc2b261cc3570492d35988ef486bb0b0b1d73e183a0fa42bbab1`): VISION MET (registry p-value), NCT02252042
  UNCLEAR by the new `Q_RANGE` check, NCT02420821 MIXED (3 agree, 1 disagree, 1 idle).
- 22:50 genuine reopen of VISION from a fresh account with NCBI's BioC text of its NEJM 2021 paper (PubMed 34161051),
  not in the evidence the record read: refused ("the page did not load or does not name"), most likely a failed fetch
  on the leader (`0xa8e8de43005530da771874f5f02749c1d54d534f81f335f32f1e03c74bb35d26`). Sent again at 22:52
  (`0x891833489651dbadb0232c91b28535c37a569ff5d1b74ea09260ba39f5bdd21e`): MET resting on the paper's sentence
  (`X.extra`, `new_source: true`), now current; 3 agree, 2 disagree.
- 22:53 query-string trick from another fresh account, the same page with `?v=1`
  (`0x5e76203496cf4a99e8bb046584065a7da6b70a20f00bf3f185233aa855722b36`): refused, "this page was already used for
  this trial (anything after ? or # is ignored)".
- Before the demo, a throwaway probe contract (`examples/probe-reopen-pages.json`) showed that PubMed article pages
  answer GenVM with a robot check (HTTP 203), so they cannot serve as reopen pages; NCBI's BioC text service works.

## Wednesday 9 Dec: third independent audit (4fc4c87, 15:25 Dubai)

Verdict READY AFTER SMALL FIXES: every headline number, both test suites, the mutation logs and the on-chain demo
reproduced. Fixed in text and data (the record and its contract are unchanged):
- **Non-cancer trials.** The registry's "neoplasms" search (step 1 of the frozen rule) reaches beyond cancer: 86 of the
  886 are not cancer trials (53 not tumour conditions, 33 benign or pre-cancerous growths), picked by a fixed word rule
  (`tools/noncancer.py`, `data/selection/non-cancer-v1.csv`). They stay in the record and now have their own row in the
  disease table; their cards say so; they are no longer among the home-page samples. Met-rate without them: 241/560 =
  43% (all trials 284/611 = 46%); cancer trials alone, without ALS: 233/521 = 45%. The forecast base rates (no PFS, OS or
  disease-free main goal among them) and the Del Paggio matched group (0 of 168) are unchanged.
- **KEYNOTE-040 (NCT02252042)** is now named as a known wrong "met" (sponsor: did not meet its primary endpoint, HR 0.82,
  95% CI 0.67-1.01, one-sided p = 0.03; Merck release of 24 July 2017 and OncLive, both checked). It is in neither
  reference set, so the accuracy numbers are unchanged. v2.4's range check left it undecided live.
- **v2.4 wording** softened: it makes re-asking harder but does not end it (the same paper at another address, or a
  page restating the registry in other words, still counts as new).
- **Human check** split into a blind file (55 held-out trials in a seeded random order, trial and registry link only)
  and a reveal file opened only afterwards; return route by GitHub issue.
- **Paired comparison** on the 55 held-out trials: validators right and rule wrong 18 times, the reverse 3 times (all
  3 left undecided by the validators); exact McNemar p = 0.0015 (`tools/accuracy.py`). The assumption behind the 55%
  estimate is stated.

### Contract v2.4.1 and its live demo (9 Dec, 15:42-15:50 Dubai)

The record stays on v2.3; nothing was sent to it. v2.4.1 (`contracts/gen_for_med_v241.py`): dot segments and a
paper's known addresses in `url_key`; no replacement when a reopen quote repeats words already used for the trial;
`Q_DEFINITION` on the results header; `Q_RANGE` on more paper wordings, on STOPPED_EFFICACY and on every primary
result's first analysis; no MET or MIXED on an analysis that calls itself nominal; at most 10 reopens per trial; a
context window around a paper quote.
- 15:42 first deployment `0x4650Cbe31E29596F52931baCc4F2292dC849B277` (`0x1885046544eea080a60dfdbc586d29169900c6a026a2dd74bcd1dc50db2b1ea9`);
  15:43 submit (`0x9d2f5ffec23f86b277b8493dfd27cd0096c9ef4d1a17037d5a2187f61560f40d`) recorded KEYNOTE-040 as **MET**
  on its second primary result ("Updated Final OS", p-value 0.01605, marked "Nominal p-value Nominal HR" by the
  registry; 3 agree, 2 disagree). The code was tightened (nominal-analysis and all-primaries rules) and redeployed.
- 15:46 deploy `0x3dEe32102D8ee41DF872D92f6fFa0C2eB7e0bAC5` (`0x8a457859da52bfa5dd0883018a2177d4897bc24fc7db0037e282dc9ab5245bc9`).
- 15:47 submit `0x9216813f8d2dd83058c946f0a87e3a983120c453fea1b1fea305b613bd01e095`: VISION MET; KEYNOTE-040 UNCLEAR
  (`Q_SECONDARY`, the nominal analysis); NCT02420821 MIXED.
- 15:48 genuine reopen of VISION with its NEJM 2021 paper (BioC text): MET on the paper's conclusion sentence, now
  current (`0xbc31c32c0cd56f9d176da2ee7a04d964b433109f6f02fc36b47ab0c1df24057b`; 3 agree, 1 disagree, 1 idle).
- Tests: v2.4.1 407 pass, 2 strict expected failures (the second audit's probes), 2 skipped; v2.4 357 pass; v2.3 316
  pass. Mutation testing: 75 of 75 killed on v2.4.1 (`eval/mutation-v2.4.1.json`).
- 15:49-15:50 refused, each from a fresh account: `?v=1` (`0xbd82df69b013e13fc19a22351b94ca27c99415aa85b74f9325d4e624b15d745d`),
  `x/../` dot segment (`0xf7cd277e9f6757dbdf8b787f59434b4832de1abc7a4ed0102bba2bd5bebdc290`), the same paper as BioC XML
  (`0x89bc8f951cb4b0d58de7c63dd80d866d77f04d90443427f99dd6705845fe6597`).

## Estimate for the 1,000 (100 batches of 10, written before the run)

- Time per batch of 10 on Studio: 32 to 326 s over 8 runs (median about 120 s). One contract runs its transactions one at a time:
  about 4 hours serial (2 to 9), or about 1 to 2.5 hours on 4 contracts in parallel, plus about 20% resends.
- GEN: Studio charges the fee estimate, 0.1 test GEN per transaction (faucet-funded, free): about 10 to 12 GEN for 100
  batches plus resends. Bradbury was not used: no funded Bradbury key is on disk. A Bradbury showcase needs a funded
  testnet account set up by the project owner (key kept off chat).

## Next

1. A person (not necessarily a clinician) checks the held-out verdicts blind (`eval/heldout/HUMAN-CHECK-HOWTO.md`),
   then a clinician spot-check of 20 reference labels.
2. Put the site address in the portal.
3. Bradbury: deploy the same contract there if a funded testnet key becomes available.
4. Medium article, X post, video and thumbnail.
