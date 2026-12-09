# How often the validators agree with an independent AI reference

One contract, one version for every trial: `0xEa6ACaB6d5d60d9629e4124fD1De3363809e3F2E` (gen-for-med v2.3 (rulebook v2, 7 Dec 2026)). Reference labels were made by AI agents (two blind passes and an adjudicator per set), not by clinicians; on the held-out set both passes and the adjudicator were the same model (claude-opus-5-5), so their agreement may be higher than two independent people would reach. Built by `tools/accuracy.py`. Wilson 95% intervals in brackets.

## Held-out set (60; labels never seen when writing rules)

Reference labels: {'MET': 15, 'NOT_MET': 22, 'UNCLEAR': 5, 'MIXED': 6, 'STOPPED_FUTILITY': 5, 'STOPPED_OTHER': 5, 'STOPPED_SAFETY': 1, 'STOPPED_EFFICACY': 1}. Not in the record: none.

| measure | validators | plain p < 0.05 rule |
|---|---|---|
| **met vs not met, end to end** (decided reference labels; no answer counts as wrong) | **36/55 = 66% (52-77)** | **21/55 = 38% (26-51)** |
| met vs not met, when it answers | 36/36 = 100% (90-100) | 21/30 = 70% (52-83) |
| gives an answer at all | 37/60 = 62% (49-73) | 30/60 = 50% (38-62) |
| reference-MET trials called met (found) | 9/16 = 56% (33-77) | 6/16 = 38% (18-61) |
| reference-MET trials called not met (wrong) | 0/16 = 0% (0-19) | 2/16 = 12% (4-36) |
| reference-MET trials with no answer | 7/16 = 44% (23-67) | 8/16 = 50% (28-72) |
| reference not-met trials called met (wrong) | 0/39 = 0% (0-9) | 7/39 = 18% (9-33) |
| reference not-met trials with no answer | 12/39 = 31% (19-46) | 17/39 = 44% (29-59) |
| trials that missed their goal called met (of those it answered: validators 27, plain 22) | 0/34 = 0% (0-10) | 7/34 = 21% (10-37) |
| exact verdict (8 kinds), end to end | 36/60 = 60% (47-71) | 22/60 = 37% (26-49) |
| exact verdict, when it answers | 32/37 = 86% (72-94) | 17/30 = 57% (39-73) |

Paired, on the same 55 trials: validators right and plain rule wrong 18 times, the reverse 3 times (exact McNemar p = 0.0015).

Design agreement (validators, when answering): 36/37 = 97% (86-100). Why the validators said nothing: {'M_UNCLEAR': 12, 'Q_NOT_PRIMARY': 4, 'S_SCHEMA': 2, 'Q_SECONDARY': 1, 'Q_NOT_ON_PAGE': 3}.

| nct | reference | validators | reason code | plain rule (p) |
|---|---|---|---|---|
| NCT01073865 | MET | MET |  | VOID () |
| NCT00796445 | NOT_MET | STOPPED_FUTILITY |  | NOT_MET (0.8566) |
| NCT03682224 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT04024462 | MET | MET |  | VOID () |
| NCT01763645 | MET | UNCLEAR | Q_NOT_PRIMARY | VOID () |
| NCT00600340 | MET | UNCLEAR | Q_NOT_PRIMARY | NOT_MET (0.1983) |
| NCT01165281 | MET | UNCLEAR | S_SCHEMA | NOT_MET (0.786) |
| NCT00078949 | MIXED | UNCLEAR | S_SCHEMA | MET (0.005) |
| NCT01964378 | MET | UNCLEAR | Q_SECONDARY | MET (< 0.0001) |
| NCT02073682 | MET | UNCLEAR | Q_NOT_PRIMARY | MET (0.0056) |
| NCT03447769 | NOT_MET | NOT_MET |  | NOT_MET (0.258) |
| NCT04931862 | STOPPED_FUTILITY | UNCLEAR | M_UNCLEAR | VOID () |
| NCT00626548 | STOPPED_FUTILITY | STOPPED_FUTILITY |  | VOID () |
| NCT01077518 | NOT_MET | NOT_MET |  | NOT_MET (0.1390) |
| NCT01798485 | STOPPED_FUTILITY | STOPPED_FUTILITY |  | NOT_MET (0.3293) |
| NCT04163900 | STOPPED_FUTILITY | STOPPED_FUTILITY |  | VOID () |
| NCT04551066 | STOPPED_FUTILITY | NOT_MET |  | NOT_MET (0.4224) |
| NCT01077154 | NOT_MET | NOT_MET |  | NOT_MET (0.70) |
| NCT05128773 | STOPPED_OTHER | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01339910 | STOPPED_SAFETY | NOT_MET |  | NOT_MET (0.07) |
| NCT01901302 | STOPPED_OTHER | UNCLEAR | M_UNCLEAR | VOID () |
| NCT02807181 | STOPPED_OTHER | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01439347 | STOPPED_OTHER | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01023308 | MET | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01096368 | NOT_MET | NOT_MET |  | NOT_MET (0.229) |
| NCT03635983 | NOT_MET | NOT_MET |  | MET (0.0311) |
| NCT01193244 | MIXED | MIXED |  | MET (<0.00001) |
| NCT01854294 | UNCLEAR | NO_EVIDENCE |  | VOID () |
| NCT03875092 | UNCLEAR | MET |  | VOID () |
| NCT00718549 | MET | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01160211 | MET | MET |  | MET (0.0063) |
| NCT01905657 | MIXED | UNCLEAR | Q_NOT_ON_PAGE | MET (0.00024) |
| NCT00151242 | NOT_MET | NOT_MET |  | VOID () |
| NCT02055781 | MIXED | MIXED |  | MET (0.0011) |
| NCT02741570 | NOT_MET | NOT_MET |  | MET (0.0469) |
| NCT02256436 | MIXED | MIXED |  | NOT_MET (0.41648) |
| NCT01387269 | MIXED | MIXED |  | MET (< 0.0001) |
| NCT02726581 | NOT_MET | NOT_MET |  | VOID () |
| NCT00103506 | STOPPED_EFFICACY | MET |  | VOID () |
| NCT00952588 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT04924062 | NOT_MET | NOT_MET |  | VOID () |
| NCT00617981 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01718873 | NOT_MET | NOT_MET |  | VOID () |
| NCT03039673 | NOT_MET | NOT_MET |  | VOID () |
| NCT00640471 | NOT_MET | NOT_MET |  | VOID () |
| NCT00284258 | MET | MET |  | VOID () |
| NCT00676507 | NOT_MET | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01480869 | MET | MET |  | VOID () |
| NCT01709149 | NOT_MET | NOT_MET |  | NOT_MET (0.1140) |
| NCT00035815 | NOT_MET | NOT_MET |  | NOT_MET (0.529) |
| NCT05053035 | STOPPED_OTHER | UNCLEAR | M_UNCLEAR | VOID () |
| NCT02496767 | NOT_MET | NOT_MET |  | NOT_MET (0.3782) |
| NCT00330681 | NOT_MET | UNCLEAR | Q_NOT_ON_PAGE | VOID () |
| NCT02623699 | NOT_MET | UNCLEAR | Q_NOT_ON_PAGE | VOID () |
| NCT03285490 | MET | MET |  | MET (<0.0001) |
| NCT01007942 | MET | MET |  | MET (0.0067) |
| NCT01345682 | MET | MET |  | MET (0.0257) |
| NCT01000025 | NOT_MET | NOT_MET |  | NOT_MET (0.506) |
| NCT02545075 | NOT_MET | NOT_MET |  | NOT_MET (0.5059) |
| NCT00820248 | NOT_MET | UNCLEAR | Q_NOT_PRIMARY | NOT_MET (0.83) |

## Development set (60, used to tune the rules)

Reference labels: {'NOT_MET': 12, 'MIXED': 3, 'MET': 15, 'STOPPED_FUTILITY': 8, 'STOPPED_OTHER': 8, 'STOPPED_SAFETY': 2, 'UNCLEAR': 10, 'STOPPED_EFFICACY': 2}. Not in the record: none.

| measure | validators | plain p < 0.05 rule |
|---|---|---|
| **met vs not met, end to end** (decided reference labels; no answer counts as wrong) | **31/50 = 62% (48-74)** | **18/50 = 36% (24-50)** |
| met vs not met, when it answers | 31/32 = 97% (84-99) | 18/22 = 82% (62-93) |
| gives an answer at all | 32/60 = 53% (41-65) | 25/60 = 42% (30-54) |
| reference-MET trials called met (found) | 9/17 = 53% (31-74) | 7/17 = 41% (22-64) |
| reference-MET trials called not met (wrong) | 1/17 = 6% (1-27) | 0/17 = 0% (0-18) |
| reference-MET trials with no answer | 7/17 = 41% (22-64) | 10/17 = 59% (36-78) |
| reference not-met trials called met (wrong) | 0/33 = 0% (0-10) | 4/33 = 12% (5-27) |
| reference not-met trials with no answer | 11/33 = 33% (20-50) | 18/33 = 55% (38-70) |
| trials that missed their goal called met (of those it answered: validators 18, plain 15) | 0/25 = 0% (0-13) | 4/25 = 16% (6-35) |
| exact verdict (8 kinds), end to end | 40/60 = 67% (54-77) | 18/60 = 30% (20-42) |
| exact verdict, when it answers | 30/32 = 94% (80-98) | 11/25 = 44% (27-63) |

Paired, on the same 50 trials: validators right and plain rule wrong 20 times, the reverse 7 times (exact McNemar p = 0.0192).

Design agreement (validators, when answering): 32/32 = 100% (89-100). Why the validators said nothing: {'Q_NOT_PRIMARY': 3, 'M_UNCLEAR': 17, 'Q_STOP_REASON': 3, 'Q_NOT_ON_PAGE': 3, 'Q_SECONDARY': 1, 'S_SCHEMA': 1}.

| nct | reference | validators | reason code | plain rule (p) |
|---|---|---|---|---|
| NCT01644890 | NOT_MET | NOT_MET |  | VOID () |
| NCT02494583 | MIXED | MIXED |  | MET (0.03918) |
| NCT02342275 | MET | UNCLEAR | Q_NOT_PRIMARY | MET (<0.05) |
| NCT01419665 | MET | MET |  | VOID () |
| NCT01241591 | MIXED | MIXED |  | VOID () |
| NCT00976456 | NOT_MET | NOT_MET |  | NOT_MET (0.0583) |
| NCT01761266 | MET | UNCLEAR | M_UNCLEAR | VOID () |
| NCT03556358 | MET | MET |  | VOID () |
| NCT01302834 | NOT_MET | NOT_MET |  | VOID () |
| NCT04633564 | MET | MET |  | VOID () |
| NCT03151408 | STOPPED_FUTILITY | UNCLEAR | Q_STOP_REASON | NOT_MET (0.8275) |
| NCT02119663 | STOPPED_OTHER | UNCLEAR | Q_STOP_REASON | VOID () |
| NCT02641639 | STOPPED_FUTILITY | STOPPED_FUTILITY |  | VOID () |
| NCT05493501 | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT01767857 | STOPPED_FUTILITY | STOPPED_FUTILITY |  | NOT_MET (0.613) |
| NCT03498716 | STOPPED_FUTILITY | STOPPED_FUTILITY |  | NOT_MET (0.3846) |
| NCT00500240 | STOPPED_FUTILITY | STOPPED_FUTILITY |  | VOID () |
| NCT04251533 | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT01006252 | STOPPED_SAFETY | STOPPED_SAFETY |  | NOT_MET (0.121) |
| NCT01117051 | NOT_MET | NOT_MET |  | NOT_MET (0.305) |
| NCT01402908 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01410565 | STOPPED_OTHER | UNCLEAR | M_UNCLEAR | VOID () |
| NCT04237584 | STOPPED_OTHER | UNCLEAR | M_UNCLEAR | VOID () |
| NCT04969861 | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT02469896 | UNCLEAR | UNCLEAR | M_UNCLEAR | NOT_MET (0.602) |
| NCT01724021 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT03357952 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT04124965 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01419197 | STOPPED_EFFICACY | MIXED |  | MET (<0.0001) |
| NCT03520959 | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT02872116 | MET | UNCLEAR | Q_NOT_ON_PAGE | MET (<0.0001) |
| NCT04428333 | UNCLEAR | UNCLEAR | M_UNCLEAR | NOT_MET (0.740) |
| NCT00689936 | MET | UNCLEAR | Q_NOT_ON_PAGE | MET (0.00006) |
| NCT03829332 | STOPPED_FUTILITY | UNCLEAR | Q_STOP_REASON | MET (0.00624) |
| NCT00983983 | UNCLEAR | UNCLEAR | M_UNCLEAR | NOT_MET (0.06) |
| NCT01482962 | STOPPED_FUTILITY | STOPPED_FUTILITY |  | MET (0.038) |
| NCT01387282 | MIXED | MIXED |  | MET (< 0.0001) |
| NCT00171314 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT02383966 | MET | MET |  | VOID () |
| NCT01732913 | STOPPED_SAFETY | UNCLEAR | M_UNCLEAR | VOID () |
| NCT03102606 | MET | MET |  | VOID () |
| NCT03361865 | STOPPED_OTHER | UNCLEAR | M_UNCLEAR | VOID () |
| NCT02085408 | NOT_MET | NOT_MET |  | VOID () |
| NCT00064116 | MET | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01107639 | NOT_MET | NOT_MET |  | VOID () |
| NCT02672527 | MET | UNCLEAR | Q_SECONDARY | VOID () |
| NCT01688479 | NOT_MET | UNCLEAR | Q_NOT_PRIMARY | VOID () |
| NCT00538239 | MET | MET |  | VOID () |
| NCT03505021 | NOT_MET | NOT_MET |  | NOT_MET (0.8253) |
| NCT04098406 | NOT_MET | NOT_MET |  | NOT_MET (0.4304) |
| NCT01257581 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01492686 | MET | UNCLEAR | Q_NOT_PRIMARY | VOID () |
| NCT04055623 | NOT_MET | UNCLEAR | M_UNCLEAR | VOID () |
| NCT00647296 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01610284 | MET | MET |  | MET (<0.001) |
| NCT01103323 | STOPPED_EFFICACY | MET |  | MET (0.005178) |
| NCT02105636 | MET | MET |  | MET (0.0101) |
| NCT03414983 | NOT_MET | NOT_MET |  | NOT_MET (0.3022) |
| NCT02752035 | STOPPED_FUTILITY | UNCLEAR | Q_NOT_ON_PAGE | NOT_MET (0.523) |
| NCT03768414 | NOT_MET | UNCLEAR | S_SCHEMA | NOT_MET (0.41) |

## Run-to-run stability (development 60)

v2.2 vs v2.3: 49 of 60 identical; changed: NCT00689936, NCT00976456, NCT01610284, NCT02119663, NCT02383966, NCT02872116, NCT03102606, NCT03151408, NCT03361865, NCT03768414, NCT04969861.
