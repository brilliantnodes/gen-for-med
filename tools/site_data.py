#!/usr/bin/env python3
"""Build the static site's data from the frozen selection and from live contracts on Studio.

    /home/claude/live-venv/bin/python tools/site_data.py --runs full-v2 --live relyvrio5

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


VERSIONS = {"full-v21": "v2.1", "rerun-v22": "v2.2", "relyvrio6": "v2.1"}


def rows_of_contract(addr, run, code_sha, sel):
    out, start = {}, 0
    while True:
        page = view(addr, "list_trials", [start, 100])
        if not page:
            break
        for r in page:
            seg = r.get("segment", "")
            out[r["nct"]] = {"nct": r["nct"], "state": r["state"], "verdict": r.get("verdict", ""), "design": r.get("design", ""),
                             "code": r.get("code", ""), "quote": r.get("quote", ""), "segment": seg,
                             "paper_pmid": seg[1:].split(".")[0] if seg.startswith("P") else "", "why": "",
                             "phase": r.get("phase", ""), "area": r.get("area", ""), "naive": r.get("naive", ""),
                             "title": (sel.get(r["nct"]) or {}).get("title", ""), "contract": addr, "run": run, "code_sha256": code_sha,
                             "version_label": VERSIONS.get(run, run)}
        start += len(page)
    return out


def verdicts(run_tags, live_tags):
    sel = {r["nct"]: r for r in json.loads((ROOT / "docs" / "data" / "selection.json").read_text())["rows"]}
    rows, last = {}, None
    for tag in run_tags:  # checkpointed runs (tools/run.py): every lane contract, retired ones first
        rec = json.loads((ROOT / "examples" / f"run-{tag}.json").read_text())
        for lane in rec["lanes"].values():
            redo = [lane["redo"][g]["contract"] for g in sorted(lane.get("redo", {}))]
            for c in [x["contract"] for x in lane.get("retired", [])] + ([lane["contract"]] if lane.get("contract") else []) + redo:
                rows.update(rows_of_contract(c, tag, rec["code_sha256"], sel))
                last = (tag, c, rec["code_sha256"])
    for tag in live_tags:  # showcase runs (tools/live.py): full rulings with the model's one-line reason
        rec = json.loads((ROOT / "examples" / f"live-{tag}.json").read_text())
        addr = rec["contract"]
        for n, r in rows_of_contract(addr, tag, rec["code_sha256"], sel).items():
            t = view(addr, "get_trial", [n])
            cur = t["rulings"][-1]
            r.update({"why": cur.get("why", ""), "model_verdict": cur.get("model_verdict", ""), "title": t["facts"].get("title", r["title"]),
                      "paper_pmid": (cur.get("paper") or {}).get("pmid", r["paper_pmid"]), "showcase": True})
            rows[n] = r
    data = sorted(rows.values(), key=lambda r: r["nct"])
    keys = sorted({k for r in data for k in r}, key=lambda k: list(data[0].keys()).index(k) if k in data[0] else 99)
    d = ROOT / "docs" / "data"
    (d / "verdicts.json").write_text(json.dumps({"licence": "CC BY 4.0", "network": "studionet", "rows": data}, indent=1))
    with open(d / "verdicts.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(data)
    if last:
        (d / "contract.json").write_text(json.dumps({"network": "studionet", "address": last[1], "run": last[0], "code_sha256": last[2]}, indent=1))
    print(len(data), "trials")


if __name__ == "__main__":
    # usage: site_data.py --runs full-v2 --live relyvrio5
    a = sys.argv[1:]
    runs = a[a.index("--runs") + 1].split(",") if "--runs" in a else []
    live = a[a.index("--live") + 1].split(",") if "--live" in a else []
    selection()
    verdicts(runs, live)
