# Human check of the held-out verdicts: how to do it

Research record, not medical advice. You do not need to be a doctor. It takes about an hour.

## Why

The headline says the validators were right on 36 of the 36 held-out trials where they gave a met / not-met
answer. The reference answers behind that number were made by AI agents, not people. This check asks one person to
read those 36 verdicts and say, in their own words, whether each trial met its main goal.

## What you get

`eval/heldout/human-check-TEMPLATE.csv` (open it in Excel, Numbers or Google Sheets). One row per trial:

- **registry link**: the trial's page on ClinicalTrials.gov.
- **contract verdict** and **in words**: what the GenLayer record says.
- **contract quote**: the number or sentence the verdict rests on.
- **quote comes from**: the registry's posted results, a results paper (with its PubMed link), or the registry's
  reason for stopping.
- **quote in place**: the quote with its sentence, or the whole posted analysis.
- **human verdict** and **note**: empty. These are yours.

The AI reference answers are deliberately not in the file, so that you read without them.

## What to do for each row

1. Open the registry link. Find the **primary outcome** (the trial's main goal): "Outcome Measures", then "Primary".
2. Look at the source in "quote comes from". For posted results, open the "Results" tab. For a paper, open the
   PubMed link and read the abstract.
3. Decide, from that source alone, whether the trial met its main goal. Write one of these in **human verdict**:
   - `met`: the main goal was met (or the trial stopped early because it clearly worked);
   - `not met`: the main goal was not met, only some of several main goals were met, or the trial stopped early
     because it was unlikely to work or for safety;
   - `can't tell`: the source does not let you decide.
4. In **note**, write anything that matters, for example "the quote is about a secondary result", "the quote is
   correct but the verdict is not", "the paper says the opposite", or "the quote is not on the page".

Rules of thumb:
- A main goal is met when the trial's own pre-set test came out in favour of the new treatment (for "better than"
  trials, usually p < 0.05 and a hazard ratio below 1 for survival or progression), or, for "not worse than" trials,
  when the result stayed inside the pre-set margin.
- Several main goals: all must be met for `met`.
- Do not use press releases, news stories or what you remember about the drug. Use only the registry and the paper.
- Do not look up the AI reference file (`eval/heldout/handcheck-heldout-v1.csv`) until you have finished.

## When you are done

1. Save the file as `eval/heldout/human-check.csv` (keep the template unchanged).
2. Add your first name or initials, the date, and whether you have any medical training, in the first row's
   **note**, or send them with the file.
3. Send the file back. We will compare it with the record and with the AI reference answers and publish the result as
   one line: "A person read all 36 answered held-out verdicts: X agreed, Y disagreed, Z could not tell", together with
   your file.

## One extra trial (optional)

The validators also answered NCT03875092 (MET), but the AI reference left it undecided, so it is not among the 36.
If you have time, check it the same way and add it as a 37th row: https://clinicaltrials.gov/study/NCT03875092

The template is made by `tools/human_check.py` from `docs/data/accuracy.json` and `docs/data/verdicts.json`.
