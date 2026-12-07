# How often the validators agree with an independent AI reference

One contract, one version for every trial: `0xEa6ACaB6d5d60d9629e4124fD1De3363809e3F2E` (gen-for-med v2.3 (rulebook v2, 7 Dec 2026)). Reference labels were made by AI agents (two blind passes and an adjudicator per set), not by clinicians; on the held-out set both passes and the adjudicator were the same model (claude-opus-5-5), so their agreement may be higher than two independent people would reach. Built by `tools/accuracy.py`. Wilson 95% intervals in brackets.

## Held-out set (60, never used to tune the rules)

Reference labels: {'MET': 15, 'NOT_MET': 22, 'UNCLEAR': 5, 'MIXED': 6, 'STOPPED_FUTILITY': 5, 'STOPPED_OTHER': 5, 'STOPPED_SAFETY': 1, 'STOPPED_EFFICACY': 1}. Not in the record: ['NCT01073865', 'NCT00796445', 'NCT03682224', 'NCT04024462', 'NCT01763645', 'NCT00600340', 'NCT01165281', 'NCT00078949', 'NCT01964378', 'NCT02073682', 'NCT03447769', 'NCT04931862', 'NCT00626548', 'NCT01077518', 'NCT01798485', 'NCT04163900', 'NCT04551066', 'NCT01077154', 'NCT05128773', 'NCT01339910', 'NCT01901302', 'NCT02807181', 'NCT01439347', 'NCT01023308', 'NCT01096368', 'NCT03635983', 'NCT01193244', 'NCT01854294', 'NCT03875092', 'NCT00718549', 'NCT01160211', 'NCT01905657', 'NCT00151242', 'NCT02055781', 'NCT02741570', 'NCT02256436', 'NCT01387269', 'NCT02726581', 'NCT00103506', 'NCT00952588', 'NCT04924062', 'NCT00617981', 'NCT01718873', 'NCT03039673', 'NCT00640471', 'NCT00284258', 'NCT00676507', 'NCT01480869', 'NCT01709149', 'NCT00035815', 'NCT05053035', 'NCT02496767', 'NCT00330681', 'NCT02623699', 'NCT03285490', 'NCT01007942', 'NCT01345682', 'NCT01000025', 'NCT02545075', 'NCT00820248'].

| measure | validators | plain p < 0.05 rule |
|---|---|---|
| **met vs not met, end to end** (decided reference labels; no answer counts as wrong) | **0/55 = 0% (0-6)** | **21/55 = 38% (26-51)** |
| met vs not met, when it answers | n/a | 21/30 = 70% (52-83) |
| gives an answer at all | 0/60 = 0% (0-6) | 30/60 = 50% (38-62) |
| reference-MET trials called met (found) | 0/16 = 0% (0-19) | 6/16 = 38% (18-61) |
| reference-MET trials called not met (wrong) | 0/16 = 0% (0-19) | 2/16 = 12% (4-36) |
| reference-MET trials with no answer | 16/16 = 100% (81-100) | 8/16 = 50% (28-72) |
| reference not-met trials called met (wrong) | 0/39 = 0% (0-9) | 7/39 = 18% (9-33) |
| reference not-met trials with no answer | 39/39 = 100% (91-100) | 17/39 = 44% (29-59) |
| trials that missed their goal called met (of those it answered: validators 0, plain 22) | 0/34 = 0% (0-10) | 7/34 = 21% (10-37) |
| exact verdict (8 kinds), end to end | 5/60 = 8% (4-18) | 22/60 = 37% (26-49) |
| exact verdict, when it answers | n/a | 17/30 = 57% (39-73) |

Design agreement (validators, when answering): n/a. Why the validators said nothing: {}.

| nct | reference | validators | reason code | plain rule (p) |
|---|---|---|---|---|
| NCT01073865 | MET | MISSING |  | VOID () |
| NCT00796445 | NOT_MET | MISSING |  | NOT_MET (0.8566) |
| NCT03682224 | UNCLEAR | MISSING |  | VOID () |
| NCT04024462 | MET | MISSING |  | VOID () |
| NCT01763645 | MET | MISSING |  | VOID () |
| NCT00600340 | MET | MISSING |  | NOT_MET (0.1983) |
| NCT01165281 | MET | MISSING |  | NOT_MET (0.786) |
| NCT00078949 | MIXED | MISSING |  | MET (0.005) |
| NCT01964378 | MET | MISSING |  | MET (< 0.0001) |
| NCT02073682 | MET | MISSING |  | MET (0.0056) |
| NCT03447769 | NOT_MET | MISSING |  | NOT_MET (0.258) |
| NCT04931862 | STOPPED_FUTILITY | MISSING |  | VOID () |
| NCT00626548 | STOPPED_FUTILITY | MISSING |  | VOID () |
| NCT01077518 | NOT_MET | MISSING |  | NOT_MET (0.1390) |
| NCT01798485 | STOPPED_FUTILITY | MISSING |  | NOT_MET (0.3293) |
| NCT04163900 | STOPPED_FUTILITY | MISSING |  | VOID () |
| NCT04551066 | STOPPED_FUTILITY | MISSING |  | NOT_MET (0.4224) |
| NCT01077154 | NOT_MET | MISSING |  | NOT_MET (0.70) |
| NCT05128773 | STOPPED_OTHER | MISSING |  | VOID () |
| NCT01339910 | STOPPED_SAFETY | MISSING |  | NOT_MET (0.07) |
| NCT01901302 | STOPPED_OTHER | MISSING |  | VOID () |
| NCT02807181 | STOPPED_OTHER | MISSING |  | VOID () |
| NCT01439347 | STOPPED_OTHER | MISSING |  | VOID () |
| NCT01023308 | MET | MISSING |  | VOID () |
| NCT01096368 | NOT_MET | MISSING |  | NOT_MET (0.229) |
| NCT03635983 | NOT_MET | MISSING |  | MET (0.0311) |
| NCT01193244 | MIXED | MISSING |  | MET (<0.00001) |
| NCT01854294 | UNCLEAR | MISSING |  | VOID () |
| NCT03875092 | UNCLEAR | MISSING |  | VOID () |
| NCT00718549 | MET | MISSING |  | VOID () |
| NCT01160211 | MET | MISSING |  | MET (0.0063) |
| NCT01905657 | MIXED | MISSING |  | MET (0.00024) |
| NCT00151242 | NOT_MET | MISSING |  | VOID () |
| NCT02055781 | MIXED | MISSING |  | MET (0.0011) |
| NCT02741570 | NOT_MET | MISSING |  | MET (0.0469) |
| NCT02256436 | MIXED | MISSING |  | NOT_MET (0.41648) |
| NCT01387269 | MIXED | MISSING |  | MET (< 0.0001) |
| NCT02726581 | NOT_MET | MISSING |  | VOID () |
| NCT00103506 | STOPPED_EFFICACY | MISSING |  | VOID () |
| NCT00952588 | UNCLEAR | MISSING |  | VOID () |
| NCT04924062 | NOT_MET | MISSING |  | VOID () |
| NCT00617981 | UNCLEAR | MISSING |  | VOID () |
| NCT01718873 | NOT_MET | MISSING |  | VOID () |
| NCT03039673 | NOT_MET | MISSING |  | VOID () |
| NCT00640471 | NOT_MET | MISSING |  | VOID () |
| NCT00284258 | MET | MISSING |  | VOID () |
| NCT00676507 | NOT_MET | MISSING |  | VOID () |
| NCT01480869 | MET | MISSING |  | VOID () |
| NCT01709149 | NOT_MET | MISSING |  | NOT_MET (0.1140) |
| NCT00035815 | NOT_MET | MISSING |  | NOT_MET (0.529) |
| NCT05053035 | STOPPED_OTHER | MISSING |  | VOID () |
| NCT02496767 | NOT_MET | MISSING |  | NOT_MET (0.3782) |
| NCT00330681 | NOT_MET | MISSING |  | VOID () |
| NCT02623699 | NOT_MET | MISSING |  | VOID () |
| NCT03285490 | MET | MISSING |  | MET (<0.0001) |
| NCT01007942 | MET | MISSING |  | MET (0.0067) |
| NCT01345682 | MET | MISSING |  | MET (0.0257) |
| NCT01000025 | NOT_MET | MISSING |  | NOT_MET (0.506) |
| NCT02545075 | NOT_MET | MISSING |  | NOT_MET (0.5059) |
| NCT00820248 | NOT_MET | MISSING |  | NOT_MET (0.83) |

## Development set (60, used to tune the rules)

Reference labels: {'NOT_MET': 12, 'MIXED': 3, 'MET': 15, 'STOPPED_FUTILITY': 8, 'STOPPED_OTHER': 8, 'STOPPED_SAFETY': 2, 'UNCLEAR': 10, 'STOPPED_EFFICACY': 2}. Not in the record: ['NCT00976456', 'NCT01767857', 'NCT01117051', 'NCT01410565', 'NCT01419197', 'NCT03520959', 'NCT00647296', 'NCT03414983'].

| measure | validators | plain p < 0.05 rule |
|---|---|---|
| **met vs not met, end to end** (decided reference labels; no answer counts as wrong) | **26/50 = 52% (38-65)** | **18/50 = 36% (24-50)** |
| met vs not met, when it answers | 26/26 = 100% (87-100) | 18/22 = 82% (62-93) |
| gives an answer at all | 26/60 = 43% (32-56) | 25/60 = 42% (30-54) |
| reference-MET trials called met (found) | 9/17 = 53% (31-74) | 7/17 = 41% (22-64) |
| reference-MET trials called not met (wrong) | 0/17 = 0% (0-18) | 0/17 = 0% (0-18) |
| reference-MET trials with no answer | 8/17 = 47% (26-69) | 10/17 = 59% (36-78) |
| reference not-met trials called met (wrong) | 0/33 = 0% (0-10) | 4/33 = 12% (5-27) |
| reference not-met trials with no answer | 16/33 = 48% (32-65) | 18/33 = 55% (38-70) |
| trials that missed their goal called met (of those it answered: validators 14, plain 15) | 0/25 = 0% (0-13) | 4/25 = 16% (6-35) |
| exact verdict (8 kinds), end to end | 35/60 = 58% (46-70) | 18/60 = 30% (20-42) |
| exact verdict, when it answers | 25/26 = 96% (81-99) | 11/25 = 44% (27-63) |

Design agreement (validators, when answering): 26/26 = 100% (87-100). Why the validators said nothing: {'Q_NOT_PRIMARY': 3, 'M_UNCLEAR': 15, 'Q_STOP_REASON': 3, 'Q_NOT_ON_PAGE': 3, 'Q_SECONDARY': 1, 'S_SCHEMA': 1}.

| nct | reference | validators | reason code | plain rule (p) |
|---|---|---|---|---|
| NCT01644890 | NOT_MET | NOT_MET |  | VOID () |
| NCT02494583 | MIXED | MIXED |  | MET (0.03918) |
| NCT02342275 | MET | UNCLEAR | Q_NOT_PRIMARY | MET (<0.05) |
| NCT01419665 | MET | MET |  | VOID () |
| NCT01241591 | MIXED | MIXED |  | VOID () |
| NCT00976456 | NOT_MET | MISSING |  | NOT_MET (0.0583) |
| NCT01761266 | MET | UNCLEAR | M_UNCLEAR | VOID () |
| NCT03556358 | MET | MET |  | VOID () |
| NCT01302834 | NOT_MET | NOT_MET |  | VOID () |
| NCT04633564 | MET | MET |  | VOID () |
| NCT03151408 | STOPPED_FUTILITY | UNCLEAR | Q_STOP_REASON | NOT_MET (0.8275) |
| NCT02119663 | STOPPED_OTHER | UNCLEAR | Q_STOP_REASON | VOID () |
| NCT02641639 | STOPPED_FUTILITY | STOPPED_FUTILITY |  | VOID () |
| NCT05493501 | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT01767857 | STOPPED_FUTILITY | MISSING |  | NOT_MET (0.613) |
| NCT03498716 | STOPPED_FUTILITY | STOPPED_FUTILITY |  | NOT_MET (0.3846) |
| NCT00500240 | STOPPED_FUTILITY | STOPPED_FUTILITY |  | VOID () |
| NCT04251533 | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT01006252 | STOPPED_SAFETY | STOPPED_SAFETY |  | NOT_MET (0.121) |
| NCT01117051 | NOT_MET | MISSING |  | NOT_MET (0.305) |
| NCT01402908 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01410565 | STOPPED_OTHER | MISSING |  | VOID () |
| NCT04237584 | STOPPED_OTHER | UNCLEAR | M_UNCLEAR | VOID () |
| NCT04969861 | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT02469896 | UNCLEAR | UNCLEAR | M_UNCLEAR | NOT_MET (0.602) |
| NCT01724021 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT03357952 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT04124965 | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01419197 | STOPPED_EFFICACY | MISSING |  | MET (<0.0001) |
| NCT03520959 | STOPPED_OTHER | MISSING |  | VOID () |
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
| NCT00647296 | UNCLEAR | MISSING |  | VOID () |
| NCT01610284 | MET | MET |  | MET (<0.001) |
| NCT01103323 | STOPPED_EFFICACY | MET |  | MET (0.005178) |
| NCT02105636 | MET | MET |  | MET (0.0101) |
| NCT03414983 | NOT_MET | MISSING |  | NOT_MET (0.3022) |
| NCT02752035 | STOPPED_FUTILITY | UNCLEAR | Q_NOT_ON_PAGE | NOT_MET (0.523) |
| NCT03768414 | NOT_MET | UNCLEAR | S_SCHEMA | NOT_MET (0.41) |

## Run-to-run stability (development 60)

v2.2 vs v2.3: 42 of 60 identical; changed: NCT00647296, NCT00689936, NCT00976456, NCT01117051, NCT01410565, NCT01419197, NCT01610284, NCT01767857, NCT02119663, NCT02383966, NCT02872116, NCT03102606, NCT03151408, NCT03361865, NCT03414983, NCT03520959, NCT03768414, NCT04969861.
