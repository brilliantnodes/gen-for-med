#!/usr/bin/env python3
"""Files for a person to check the held-out verdicts blind (audit 2, section 8; audit 3, finding 4).

    python3 tools/human_check.py
      -> eval/heldout/human-check-BLIND.csv    what the checker fills in: trial id and registry link only
      -> eval/heldout/human-check-REVEAL.csv   the contract's verdict and quote, opened only AFTER the blind file is done

The blind file lists all 55 held-out trials whose AI reference label is decided, in a fixed random order (seeded), so
the checker cannot tell which 36 the validators answered, and it shows neither the contract's verdict nor its quote nor
the AI reference label. The reveal file has, for the same rows, the contract's verdict and the quote in place, and an
empty column "quote supports the verdict" for the 36 the validators answered. Instructions: eval/heldout/HUMAN-CHECK-HOWTO.md.
"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ABSTAIN = {"UNCLEAR", "NO_EVIDENCE", "VOID", "MISSING", "NOT_ELIGIBLE", "NOT_FOUND"}
SEED = "gen-for-med|human-check|v1|"
WORDS = {"MET": "met its main goal", "NOT_MET": "did not meet its main goal", "MIXED": "mixed: some main goals or arms met, others not",
         "STOPPED_EFFICACY": "stopped early for clear benefit", "STOPPED_FUTILITY": "stopped early: unlikely to meet its goal",
         "STOPPED_SAFETY": "stopped early for safety", "STOPPED_OTHER": "stopped early for another reason",
         "UNCLEAR": "no verdict (undecided)", "NO_EVIDENCE": "no verdict (nothing to read)"}


def where(r):
    seg = r.get("segment", "")
    if seg.startswith("P"):
        return f"results paper, PubMed {r.get('paper_pmid', '')}: https://pubmed.ncbi.nlm.nih.gov/{r.get('paper_pmid', '')}/"
    if seg.startswith("R.result"):
        return f"results posted on the registry: https://clinicaltrials.gov/study/{r['nct']}?tab=results"
    if seg.startswith("R.why"):
        return "the registry's reason for stopping"
    return "the registry record" if seg else ""


def main():
    acc = json.loads((ROOT / "docs" / "data" / "accuracy.json").read_text())
    ver = {r["nct"]: r for r in json.loads((ROOT / "docs" / "data" / "verdicts.json").read_text())["rows"]}
    rows = [r for r in acc["sets"]["heldout"]["rows"] if r["ref"] not in ABSTAIN]
    rows.sort(key=lambda r: hashlib.sha256((SEED + r["nct"]).encode()).hexdigest())
    d = ROOT / "eval" / "heldout"
    old = d / "human-check-TEMPLATE.csv"
    if old.exists():
        old.unlink()  # replaced: it showed the contract's verdict next to the empty column (audit 3, finding 4)
    with open(d / "human-check-BLIND.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["row", "nct", "registry link", "human verdict", "note"])
        for i, r in enumerate(rows, 1):
            w.writerow([i, r["nct"], f"https://clinicaltrials.gov/study/{r['nct']}", "", ""])
    with open(d / "human-check-REVEAL.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["row", "nct", "validators answered", "contract verdict", "contract verdict in words", "contract quote", "quote comes from",
                    "quote in place (its sentence or the whole posted analysis)", "quote supports the verdict (yes / no / can't tell)"])
        for i, r in enumerate(rows, 1):
            v = ver[r["nct"]]
            lab = v["verdict"] if v["state"] == "RULED" else v["state"]
            answered = r["validators"] not in ABSTAIN
            w.writerow([i, r["nct"], "yes" if answered else "no", lab, WORDS.get(lab, lab), v.get("quote", "") if answered else "",
                        where(v) if answered else "", v.get("context", "") if answered else "", "" if answered else "n/a"])
    print(len(rows), "rows;", sum(r["validators"] not in ABSTAIN for r in rows), "answered by the validators")


if __name__ == "__main__":
    main()
