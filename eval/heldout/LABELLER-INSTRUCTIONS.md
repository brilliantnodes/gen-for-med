# Instructions for the held-out reference labels (set v1, 60 trials)

These are the instructions given, word for word, to each AI labelling agent and to the AI adjudicator for the
held-out set. The labellers are AI agents (Claude models run as separate agents with no shared memory), not
clinicians. The list of trials is `eval/heldout/heldout-v1-list.csv` (drawn by `tools/heldout.py`).

## For each labeller (two independent passes)

1. You are labelling, for each of the 60 trials in `eval/heldout/heldout-v1-list.csv`, whether the finished trial met
   its prespecified PRIMARY endpoint. Use `docs/rulebook.md` (v1) and `docs/rulebook-v2.md` (v2 wins where they
   differ). The verdicts are MET, NOT_MET, MIXED, STOPPED_EFFICACY, STOPPED_FUTILITY, STOPPED_SAFETY, STOPPED_OTHER,
   UNCLEAR; the designs are superiority, non-inferiority, single-arm, other.
2. Read only public sources: the trial's ClinicalTrials.gov record (registry fields and posted results), papers the
   registry links (RESULT first, then DERIVED), and a paper that names the NCT number in its abstract (Europe PMC or
   PubMed). Write down what you read in `sources`.
3. Stay blind. Do NOT open anything in this repository other than the list, the two rulebooks and this file. In
   particular never open `docs/data/`, `examples/`, `eval/*.md`, `eval/*.csv` other than the list, the site pages, or
   any other labeller's file. Do not look up Gen for Med's own outputs anywhere.
4. Write one CSV row per trial: `nct,verdict,design,quote,sources,note,labelled_at_dubai,labeller_model`. `quote` is
   the sentence or registry value your verdict rests on, copied word for word; `note` says why in one or two plain
   sentences (margins, alpha, which comparison was primary, any rule from v2 you used).
5. Prefer UNCLEAR to a guess. If you could not reach a source, say so in `note` and label from what you could read.

## For the adjudicator

1. Read both passes. For every trial where the verdicts or designs differ, re-read the sources and decide under
   rulebook v2. Write one row per trial (all 60) to `handcheck-heldout-v1.csv` with the columns
   `stratum,nct,verdict,design,quote,sources,note,pass1,pass2,design_pass1,design_pass2,adjudicated_at_dubai,adjudicator_model`.
2. Stay blind to Gen for Med's outputs (same rule 3 as above). Do not change the rulebook.
3. Report agreement before adjudication (verdict, design, and MET vs not-MET), as counts and Cohen's kappa.

The labels are committed and pushed before the final contract reads any of these 60 trials. The push time and the
first validator transaction time on these trials are both public, so the order can be checked.
