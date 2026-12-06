#!/usr/bin/env python3
"""Why trials end without a verdict: every UNCLEAR (and NO_EVIDENCE) in the open record, by cause, from the stored
code of each ruling. Writes docs/data/unclear.json.

    python3 tools/unclear.py
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAUSE = {
    "M_UNCLEAR": "The AI abstained: the evidence did not decide it",
    "S_MISSING": "The model call failed (no answer)", "S_SCHEMA": "The AI abstained: the evidence did not decide it",
    "Q_NOT_ON_PAGE": "Quote not word for word on the fetched record", "Q_SHORT": "Quote not word for word on the fetched record",
    "Q_NOT_PRIMARY": "Quote not about the primary outcome", "Q_SECONDARY": "Quote not about the primary outcome",
    "Q_VALUES_ONLY": "Quote not about the primary outcome", "Q_CRITERION": "Quote not about the primary outcome",
    "Q_SAFETY_ONLY": "Quote not about the primary outcome",
    "Q_STOP_REASON": "A rulebook check disagreed with the AI's verdict", "Q_HEDGE": "A rulebook check disagreed with the AI's verdict",
    "Q_CONTRADICTS": "A rulebook check disagreed with the AI's verdict", "C_REGISTRY_CONFLICT": "A rulebook check disagreed with the AI's verdict",
    "Q_NO_THRESHOLD": "A rulebook check disagreed with the AI's verdict",
}


def breakdown(rows):
    c = Counter()
    codes = Counter()
    for r in rows:
        if r["state"] == "NO_EVIDENCE":
            c["No evidence fetched (no posted results, no paper found)"] += 1
            codes["NO_EVIDENCE"] += 1
        elif r["state"] == "RULED" and r["verdict"] == "UNCLEAR":
            c[CAUSE.get(r["code"], "Other")] += 1
            codes[r["code"]] += 1
    return c, codes


def main():
    sel = {json.loads(x)["nct"] for x in (ROOT / "data" / "selection" / "selection-v1.jsonl").read_text().splitlines() if x.strip()}
    rows = [r for r in json.loads((ROOT / "docs" / "data" / "verdicts.json").read_text())["rows"] if r["nct"] in sel]
    c, codes = breakdown(rows)
    out = {"judged": len(rows), "no_verdict": sum(c.values()), "causes": dict(c.most_common()), "codes": dict(codes.most_common()),
           "by_version": dict(Counter(r.get("version_label", r.get("run", "")) for r in rows))}
    prev = ROOT / "docs" / "data" / "unclear-before-v22.json"
    if prev.exists():
        out["before_v22"] = json.loads(prev.read_text())
    (ROOT / "docs" / "data" / "unclear.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
