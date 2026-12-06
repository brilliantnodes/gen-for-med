# Accuracy against the hand-checked set (v1)

Run `full-v2,full-v2s5`, contract code sha256 `b4cf9f32fc8b55da` (version v2, rulebook v2). Hand labels frozen in commit 4b4c47b before this comparison. 60 trials drawn to over-sample hard cases, so these numbers are for hard cases, not for an average trial. We are not clinicians.

Not yet judged in the run: 40 trials (NCT01644890, NCT02494583, NCT02342275, NCT01419665, NCT01241591, NCT00976456, NCT01761266, NCT03556358, NCT01302834, NCT04633564, NCT03498716, NCT00500240, NCT04251533, NCT01006252, NCT01117051, NCT01402908, NCT01410565, NCT04237584, NCT04969861, NCT02469896, NCT01724021, NCT03357952, NCT04124965, NCT01419197, NCT03520959, NCT03102606, NCT03361865, NCT02085408, NCT00064116, NCT01107639, NCT02672527, NCT01688479, NCT00538239, NCT03505021, NCT04098406, NCT01103323, NCT02105636, NCT03414983, NCT02752035, NCT03768414); numbers below use the judged ones.

| measure | validators | plain p<0.05 rule (same trials) |
|---|---|---|
| coverage (gives a verdict) | 9/20 = 45% (95% CI 26-66) | 10/20 = 50% (95% CI 30-70) |
| exact verdict, when it answers | 8/9 = 89% (95% CI 56-98) | 3/10 = 30% (95% CI 11-60) |
| MET vs not-MET, when it answers | 8/9 = 89% (95% CI 56-98) | 5/8 = 62% (95% CI 31-86) |
| exact over all (abstaining counts wrong unless hand says UNCLEAR) | 13/20 = 65% (95% CI 43-82) | 6/20 = 30% (95% CI 14-52) |
| MET sensitivity, when it answers | 3/4 = 75% (95% CI 30-95) | 3/3 = 100% (95% CI 44-100) |
| MET specificity, when it answers | 5/5 = 100% (95% CI 57-100) | 2/5 = 40% (95% CI 12-77) |
| hand-MET trials it calls met | 3/5 = 60% (95% CI 23-88) | 3/5 = 60% (95% CI 23-88) |
| hand not-MET trials it calls not met | 5/10 = 50% (95% CI 24-76) | 2/10 = 20% (95% CI 6-51) |

Design agreement (validators, when answering): 9/9 = 100% (95% CI 70-100).

The plain rule can only say MET or NOT_MET, so its exact score is capped on trials whose true verdict is MIXED, STOPPED_* or UNCLEAR.

## Per stratum

| stratum | n | validators coverage | validators exact | plain coverage | plain exact |
|---|---|---|---|---|---|
| non_inferiority_or_equivalence | 10 | n/a | n/a | 3/10 = 30% (95% CI 11-60) | 2/3 = 67% (95% CI 21-94) |
| stopped_efficacy_words | 4 | 3/4 = 75% (95% CI 30-95) | 3/3 = 100% (95% CI 44-100) | 1/4 = 25% (95% CI 5-70) | 0/1 = 0% (95% CI 0-79) |
| stopped_futility | 3 | 1/1 = 100% (95% CI 21-100) | 1/1 = 100% (95% CI 21-100) | 2/3 = 67% (95% CI 21-94) | 0/2 = 0% (95% CI 0-66) |
| stopped_safety | 3 | n/a | n/a | 2/3 = 67% (95% CI 21-94) | 1/2 = 50% (95% CI 10-90) |
| stopped_business_or_accrual | 3 | n/a | n/a | 0/3 = 0% (95% CI 0-56) | n/a |
| co_primary_or_multiple_primary | 10 | 2/3 = 67% (95% CI 21-94) | 1/2 = 50% (95% CI 10-90) | 5/10 = 50% (95% CI 24-76) | 2/5 = 40% (95% CI 12-77) |
| primaries_disagree_in_registry | 4 | 1/4 = 25% (95% CI 5-70) | 1/1 = 100% (95% CI 21-100) | 4/4 = 100% (95% CI 51-100) | 0/4 = 0% (95% CI 0-49) |
| results_posted_no_p_value | 6 | 1/3 = 33% (95% CI 6-79) | 1/1 = 100% (95% CI 21-100) | 0/6 = 0% (95% CI 0-39) | n/a |
| paper_only_no_posted_results | 5 | n/a | n/a | 0/5 = 0% (95% CI 0-43) | n/a |
| als | 6 | 0/4 = 0% (95% CI 0-49) | n/a | 2/6 = 33% (95% CI 10-70) | 2/2 = 100% (95% CI 34-100) |
| control_naive_met_single_primary | 3 | 1/1 = 100% (95% CI 21-100) | 1/1 = 100% (95% CI 21-100) | 3/3 = 100% (95% CI 44-100) | 2/3 = 67% (95% CI 21-94) |
| control_naive_not_met_single_primary | 3 | n/a | n/a | 3/3 = 100% (95% CI 44-100) | 2/3 = 67% (95% CI 21-94) |

## Every trial

| nct | stratum | hand | validators | code | plain rule (p) |
|---|---|---|---|---|---|
| NCT01644890 | non_inferiority_or_equivalence | NOT_MET | MISSING |  | VOID () |
| NCT02494583 | non_inferiority_or_equivalence | MIXED | MISSING |  | MET (0.03918) |
| NCT02342275 | non_inferiority_or_equivalence | MET | MISSING |  | MET (<0.05) |
| NCT01419665 | non_inferiority_or_equivalence | MET | MISSING |  | VOID () |
| NCT01241591 | non_inferiority_or_equivalence | MIXED | MISSING |  | VOID () |
| NCT00976456 | non_inferiority_or_equivalence | NOT_MET | MISSING |  | NOT_MET (0.0583) |
| NCT01761266 | non_inferiority_or_equivalence | MET | MISSING |  | VOID () |
| NCT03556358 | non_inferiority_or_equivalence | MET | MISSING |  | VOID () |
| NCT01302834 | non_inferiority_or_equivalence | NOT_MET | MISSING |  | VOID () |
| NCT04633564 | non_inferiority_or_equivalence | MET | MISSING |  | VOID () |
| NCT03151408 | stopped_efficacy_words | STOPPED_FUTILITY | STOPPED_FUTILITY |  | NOT_MET (0.8275) |
| NCT02119663 | stopped_efficacy_words | STOPPED_OTHER | UNCLEAR | Q_STOP_REASON | VOID () |
| NCT02641639 | stopped_efficacy_words | STOPPED_FUTILITY | STOPPED_FUTILITY |  | VOID () |
| NCT05493501 | stopped_efficacy_words | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT01767857 | stopped_futility | STOPPED_FUTILITY | STOPPED_FUTILITY |  | NOT_MET (0.613) |
| NCT03498716 | stopped_futility | STOPPED_FUTILITY | MISSING |  | NOT_MET (0.3846) |
| NCT00500240 | stopped_futility | STOPPED_FUTILITY | MISSING |  | VOID () |
| NCT04251533 | stopped_safety | STOPPED_OTHER | MISSING |  | VOID () |
| NCT01006252 | stopped_safety | STOPPED_SAFETY | MISSING |  | NOT_MET (0.121) |
| NCT01117051 | stopped_safety | NOT_MET | MISSING |  | NOT_MET (0.305) |
| NCT01402908 | stopped_business_or_accrual | UNCLEAR | MISSING |  | VOID () |
| NCT01410565 | stopped_business_or_accrual | STOPPED_OTHER | MISSING |  | VOID () |
| NCT04237584 | stopped_business_or_accrual | STOPPED_OTHER | MISSING |  | VOID () |
| NCT04969861 | co_primary_or_multiple_primary | STOPPED_OTHER | MISSING |  | VOID () |
| NCT02469896 | co_primary_or_multiple_primary | UNCLEAR | MISSING |  | NOT_MET (0.602) |
| NCT01724021 | co_primary_or_multiple_primary | UNCLEAR | MISSING |  | VOID () |
| NCT03357952 | co_primary_or_multiple_primary | UNCLEAR | MISSING |  | VOID () |
| NCT04124965 | co_primary_or_multiple_primary | UNCLEAR | MISSING |  | VOID () |
| NCT01419197 | co_primary_or_multiple_primary | STOPPED_EFFICACY | MISSING |  | MET (<0.0001) |
| NCT03520959 | co_primary_or_multiple_primary | STOPPED_OTHER | MISSING |  | VOID () |
| NCT02872116 | co_primary_or_multiple_primary | MET | MET |  | MET (<0.0001) |
| NCT04428333 | co_primary_or_multiple_primary | UNCLEAR | UNCLEAR | M_UNCLEAR | NOT_MET (0.740) |
| NCT00689936 | co_primary_or_multiple_primary | MET | MIXED |  | MET (0.00006) |
| NCT03829332 | primaries_disagree_in_registry | STOPPED_FUTILITY | UNCLEAR | Q_STOP_REASON | MET (0.00624) |
| NCT00983983 | primaries_disagree_in_registry | UNCLEAR | UNCLEAR | M_UNCLEAR | NOT_MET (0.06) |
| NCT01482962 | primaries_disagree_in_registry | STOPPED_FUTILITY | UNCLEAR | Q_STOP_REASON | MET (0.038) |
| NCT01387282 | primaries_disagree_in_registry | MIXED | MIXED |  | MET (< 0.0001) |
| NCT00171314 | results_posted_no_p_value | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT02383966 | results_posted_no_p_value | MET | MET |  | VOID () |
| NCT01732913 | results_posted_no_p_value | STOPPED_SAFETY | UNCLEAR | M_UNCLEAR | VOID () |
| NCT03102606 | results_posted_no_p_value | MET | MISSING |  | VOID () |
| NCT03361865 | results_posted_no_p_value | STOPPED_OTHER | MISSING |  | VOID () |
| NCT02085408 | results_posted_no_p_value | NOT_MET | MISSING |  | VOID () |
| NCT00064116 | paper_only_no_posted_results | MET | MISSING |  | VOID () |
| NCT01107639 | paper_only_no_posted_results | NOT_MET | MISSING |  | VOID () |
| NCT02672527 | paper_only_no_posted_results | MET | MISSING |  | VOID () |
| NCT01688479 | paper_only_no_posted_results | NOT_MET | MISSING |  | VOID () |
| NCT00538239 | paper_only_no_posted_results | MET | MISSING |  | VOID () |
| NCT03505021 | als | NOT_MET | MISSING |  | NOT_MET (0.8253) |
| NCT04098406 | als | NOT_MET | MISSING |  | NOT_MET (0.4304) |
| NCT01257581 | als | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01492686 | als | MET | UNCLEAR | Q_NOT_PRIMARY | VOID () |
| NCT04055623 | als | NOT_MET | UNCLEAR | M_UNCLEAR | VOID () |
| NCT00647296 | als | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01610284 | control_naive_met_single_primary | MET | MET |  | MET (<0.001) |
| NCT01103323 | control_naive_met_single_primary | STOPPED_EFFICACY | MISSING |  | MET (0.005178) |
| NCT02105636 | control_naive_met_single_primary | MET | MISSING |  | MET (0.0101) |
| NCT03414983 | control_naive_not_met_single_primary | NOT_MET | MISSING |  | NOT_MET (0.3022) |
| NCT02752035 | control_naive_not_met_single_primary | STOPPED_FUTILITY | MISSING |  | NOT_MET (0.523) |
| NCT03768414 | control_naive_not_met_single_primary | NOT_MET | MISSING |  | NOT_MET (0.41) |

Confusion (hand -> validators): MET->MET: 3, MET->MISSING: 10, MET->MIXED: 1, MET->UNCLEAR: 1, MIXED->MISSING: 2, MIXED->MIXED: 1, NOT_MET->MISSING: 11, NOT_MET->UNCLEAR: 1, STOPPED_EFFICACY->MISSING: 2, STOPPED_FUTILITY->MISSING: 3, STOPPED_FUTILITY->STOPPED_FUTILITY: 3, STOPPED_FUTILITY->UNCLEAR: 2, STOPPED_OTHER->MISSING: 6, STOPPED_OTHER->STOPPED_OTHER: 1, STOPPED_OTHER->UNCLEAR: 1, STOPPED_SAFETY->MISSING: 1, STOPPED_SAFETY->UNCLEAR: 1, UNCLEAR->MISSING: 5, UNCLEAR->UNCLEAR: 5

Confusion (hand -> plain rule): MET->MET: 5, MET->VOID: 10, MIXED->MET: 2, MIXED->VOID: 1, NOT_MET->NOT_MET: 6, NOT_MET->VOID: 6, STOPPED_EFFICACY->MET: 2, STOPPED_FUTILITY->MET: 2, STOPPED_FUTILITY->NOT_MET: 4, STOPPED_FUTILITY->VOID: 2, STOPPED_OTHER->VOID: 8, STOPPED_SAFETY->NOT_MET: 1, STOPPED_SAFETY->VOID: 1, UNCLEAR->NOT_MET: 3, UNCLEAR->VOID: 7
