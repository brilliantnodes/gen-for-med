#!/usr/bin/env python3
"""Build the static site's data from the frozen selection and from live contracts on Studio.

    /home/claude/live-venv/bin/python tools/site_data.py l1e relyvrio3      # tags of examples/live-<tag>.json to show

docs/data/selection.json: the frozen 1,000 with registry-derived features. docs/data/verdicts.json and .csv: every
trial read on the named live contracts (latest ruling per trial; a later tag wins), with its contract address and the
contract code hash. docs/data/contract.json: the last tag's contract (the CLI default). CC BY 4.0.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from gfm import view  # noqa: E402

KEEP = ("nct", "cohort", "acronym", "title", "status", "phase", "primary_completion", "enrollment", "sponsor_class", "area", "modality",
        "endpoint_type", "biomarker_words", "non_inferiority_words", "has_results", "naive", "p", "n_primary_registered")


def selection():
    rows = [json.loads(x) for x in (ROOT / "data" / "selection" / "selection-v1.jsonl").read_text().splitlines() if x.strip()]
    out = {"name": "Gen for Med selection v1", "licence": "CC BY 4.0", "frozen": "2026-12-06T16:40:14Z",
           "void_count": sum(r["naive"] == "VOID" for r in rows), "rows": [{k: r.get(k) for k in KEEP} for r in rows]}
    (ROOT / "docs" / "data" / "selection.json").write_text(json.dumps(out, separators=(",", ":")))


def verdicts(tags):
    rows = {}
    last = None
    for tag in tags:
        rec = json.loads((ROOT / "examples" / f"live-{tag}.json").read_text())
        addr = rec["contract"]
        last = (tag, addr, rec["code_sha256"])
        start = 0
        while True:
            page = view(addr, "list_trials", [start, 100])
            if not page:
                break
            for r in page:
                t = view(addr, "get_trial", [r["nct"]])
                cur, f = t["rulings"][-1], t["facts"]
                rows[t["nct"]] = {"nct": t["nct"], "state": t["state"], "verdict": t.get("verdict", ""), "design": t.get("design", ""),
                                  "code": cur.get("code", ""), "model_verdict": cur.get("model_verdict", ""), "quote": cur.get("quote", ""),
                                  "segment": cur.get("segment", ""), "why": cur.get("why", ""), "paper_pmid": (cur.get("paper") or {}).get("pmid", ""),
                                  "paper_journal": (cur.get("paper") or {}).get("journal", ""), "ruling": cur["seq"],
                                  "registry_last_update": cur.get("registry_last_update", ""), "phase": f.get("phase", ""), "area": f.get("area", ""),
                                  "endpoint_type": f.get("endpoint_type", ""), "naive": f.get("naive", ""), "title": f.get("title", ""),
                                  "contract": addr, "run": tag, "code_sha256": rec["code_sha256"]}
            start += len(page)
    data = sorted(rows.values(), key=lambda r: r["nct"])
    d = ROOT / "docs" / "data"
    (d / "verdicts.json").write_text(json.dumps({"licence": "CC BY 4.0", "network": "studionet", "rows": data}, indent=1))
    with open(d / "verdicts.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(data[0].keys()))
        w.writeheader()
        w.writerows(data)
    (d / "contract.json").write_text(json.dumps({"network": "studionet", "address": last[1], "run": last[0], "code_sha256": last[2]}, indent=1))
    print(len(data), "trials")


if __name__ == "__main__":
    selection()
    verdicts(sys.argv[1:])
