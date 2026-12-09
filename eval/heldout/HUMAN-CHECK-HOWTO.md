# Human check of the held-out verdicts: how to do it

Research record, not medical advice. You do not need to be a doctor. It takes one to two hours.

## Why

The headline says the validators were right on all 36 held-out trials where they gave a met / not-met answer. The
reference answers behind that number were made by AI agents, not people. This check asks one person to read the
trials **blind**, without seeing what the record says, and decide for themselves whether each trial met its main goal.

## The two files

1. `eval/heldout/human-check-BLIND.csv`: **the only file you open while you work.** It lists 55 held-out trials in a
   random order. For each: a row number, the registry number (NCT...) and the registry link, and two empty columns,
   **human verdict** and **note**. It does not show what the GenLayer record says, which of the 55 the validators
   answered, or the AI reference answers.
2. `eval/heldout/human-check-REVEAL.csv`: the record's verdict and the quote it rests on, for the same rows.
   **Do not open it until every row of the blind file is filled in.**

Do not open `eval/heldout/handcheck-heldout-v1.csv` (the AI reference answers), `docs/data/verdicts.json`, the
website's trial search or any other file with the record's answers before you finish.

## Step 1: the blind file (each row)

1. Open the registry link. Find the **primary outcome** (the trial's main goal): "Outcome Measures", then "Primary".
2. Read what the trial reported about it: the "Results" tab if results are posted, and the results paper if the
   registry lists one under "Publications" (open the PubMed link and read the abstract).
3. Write one of these in **human verdict**:
   - `met`: the main goal was met (or the trial stopped early because it clearly worked);
   - `not met`: the main goal was not met, only some of several main goals were met, or the trial stopped early
     because it was unlikely to work, for safety, or for another reason;
   - `can't tell`: what is public does not let you decide.
4. In **note**, write anything that matters, for example "the paper and the registry disagree" or "no p-value given".

Rules of thumb:
- A main goal is met when the trial's own pre-set test came out in favour of the new treatment (for "better than"
  trials, usually p < 0.05 with a 95% range that excludes "no difference"), or, for "not worse than" trials, when the
  result stayed inside the pre-set margin.
- Several main goals: all must be met for `met`.
- Use only the registry and the paper. No press releases, news stories or memory of the drug.

## Step 2: the reveal file (only after step 1 is complete)

Open `human-check-REVEAL.csv`. For each row the validators answered ("validators answered: yes"), read the record's
quote in place and fill in **quote supports the verdict** with `yes`, `no` or `can't tell`. Do not change anything in
the blind file after you open the reveal file.

## Sending it back

1. Save your files as `human-check-BLIND-done.csv` and `human-check-REVEAL-done.csv`.
2. Open a new issue at https://github.com/brilliantnodes/gen-for-med/issues titled "Human check of held-out verdicts",
   attach both files, and say in the issue: your first name or initials, the date, whether you have any medical
   training, and that you filled in the blind file before opening the reveal file.
3. We will publish both files as they are and one line, for example: "A person read the 55 held-out trials blind; on
   the 36 the validators answered, they agreed X times, disagreed Y times and could not tell Z times."

## Notes

- The validators also answered NCT03875092 (met), but the AI reference left it undecided, so it is not among the 55.
- Both files are made by `tools/human_check.py` from `docs/data/accuracy.json` and `docs/data/verdicts.json`.
