#!/usr/bin/env python3
"""Turn the browser export (data/selection/selection-v1.jsonl, made by tools/freeze_selection.js) into the frozen
selection files: a CSV, a manifest with hashes and counts, and the draft development (reference) list (50-60 trials, chosen by a
fixed rule that over-samples hard cases and never looks at outcomes beyond the registry fields named below).

    python3 tools/freeze_files.py
"""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEL = ROOT / "data" / "selection"
SRC = SEL / "selection-v1.jsonl"

COLS = ["nct", "cohort", "hash", "acronym", "title", "status", "why_stopped", "stop_reason_keyword", "phase", "start",
        "primary_completion", "enrollment", "enrollment_type", "sponsor_class", "sponsor", "masking", "arms", "conditions",
        "area", "interventions", "modality", "n_primary_registered", "primary_outcome_1", "primary_outcome_2", "endpoint_type",
        "non_inferiority_words", "biomarker_words", "has_results", "result_pmids", "results_first_posted", "last_update",
        "naive", "p", "ni_type", "n_primary_results", "n_primary_p_lt05", "n_primary_analysed"]


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load() -> list:
    return [json.loads(line) for line in SRC.read_text().splitlines() if line.strip()]


def ni(r) -> bool:
    return r["non_inferiority_words"] == 1 or r["ni_type"].startswith(("NON_INFERIORITY", "EQUIVALENCE"))


def multi(r) -> bool:
    return r["n_primary_registered"] >= 2 or r["n_primary_results"] >= 2


# Development-set strata (the held-out set reuses them, tools/heldout.py), in this order; a trial joins the first stratum it fits. Within a stratum: hash order
# (the same sha256 order as the selection). Quotas sum to 60. Only registry fields are used, never a verdict, and a
# trial a validator has already read (any examples/live-*.json) is skipped, so the labels stay blind.
STRATA = [
    ("non_inferiority_or_equivalence", 10, ni),
    ("stopped_efficacy_words", 4, lambda r: r["stop_reason_keyword"] == "EFFICACY_WORDS"),
    ("stopped_futility", 3, lambda r: r["stop_reason_keyword"] == "FUTILITY"),
    ("stopped_safety", 3, lambda r: r["stop_reason_keyword"] == "SAFETY"),
    ("stopped_business_or_accrual", 3, lambda r: r["stop_reason_keyword"] in ("BUSINESS", "ACCRUAL")),
    ("co_primary_or_multiple_primary", 10, multi),
    ("primaries_disagree_in_registry", 4, lambda r: r["n_primary_analysed"] >= 2 and 0 < r["n_primary_p_lt05"] < r["n_primary_analysed"]),
    ("results_posted_no_p_value", 6, lambda r: r["has_results"] == 1 and r["naive"] == "VOID"),
    ("paper_only_no_posted_results", 5, lambda r: r["has_results"] == 0 and r["result_pmids"] != ""),
    ("als", 6, lambda r: r["cohort"] == "ALS"),
    ("control_naive_met_single_primary", 3, lambda r: r["naive"] == "MET" and r["n_primary_registered"] == 1),
    ("control_naive_not_met_single_primary", 3, lambda r: r["naive"] == "NOT_MET" and r["n_primary_registered"] == 1),
]


def run_live() -> set:
    """Trials any validator has already read (examples/live-*.json): they never enter the blind hand-check set."""
    seen = set()
    for f in sorted((ROOT / "examples").glob("live-*.json")):
        for r in json.loads(f.read_text()).get("rows", []):
            seen |= set(r.get("ncts") or [])
    return seen


def handcheck(rows: list) -> list:
    taken, out = set(run_live()), []
    for name, quota, pred in STRATA:
        n = 0
        for r in sorted(rows, key=lambda x: x["hash"]):
            if n == quota:
                break
            if r["nct"] in taken or not pred(r):
                continue
            # the ALS stratum takes only trials with some evidence to read
            if name == "als" and not (r["has_results"] or r["result_pmids"]):
                continue
            taken.add(r["nct"])
            out.append({"stratum": name, "nct": r["nct"], "cohort": r["cohort"], "acronym": r["acronym"], "title": r["title"],
                        "status": r["status"], "phase": r["phase"], "n_primary_registered": r["n_primary_registered"],
                        "primary_outcome_1": r["primary_outcome_1"], "has_results": r["has_results"], "result_pmids": r["result_pmids"],
                        "label_pass_1": "", "label_pass_2": "", "design_pass_1": "", "design_pass_2": "", "adjudicated": "", "note": ""})
            n += 1
    return out


def main():
    rows = load()
    assert len(rows) == 1000 and len({r["nct"] for r in rows}) == 1000
    with open(SEL / "selection-v1.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in COLS})
    (SEL / "ncts-v1.txt").write_text("\n".join(r["nct"] for r in rows) + "\n")
    hc = handcheck(rows)
    with open(ROOT / "eval" / "handcheck-draft-v1.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(hc[0].keys()))
        w.writeheader()
        w.writerows(hc)

    def counts(key, sub=None):
        return dict(Counter(r[key] for r in rows if sub is None or r["cohort"] == sub).most_common())

    manifest = json.loads((SEL / "FREEZE.json").read_text()) if (SEL / "FREEZE.json").exists() else {}
    manifest.update({
        "files_sha256": {p: sha_file(SEL / p) for p in ("selection-v1.jsonl", "selection-v1.csv", "ncts-v1.txt")},
        "script_sha256": {"tools/freeze_selection.js": sha_file(ROOT / "tools" / "freeze_selection.js")},
        "handcheck_sha256": sha_file(ROOT / "eval" / "handcheck-draft-v1.csv"),
        "selected": {"total": len(rows), "oncology": sum(r["cohort"] == "ONCOLOGY" for r in rows), "als": sum(r["cohort"] == "ALS" for r in rows)},
        "stats": {
            "status": counts("status"), "area": counts("area"), "endpoint_type_oncology": counts("endpoint_type", "ONCOLOGY"),
            "endpoint_type_als": counts("endpoint_type", "ALS"), "phase_als": counts("phase", "ALS"), "modality": counts("modality"),
            "sponsor_class": counts("sponsor_class"), "stop_reason_keyword": counts("stop_reason_keyword"),
            "naive_rule": counts("naive"), "naive_rule_oncology": counts("naive", "ONCOLOGY"), "naive_rule_als": counts("naive", "ALS"),
            "has_results": counts("has_results"), "with_result_pmid": sum(1 for r in rows if r["result_pmids"]),
            "als_with_any_evidence": sum(1 for r in rows if r["cohort"] == "ALS" and (r["has_results"] or r["result_pmids"])),
            "non_inferiority_or_equivalence": sum(1 for r in rows if ni(r)), "multiple_primary": sum(1 for r in rows if multi(r)),
            "biomarker_words": sum(r["biomarker_words"] for r in rows),
        },
        "handcheck_strata": dict(Counter(h["stratum"] for h in hc)),
        "handcheck_excluded_already_read_live": sorted(run_live()),
    })
    (SEL / "FREEZE.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(json.dumps(manifest["selected"]), len(hc))


if __name__ == "__main__":
    main()
