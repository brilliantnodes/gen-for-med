# Human spot check of 10 held-out verdicts (blind)

Research record, not medical advice.

**Who.** The person reading is the project owner, not a medical professional. He reads blind: the sheet shows each
trial's title, disease, registered main goal and links to the registry results page and the paper, but not the
record's verdict, its quote, or the AI reference answer.

**Which trials.** Chosen by a fixed, seeded rule before he read anything (`SELECTION.json`): of the 36 held-out trials
the validators answered (a met / not-met verdict, with a decided AI reference label), sort by
sha256("gen-for-med human spot check, 9 Dec 2026" + NCT id), ascending, and take the first 10. Anyone can recompute
it from `docs/data/accuracy.json`. One of the 10 (NCT03285490, actinic keratosis) is among the non-cancer trials in
`data/selection/non-cancer-v1.csv`.

**What he answers.** For each trial, from the registry results page (or the abstract if no results are posted):
"met", "not met" or "can't tell", with an optional note. The sheet in this folder is the blind sheet exactly as he
received it; this folder is committed before any answer is in.

**Scoring (after his answers arrive).** His answers will be committed unchanged, then compared with the record's
verdict for each trial: agree, disagree or can't tell (met = MET or stopped early for clear benefit; not met = the
other decided verdicts). Ten trials by one non-expert reader is a spot check, not a measurement.
