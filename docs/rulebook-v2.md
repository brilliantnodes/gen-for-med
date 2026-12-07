# Gen for Med rulebook (v2) for reference labels

> Note added 7 Dec 2026: in this project the labellers were **AI agents** (separate Claude agents), not people, and no clinician has checked the labels. "Hand labels" below means these AI-made reference labels.


Version 2, written 6 Dec 2026 by the adjudicator after both blind passes (pass 1, pass 2) under v1 and before
adjudication. v1 (`docs/rulebook.md`) is unchanged and stays in force; v2 adds section 8 below, which
resolves every ambiguity the two labellers reported in their notes. Where v2 and v1 differ, v2 wins. The 8 verdicts
(MET, NOT_MET, MIXED, STOPPED_EFFICACY, STOPPED_FUTILITY, STOPPED_SAFETY, STOPPED_OTHER, UNCLEAR) and the 4 designs
(SUPERIORITY, NON_INFERIORITY, SINGLE_ARM, OTHER) are unchanged.

Sections 1 to 7 are as in v1. Reference points: CONSORT 2010 (items 6a primary outcome, 7b interim analyses and
stopping rules, 14b why the trial ended or was stopped, 17a estimate and precision), the CONSORT extension for
non-inferiority and equivalence trials (Piaggio et al. 2012), and ICH E9 (2.2.2 primary variable, 4.2 interim analysis
and early stopping, 5.5 estimation, confidence intervals and hypothesis testing).

## 8. Rules added in v2

Each rule: the rule, then one line of rationale.

### Stops and interim analyses

**(a) Stopped because of another trial's result.** STOPPED_FUTILITY and STOPPED_EFFICACY need an interim analysis of
*this* trial's own primary endpoint. A stop driven by another trial's efficacy or futility result is STOPPED_OTHER;
then apply the v1 stopped-but-analysed clause as limited by (k). A stop driven by a safety signal for the same
intervention, seen in this trial or in other trials, is STOPPED_SAFETY.
*Rationale: ICH E9 4.2 defines futility and efficacy stops by the trial's own prespecified interim; another trial's
result says nothing about whether this trial's endpoint was met, while a safety signal is about the intervention.*

**(b) Interim crossed a futility boundary, then a "final" analysis was reported (STOPPED_FUTILITY vs NOT_MET).** The
registry status (COMPLETED or TERMINATED) does not decide. If the sources say enrolment, treatment, blinding or
follow-up was stopped or the trial was closed because an interim analysis crossed a prespecified futility boundary
(or the monitoring committee found a low chance of success), label STOPPED_FUTILITY, even if the analysis at closure
is called final. Label NOT_MET only when the trial continued to its planned final analysis (for example a non-binding
futility boundary was crossed and ignored) and that analysis failed.
*Rationale: CONSORT 14b asks why the trial ended; a trial truncated at a futility look did not reach its planned
information, and the analysis at closure is the interim analysis.*

**(c) Interim crossed an efficacy boundary (MET vs STOPPED_EFFICACY).** Same logic as (b): if the sources say the trial
was terminated, unblinded, or patients crossed over because an interim crossed a prespecified efficacy boundary,
label STOPPED_EFFICACY, whatever the registry status. If an interim crossed a boundary but no source says the trial
was stopped or unblinded because of it, label MET. Do not infer a stop that no source states. For MET vs not-MET
counts, STOPPED_EFFICACY counts as met.
*Rationale: ICH E9 4.2 and CONSORT 7b/14b treat a trial ended at an efficacy look as stopped early for benefit
(a truncated trial), which readers need to know because such trials overestimate effects.*

**(d) Stop reason says "lack of efficacy" or "futility" without describing an interim.** If the stop reason (registry
whyStopped, results section or paper) states lack of efficacy or futility of this trial's treatment, label
STOPPED_FUTILITY, even if no interim boundary is described and even if a business reason is named alongside it. If
the stop reason cites this trial's own data or an interim analysis but does not say what it showed (for example
"due to interim analysis and business concerns", "based on assessment of the clinical data"), and no other source
says, label UNCLEAR. If it gives only a non-data reason (accrual, business, funding, supply), STOPPED_OTHER.
*Rationale: CONSORT 14b requires the reason for stopping to be reported; a stated efficacy reason is enough, but the
labeller must not infer the direction of an unreported interim finding.*

**(k) Underpowered final analysis after an early stop.** The v1 clause ("if a stopped trial still reports a final
primary analysis, judge that analysis") applies only when the sources present the analysis as the protocol's primary
efficacy analysis with a formal test (a p-value against the prespecified alpha, or a confidence interval for the
primary hypothesis whose registry analysis type is superiority or non-inferiority, or that the paper calls the primary
analysis). Low power or a small sample does not change the verdict: judge the test as reported (a non-significant
primary test is NOT_MET; a significant one is MET) and record achieved vs planned size in the note. Estimates the
sources label nominal, descriptive, exploratory, "other", or "prespecified analyses not conducted" do not count;
label by the stop reason. The same applies to a completed but small trial: power never decides.
*Rationale: ICH E9 5.5 separates confirmatory tests from descriptive estimates; power is a design property, not a
success criterion, so it neither rescues nor sinks a reported prespecified test.*

**(i) Stopped trial with one primary judgeable and one not.** Use the stopped-but-analysed clause only if every
primary can be judged under (k). If any primary cannot be judged, label by the stop reason (STOPPED_OTHER,
STOPPED_FUTILITY, etc.) and record the judgeable result in the note. A futility stop of any primary is
STOPPED_FUTILITY.
*Rationale: v1 requires all primaries for MET, and NOT_MET or MIXED claim the full prespecified set was tested; when the
stop prevented that, the stop is the honest label (CONSORT 14b).*

### Which comparison and which endpoint

**(e) Multi-arm trials with unstated primary comparisons.** Use, in order: the registry or protocol statement of the
primary comparison; a statement in the RESULT or main results paper of which comparison was primary or which the
trial was powered for (for example "the primary comparators were A vs C, as the study was not powered for B vs C");
the registry's posted primary analyses. Comparisons explicitly described as not primary or not powered do not count
toward MIXED. If no source names the primary comparison, every experimental-vs-control comparison posted as a primary
analysis counts (MIXED if they split). Arms with no formal comparison (descriptive arm) are noted, not judged.
*Rationale: ICH E9 2.2.2 and CONSORT 6a/12a: the primary comparison is the one prespecified and powered; extra
unpowered comparisons are secondary in nature.*

**(f) Registry and paper name different primary groups, or the same endpoint under different names.** The registry's
registered primaries govern (v1 section 2). Treat the paper's endpoint as the same one, with note "renamed", when its
event definition, time frame and population match the registry's description (for example time to treatment failure
vs event-free survival with the same events); otherwise use the registered one and write "switched". If the registry
outcome title names a population that differs from the paper's, but the posted analyses (numbers, HRs, CIs) match the
paper's prespecified populations, treat it as a registry naming error and judge those analyses; note it.
*Rationale: CONSORT 6a/6b judges outcomes by definition, not label; outcome switching is a change in what is measured,
not in what it is called.*

**(l) Registry RESULT link points to the wrong study.** If the paper linked as RESULT reports a different trial (another
NCT number, an earlier phase, a different part, a pooled analysis that is not this trial's primary result), skip it,
note "wrong RESULT link", and continue down the v1 source order (DERIVED main-results paper, then a paper naming the
NCT in its abstract).
*Rationale: CONSORT and ICMJE link results to a trial by its registration; a paper that is not this trial cannot report
its primary endpoint.*

### Success criteria

**(g) Only a 95% CI, no p-value or alpha.** For a superiority primary, a two-sided 95% CI that excludes the null (HR or
OR 1, difference 0) counts as significant at two-sided 0.05 (one-sided 0.025), and one that includes it counts as not
significant, provided no source states a smaller alpha for that analysis (interim spending, multiplicity split). If a
smaller alpha is stated, the CI must be at the matching level; if it is not, UNCLEAR. Under (k), the CI must belong to
an analysis presented as the primary test.
*Rationale: ICH E9 5.5: a confidence interval and a two-sided test at the same level give the same decision.*

**(h) CI bound equal to the margin at reported precision.** Use the most precise value any allowed source gives, or a
reported non-inferiority p-value. If the rounded bound equals the margin and nothing more precise exists, follow the
formal statement of the registry or RESULT/main-results paper that the prespecified criterion was or was not met
(computed on unrounded data); if no source states it, UNCLEAR. Note "borderline".
*Rationale: CONSORT 17a and the NI extension: the prespecified comparison of the exact bound with the margin decides;
rounding is a reporting artefact, not evidence either way.*

**(m) Non-inferiority margin stated as medians, not a hazard ratio.** Use a hazard-ratio margin if any source gives one.
Otherwise convert with the exponential assumption, HR margin = median(control) / median(experimental), write the
conversion in the note, and judge. If the CI bound lies within 5% of the converted margin, UNCLEAR.
*Rationale: under exponential survival the hazard ratio equals the inverse ratio of medians, the standard convention in
sample-size planning; close calls should not depend on that assumption.*

**(n) Safety-only primaries with no success criterion.** If every registered primary is a safety or tolerability
outcome and no source gives a prespecified success criterion, verdict UNCLEAR and design OTHER; note "descriptive
safety primaries". A safety primary with a stated criterion (for example a non-inferiority margin on an AE rate) is
judged like any other primary. In an efficacy trial with mixed primaries, v1 section 2 applies (judge the efficacy
primaries).
*Rationale: ICH E9 distinguishes confirmatory from descriptive objectives; with no criterion there is nothing to meet.*

### Design labels

**(j) Mixed superiority and non-inferiority primaries, or a single-arm part.** Design describes the success criteria of
the primary analyses, in this order:
1. if any primary hypothesis is non-inferiority or equivalence (per protocol, paper methods with a margin, or registry
   analysis type), NON_INFERIORITY;
2. else if there is a randomised controlled primary comparison, SUPERIORITY (a single-arm part or a descriptive arm
   alongside it is noted, not labelled);
3. else if every primary is a single-arm rate against a threshold, SINGLE_ARM;
4. else OTHER (cross-over, dose-finding, PK, all-active arms with no criterion, safety-only per (n)).
When the paper's methods (protocol hypothesis, with margin) and the registry's analysis-type field disagree, the
protocol or paper methods win; the registry field is entered at results posting and is often wrong.
*Rationale: the CONSORT NI extension applies to any trial with a non-inferiority objective, because the margin check is
the distinctive success criterion; otherwise the randomised comparison is what CONSORT reports.*
