#!/usr/bin/env python3
"""Draw the held-out reference set (v1): 60 trials chosen by the same strata and quotas as the development set
(tools/freeze_files.py STRATA), in a NEW hash order sha256("gen-for-med|heldout|v1|" + NCT), from the frozen selection
minus every trial used while the rules were written: the 60 development trials, the live batches (examples/live-*.json)
and the 30-trial coverage pilot. Only registry fields are used, never a verdict.

    python3 tools/heldout.py     # writes eval/heldout/heldout-v1-list.csv and prints its sha256

Honest limit: every trial in the frozen selection was read by validators in the v2.1 / v2.2 runs (all 1,000 were run),
and the v2.2 matcher fixes were written after counting reason codes across those runs. No held-out trial's LABEL was
seen by anyone writing a rule, and the labels are frozen (pushed) before the final contract reads these trials.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import freeze_files as F  # noqa: E402

SALT = "gen-for-med|heldout|v1|"


def h(n: str) -> str:
    return hashlib.sha256((SALT + n).encode()).hexdigest()


def used_in_development() -> set:
    dev = {r["nct"] for r in csv.DictReader(open(ROOT / "eval" / "handcheck-final-v1.csv"))}
    import run  # noqa: E402  (pilot30 and the live batches)
    return dev | set(run.pilot30()) | F.run_live()


def draw() -> list:
    rows = F.load()
    for r in rows:
        r["hash"] = h(r["nct"])  # new order; the selection's own hash is not reused
    taken, out = used_in_development(), []
    for name, quota, pred in F.STRATA:
        k = 0
        for r in sorted(rows, key=lambda x: x["hash"]):
            if k == quota:
                break
            if r["nct"] in taken or not pred(r):
                continue
            if name == "als" and not (r["has_results"] or r["result_pmids"]):
                continue
            taken.add(r["nct"])
            out.append({"stratum": name, "nct": r["nct"], "heldout_hash": r["hash"], "cohort": r["cohort"], "acronym": r["acronym"],
                        "title": r["title"], "status": r["status"], "phase": r["phase"], "n_primary_registered": r["n_primary_registered"],
                        "primary_outcome_1": r["primary_outcome_1"], "has_results": r["has_results"], "result_pmids": r["result_pmids"]})
            k += 1
    return out


def main():
    out = draw()
    assert len(out) == 60 and len({r["nct"] for r in out}) == 60
    p = ROOT / "eval" / "heldout" / "heldout-v1-list.csv"
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(p, hashlib.sha256(p.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
