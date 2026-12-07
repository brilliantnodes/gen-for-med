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

## Estimate for the 1,000 (100 batches of 10, written before the run)

- Time per batch of 10 on Studio: 32 to 326 s over 8 runs (median about 120 s). One contract runs its transactions one at a time:
  about 4 hours serial (2 to 9), or about 1 to 2.5 hours on 4 contracts in parallel, plus about 20% resends.
- GEN: Studio charges the fee estimate, 0.1 test GEN per transaction (faucet-funded, free): about 10 to 12 GEN for 100
  batches plus resends. Bradbury was not used: no funded Bradbury key is on disk. A Bradbury showcase needs a funded
  testnet account set up by the project owner (key kept off chat).

## Next

1. Freeze the prompt and contract (v1) and deploy one production contract per 25 batches; run the 1,000.
2. Blind labelling of the 60 hand-check trials (two passes, kappa), then the accuracy tables.
3. Forecast board: 15-20 ongoing trials that finished enrolling, with met-rate base rates (Del Paggio).
4. Enable GitHub Pages on `docs/` (project owner), Medium article, X post, video and thumbnail.
