# Gen for Med rulebook (v1) for reference labels

> Note added 7 Dec 2026: in this project the labellers were **AI agents** (separate Claude agents), not people, and no clinician has checked the labels. "Hand labels" below means these AI-made reference labels.


Version 1, written 6 Dec 2026, **before any hand label**. It tells a labeller how to decide, for one finished
trial, whether it met its primary endpoint. The validators' prompt states the same rules in short form. If the
rulebook and the prompt ever disagree, the rulebook wins and the prompt is fixed in a new contract version.

Gen for Med is a research record, not medical advice. A verdict says what a trial reported about its own
prespecified goal. It does not say whether a treatment helps anyone.

## 1. What you read

Read, in this order, and nothing else:
1. the ClinicalTrials.gov record (registered primary outcomes, why stopped, posted results with their analyses);
2. the results paper: the one the registry links as RESULT; if none, a paper the registry links as DERIVED that reports
   the trial's main results; if none, the paper that names the NCT number in its abstract;
3. a regulator page (FDA or EMA) only if it names the trial.

Do not use press releases, news, or what you remember about the trial. Write down the sources you used.

## 2. The primary endpoint

- The primary endpoint is what the **registry or the protocol named as primary before the results**. If the paper names
  a different primary endpoint, use the registered one and write "switched" in the note.
- If several outcomes are registered as primary, all of them count (Kalshi's market rule uses the same idea: all
  prespecified primary endpoints must be met). Safety or tolerability outcomes registered as primary in an efficacy
  trial count too; if the paper says they were descriptive only (no success criterion), record them in the note and
  judge the efficacy primaries.

## 3. Verdicts

| verdict | when |
|---|---|
| MET | Every primary endpoint met its prespecified success criterion (section 4). |
| NOT_MET | The primary endpoint, or every primary endpoint, was not met. Also: a result that significantly favours the control arm; hierarchical testing where the first endpoint failed so later ones were never formally tested. |
| MIXED | Some primary endpoints met and others did not; or, in a multi-arm trial, some experimental arms met the primary endpoint and others did not. |
| STOPPED_EFFICACY | Stopped early because an interim analysis showed the primary endpoint was met (crossing a prespecified efficacy boundary). |
| STOPPED_FUTILITY | Stopped early because an interim analysis showed the primary endpoint was unlikely to be met. |
| STOPPED_SAFETY | Stopped early because of harm or unacceptable toxicity. |
| STOPPED_OTHER | Stopped early for another reason (slow accrual, business, funding, drug supply) before the primary endpoint could be judged. If a stopped trial still reports a final primary analysis, judge that analysis (MET / NOT_MET) and note the stop. |
| UNCLEAR | The sources do not let you decide. Use it instead of guessing. |

The code also records three states that need no judgement: NO_EVIDENCE (completed, no posted results, no paper found),
NOT_ELIGIBLE (not interventional, or not marked completed or terminated) and NOT_FOUND.

## 4. Success criteria by design

| design | MET means | traps |
|---|---|---|
| SUPERIORITY | The difference favours the experimental arm and is statistically significant at the prespecified level. An interim analysis may use a smaller alpha (for example 0.009 one-sided); a one-sided 0.025 test is the same as two-sided 0.05. | A p-value from a secondary endpoint, a subgroup or a per-protocol population does not count. "Positive trend", "numerically favoured", "clinically meaningful" are not MET. |
| NON_INFERIORITY (equivalence too) | The confidence bound stayed inside the prespecified margin. A superiority p-value is irrelevant. | Registries often omit the margin (Reinaud et al. 2025: 59.8% of posted results gave it); use the paper. If the margin cannot be found, UNCLEAR. |
| SINGLE_ARM | The confidence bound beat the prespecified rate (for example, lower 95% bound of response rate above 20%). | No p-value against a control exists. Group values alone are not enough without the threshold. |
| OTHER | Cross-over, dose-finding, pharmacokinetic or other designs: apply the prespecified criterion if there is one; otherwise UNCLEAR. | |

Group medians, percentages or counts with no test, confidence interval or prespecified criterion do not show that an
endpoint was met or not met: UNCLEAR unless another source decides it.

## 5. Words that do not mean MET

"met a key secondary endpoint"; "positive trend"; "numerically favoured"; "clinically meaningful"; "in a prespecified
subgroup"; "statistically significant in the per-protocol population"; "did not reach statistical significance";
"overall survival was not formally tested"; "approved" (a drug can be approved on another trial).

## 6. How to label (two blind passes)

1. Two passes by two people (or the same person a week apart), each **without seeing the validators' verdicts, the
   plain-rule column or the other pass**. The reference-label file hides those columns.
2. For each trial record: verdict, design, the source (registry segment or PubMed id), a quote of at most 300
   characters, and a one-line note.
3. Compute agreement between passes (Cohen's kappa over the 8 verdicts and over MET vs not-MET) before adjudication,
   and publish it.
4. Adjudicate disagreements by re-reading the sources together; write the reason. The adjudicated label is the truth
   set. Every disagreement and its resolution is published.
5. A trial that any validator has already read is never in the development reference set (`tools/freeze_files.py` enforces it).

## 7. What is measured against the hand labels

- the plain rule (first primary outcome, first p-value, p < 0.05): coverage (how often it gives any answer) and
  accuracy where it answers;
- the validators: coverage (how often not UNCLEAR) and accuracy where they answer, confusion matrix, and
  sensitivity and specificity for MET reported separately;
- how often the validators disagreed with each other (from the transaction votes).

We are not clinicians. That is stated with every number, and clinicians are invited to challenge any label with
`reopen` or a GitHub issue.
