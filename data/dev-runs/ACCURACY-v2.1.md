# Development run v2.1: agreement with the AI-labelled development set (archived)

> Archived development result (contract v2.1, spread over many throwaway contracts). Not used on the site. The development set was used to tune the rules, so this flatters the validators. Current numbers: eval/ACCURACY.md.


Run `full-v21`, contract code sha256 `a8004fcdc16b5ddb` (version v2.1, rulebook v2). Reference labels (AI agents, not clinicians) frozen in commit 4b4c47b before this comparison. 60 trials drawn to over-sample hard cases, so these numbers are for hard cases, not for an average trial. We are not clinicians.

| measure | validators | plain p<0.05 rule (same trials) |
|---|---|---|
| coverage (gives a verdict) | 34/60 = 57% (95% CI 44-68) | 25/60 = 42% (95% CI 30-54) |
| exact verdict, when it answers | 32/34 = 94% (95% CI 81-98) | 11/25 = 44% (95% CI 27-63) |
| MET vs not-MET, when it answers | 34/34 = 100% (95% CI 90-100) | 18/22 = 82% (95% CI 62-93) |
| exact over all (abstaining counts wrong unless hand says UNCLEAR) | 42/60 = 70% (95% CI 57-80) | 18/60 = 30% (95% CI 20-42) |
| MET sensitivity, when it answers | 10/10 = 100% (95% CI 72-100) | 7/7 = 100% (95% CI 65-100) |
| MET specificity, when it answers | 24/24 = 100% (95% CI 86-100) | 11/15 = 73% (95% CI 48-89) |
| hand-MET trials it calls met | 10/17 = 59% (95% CI 36-78) | 7/17 = 41% (95% CI 22-64) |
| hand not-MET trials it calls not met | 24/33 = 73% (95% CI 56-85) | 11/33 = 33% (95% CI 20-50) |

Design agreement (validators, when answering): 32/34 = 94% (95% CI 81-98).

The plain rule can only say MET or NOT_MET, so its exact score is capped on trials whose true verdict is MIXED, STOPPED_* or UNCLEAR.

## Per stratum

| stratum | n | validators coverage | validators exact | plain coverage | plain exact |
|---|---|---|---|---|---|
| non_inferiority_or_equivalence | 10 | 7/10 = 70% (95% CI 40-89) | 7/7 = 100% (95% CI 65-100) | 3/10 = 30% (95% CI 11-60) | 2/3 = 67% (95% CI 21-94) |
| stopped_efficacy_words | 4 | 4/4 = 100% (95% CI 51-100) | 4/4 = 100% (95% CI 51-100) | 1/4 = 25% (95% CI 5-70) | 0/1 = 0% (95% CI 0-79) |
| stopped_futility | 3 | 3/3 = 100% (95% CI 44-100) | 3/3 = 100% (95% CI 44-100) | 2/3 = 67% (95% CI 21-94) | 0/2 = 0% (95% CI 0-66) |
| stopped_safety | 3 | 3/3 = 100% (95% CI 44-100) | 2/3 = 67% (95% CI 21-94) | 2/3 = 67% (95% CI 21-94) | 1/2 = 50% (95% CI 10-90) |
| stopped_business_or_accrual | 3 | 0/3 = 0% (95% CI 0-56) | n/a | 0/3 = 0% (95% CI 0-56) | n/a |
| co_primary_or_multiple_primary | 10 | 4/10 = 40% (95% CI 17-69) | 4/4 = 100% (95% CI 51-100) | 5/10 = 50% (95% CI 24-76) | 2/5 = 40% (95% CI 12-77) |
| primaries_disagree_in_registry | 4 | 2/4 = 50% (95% CI 15-85) | 2/2 = 100% (95% CI 34-100) | 4/4 = 100% (95% CI 51-100) | 0/4 = 0% (95% CI 0-49) |
| results_posted_no_p_value | 6 | 4/6 = 67% (95% CI 30-90) | 4/4 = 100% (95% CI 51-100) | 0/6 = 0% (95% CI 0-39) | n/a |
| paper_only_no_posted_results | 5 | 1/5 = 20% (95% CI 4-62) | 1/1 = 100% (95% CI 21-100) | 0/5 = 0% (95% CI 0-43) | n/a |
| als | 6 | 2/6 = 33% (95% CI 10-70) | 2/2 = 100% (95% CI 34-100) | 2/6 = 33% (95% CI 10-70) | 2/2 = 100% (95% CI 34-100) |
| control_naive_met_single_primary | 3 | 3/3 = 100% (95% CI 44-100) | 2/3 = 67% (95% CI 21-94) | 3/3 = 100% (95% CI 44-100) | 2/3 = 67% (95% CI 21-94) |
| control_naive_not_met_single_primary | 3 | 1/3 = 33% (95% CI 6-79) | 1/1 = 100% (95% CI 21-100) | 3/3 = 100% (95% CI 44-100) | 2/3 = 67% (95% CI 21-94) |

## Every trial

| nct | stratum | hand | validators | code | plain rule (p) |
|---|---|---|---|---|---|
| NCT01644890 | non_inferiority_or_equivalence | NOT_MET | NOT_MET |  | VOID () |
| NCT02494583 | non_inferiority_or_equivalence | MIXED | MIXED |  | MET (0.03918) |
| NCT02342275 | non_inferiority_or_equivalence | MET | UNCLEAR | Q_NOT_PRIMARY | MET (<0.05) |
| NCT01419665 | non_inferiority_or_equivalence | MET | MET |  | VOID () |
| NCT01241591 | non_inferiority_or_equivalence | MIXED | MIXED |  | VOID () |
| NCT00976456 | non_inferiority_or_equivalence | NOT_MET | UNCLEAR | M_UNCLEAR | NOT_MET (0.0583) |
| NCT01761266 | non_inferiority_or_equivalence | MET | UNCLEAR | M_UNCLEAR | VOID () |
| NCT03556358 | non_inferiority_or_equivalence | MET | MET |  | VOID () |
| NCT01302834 | non_inferiority_or_equivalence | NOT_MET | NOT_MET |  | VOID () |
| NCT04633564 | non_inferiority_or_equivalence | MET | MET |  | VOID () |
| NCT03151408 | stopped_efficacy_words | STOPPED_FUTILITY | STOPPED_FUTILITY |  | NOT_MET (0.8275) |
| NCT02119663 | stopped_efficacy_words | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT02641639 | stopped_efficacy_words | STOPPED_FUTILITY | STOPPED_FUTILITY |  | VOID () |
| NCT05493501 | stopped_efficacy_words | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT01767857 | stopped_futility | STOPPED_FUTILITY | STOPPED_FUTILITY |  | NOT_MET (0.613) |
| NCT03498716 | stopped_futility | STOPPED_FUTILITY | STOPPED_FUTILITY |  | NOT_MET (0.3846) |
| NCT00500240 | stopped_futility | STOPPED_FUTILITY | STOPPED_FUTILITY |  | VOID () |
| NCT04251533 | stopped_safety | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT01006252 | stopped_safety | STOPPED_SAFETY | STOPPED_SAFETY |  | NOT_MET (0.121) |
| NCT01117051 | stopped_safety | NOT_MET | STOPPED_OTHER |  | NOT_MET (0.305) |
| NCT01402908 | stopped_business_or_accrual | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01410565 | stopped_business_or_accrual | STOPPED_OTHER | UNCLEAR | M_UNCLEAR | VOID () |
| NCT04237584 | stopped_business_or_accrual | STOPPED_OTHER | UNCLEAR | Q_NOT_ON_PAGE | VOID () |
| NCT04969861 | co_primary_or_multiple_primary | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT02469896 | co_primary_or_multiple_primary | UNCLEAR | UNCLEAR | M_UNCLEAR | NOT_MET (0.602) |
| NCT01724021 | co_primary_or_multiple_primary | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT03357952 | co_primary_or_multiple_primary | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT04124965 | co_primary_or_multiple_primary | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01419197 | co_primary_or_multiple_primary | STOPPED_EFFICACY | UNCLEAR | Q_NOT_PRIMARY | MET (<0.0001) |
| NCT03520959 | co_primary_or_multiple_primary | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT02872116 | co_primary_or_multiple_primary | MET | MET |  | MET (<0.0001) |
| NCT04428333 | co_primary_or_multiple_primary | UNCLEAR | UNCLEAR | Q_STOP_REASON | NOT_MET (0.740) |
| NCT00689936 | co_primary_or_multiple_primary | MET | MET |  | MET (0.00006) |
| NCT03829332 | primaries_disagree_in_registry | STOPPED_FUTILITY | UNCLEAR | Q_NOT_PRIMARY | MET (0.00624) |
| NCT00983983 | primaries_disagree_in_registry | UNCLEAR | UNCLEAR | M_UNCLEAR | NOT_MET (0.06) |
| NCT01482962 | primaries_disagree_in_registry | STOPPED_FUTILITY | STOPPED_FUTILITY |  | MET (0.038) |
| NCT01387282 | primaries_disagree_in_registry | MIXED | MIXED |  | MET (< 0.0001) |
| NCT00171314 | results_posted_no_p_value | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT02383966 | results_posted_no_p_value | MET | MET |  | VOID () |
| NCT01732913 | results_posted_no_p_value | STOPPED_SAFETY | UNCLEAR | M_UNCLEAR | VOID () |
| NCT03102606 | results_posted_no_p_value | MET | MET |  | VOID () |
| NCT03361865 | results_posted_no_p_value | STOPPED_OTHER | STOPPED_OTHER |  | VOID () |
| NCT02085408 | results_posted_no_p_value | NOT_MET | NOT_MET |  | VOID () |
| NCT00064116 | paper_only_no_posted_results | MET | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01107639 | paper_only_no_posted_results | NOT_MET | NOT_MET |  | VOID () |
| NCT02672527 | paper_only_no_posted_results | MET | UNCLEAR | Q_NOT_PRIMARY | VOID () |
| NCT01688479 | paper_only_no_posted_results | NOT_MET | UNCLEAR | Q_NOT_PRIMARY | VOID () |
| NCT00538239 | paper_only_no_posted_results | MET | UNCLEAR | Q_NOT_PRIMARY | VOID () |
| NCT03505021 | als | NOT_MET | NOT_MET |  | NOT_MET (0.8253) |
| NCT04098406 | als | NOT_MET | NOT_MET |  | NOT_MET (0.4304) |
| NCT01257581 | als | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01492686 | als | MET | UNCLEAR | Q_NOT_PRIMARY | VOID () |
| NCT04055623 | als | NOT_MET | UNCLEAR | M_UNCLEAR | VOID () |
| NCT00647296 | als | UNCLEAR | UNCLEAR | M_UNCLEAR | VOID () |
| NCT01610284 | control_naive_met_single_primary | MET | MET |  | MET (<0.001) |
| NCT01103323 | control_naive_met_single_primary | STOPPED_EFFICACY | MET |  | MET (0.005178) |
| NCT02105636 | control_naive_met_single_primary | MET | MET |  | MET (0.0101) |
| NCT03414983 | control_naive_not_met_single_primary | NOT_MET | NOT_MET |  | NOT_MET (0.3022) |
| NCT02752035 | control_naive_not_met_single_primary | STOPPED_FUTILITY | UNCLEAR | Q_STOP_REASON | NOT_MET (0.523) |
| NCT03768414 | control_naive_not_met_single_primary | NOT_MET | UNCLEAR | Q_NOT_PRIMARY | NOT_MET (0.41) |

Confusion (hand -> validators): MET->MET: 9, MET->UNCLEAR: 6, MIXED->MIXED: 3, NOT_MET->NOT_MET: 7, NOT_MET->STOPPED_OTHER: 1, NOT_MET->UNCLEAR: 4, STOPPED_EFFICACY->MET: 1, STOPPED_EFFICACY->UNCLEAR: 1, STOPPED_FUTILITY->STOPPED_FUTILITY: 6, STOPPED_FUTILITY->UNCLEAR: 2, STOPPED_OTHER->STOPPED_OTHER: 6, STOPPED_OTHER->UNCLEAR: 2, STOPPED_SAFETY->STOPPED_SAFETY: 1, STOPPED_SAFETY->UNCLEAR: 1, UNCLEAR->UNCLEAR: 10

Confusion (hand -> plain rule): MET->MET: 5, MET->VOID: 10, MIXED->MET: 2, MIXED->VOID: 1, NOT_MET->NOT_MET: 6, NOT_MET->VOID: 6, STOPPED_EFFICACY->MET: 2, STOPPED_FUTILITY->MET: 2, STOPPED_FUTILITY->NOT_MET: 4, STOPPED_FUTILITY->VOID: 2, STOPPED_OTHER->VOID: 8, STOPPED_SAFETY->NOT_MET: 1, STOPPED_SAFETY->VOID: 1, UNCLEAR->NOT_MET: 3, UNCLEAR->VOID: 7
