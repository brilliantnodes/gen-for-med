#!/usr/bin/env python3
"""Template for a person to check the held-out verdicts the validators answered (audit 2, section 8).

    python3 tools/human_check.py      # writes eval/heldout/human-check-TEMPLATE.csv

One row per held-out trial where the validators gave a met / not-met verdict and the AI reference label is decided
(the 36 behind "36 of 36 correct when it answered"). The AI reference label is NOT in the file, so the checker reads
blind. Columns "human verdict" and "note" are left empty for the checker. Instructions: eval/heldout/HUMAN-CHECK-HOWTO.md.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ABSTAIN = {"UNCLEAR", "NO_EVIDENCE", "VOID", "MISSING", "NOT_ELIGIBLE", "NOT_FOUND"}
WORDS = {"MET": "met its main goal", "NOT_MET": "did not meet its main goal", "MIXED": "mixed: some main goals or arms met, others not",
         "STOPPED_EFFICACY": "stopped early for clear benefit", "STOPPED_FUTILITY": "stopped early: unlikely to meet its goal",
         "STOPPED_SAFETY": "stopped early for safety", "STOPPED_OTHER": "stopped early for another reason"}


def where(r):
    seg = r.get("segment", "")
    if seg.startswith("P"):
        return f"results paper, PubMed {r.get('paper_pmid', '')}: https://pubmed.ncbi.nlm.nih.gov/{r.get('paper_pmid', '')}/"
    if seg.startswith("R.result"):
        return f"results posted on the registry: https://clinicaltrials.gov/study/{r['nct']}?tab=results"
    if seg.startswith("R.why"):
        return "the registry's reason for stopping"
    return "the registry record"


def main():
    acc = json.loads((ROOT / "docs" / "data" / "accuracy.json").read_text())
    ver = {r["nct"]: r for r in json.loads((ROOT / "docs" / "data" / "verdicts.json").read_text())["rows"]}
    rows = [r for r in acc["sets"]["heldout"]["rows"] if r["validators"] not in ABSTAIN and r["ref"] not in ABSTAIN]
    out = ROOT / "eval" / "heldout" / "human-check-TEMPLATE.csv"
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["row", "nct", "registry link", "contract verdict", "contract verdict in words", "contract quote",
                    "quote comes from", "quote in place (its sentence or the whole posted analysis)", "human verdict", "note"])
        for i, r in enumerate(sorted(rows, key=lambda x: x["nct"]), 1):
            v = ver[r["nct"]]
            w.writerow([i, r["nct"], f"https://clinicaltrials.gov/study/{r['nct']}", v["verdict"], WORDS.get(v["verdict"], v["verdict"]),
                        v["quote"], where(v), v.get("context", ""), "", ""])
    print(len(rows), "rows ->", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
