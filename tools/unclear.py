#!/usr/bin/env python3
"""Why trials end without a verdict, and what the verdicts rest on, from the ONE canonical record.

    python3 tools/unclear.py      # reads docs/data/verdicts.json; writes docs/data/unclear.json

Causes are grouped by the reason code stored with each ruling (audit M10: each code now has its own plain label).
"What verdicts rest on" (audit H7) sorts every decided verdict by the kind of quote: a paper sentence, a registry
p-value alone, a registry estimate (hazard ratio, difference) with or without its interval, the registry's stop reason.
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAUSE = {
    "M_UNCLEAR": "The AI readers said the evidence does not decide it",
    "S_SCHEMA": "The AI's answer was incomplete (missing or malformed fields)",
    "Q_NOT_ON_PAGE": "The quoted words were not found on the fetched record",
    "Q_SHORT": "The quote was too short or too long to check",
    "Q_NOT_PRIMARY": "The quote was not about the main goal",
    "Q_SECONDARY": "The quote was about a secondary result, subgroup or exploratory analysis",
    "Q_VALUES_ONLY": "The quote gave one group's number, not a comparison",
    "Q_CRITERION": "The quote stated a rule (significance level, sample size), not a result",
    "Q_SAFETY_ONLY": "Every main goal was a safety count with nothing to meet",
    "Q_STOP_REASON": "The stop reason did not match the verdict",
    "Q_HEDGE": "The quote called the result a trend or not significant",
    "Q_CONTRADICTS": "The quote said the opposite of the verdict",
    "Q_NO_THRESHOLD": "One-group trial with no target rate stated",
    "C_REGISTRY_CONFLICT": "The registry's own main p-values were all 0.05 or higher",
    "Q_DIRECTION": "The registry number alone cannot show which group it favours",
    "Q_DEFINITION": "The quote was the registered description of the goal, not a result (v2.4)",
    "Q_RANGE": "The quoted range includes no difference (v2.4)",
}


def evidence_kind(r) -> str:
    seg, q = r.get("segment", ""), (r.get("quote") or "").lower()
    if seg.startswith("P") or seg.startswith("X."):
        return "a sentence from the results paper"
    if seg.startswith("R.why"):
        return "the registry's reason for stopping"
    if seg.startswith("R.result"):
        if re.match(r"^p-value", q):
            return "a registry p-value alone (the stored context shows the whole analysis)"
        if "% ci" in q:
            return "a registry estimate with its confidence range"
        if re.search(r"ratio|difference|odds|risk", q):
            return "a registry estimate without its range"
        return "other registry result text"
    return "other registry text"


def main():
    sel = {json.loads(x)["nct"] for x in (ROOT / "data" / "selection" / "selection-v1.jsonl").read_text().splitlines() if x.strip()}
    vj = json.loads((ROOT / "docs" / "data" / "verdicts.json").read_text())
    rows = [r for r in vj["rows"] if r["nct"] in sel]
    causes, codes = Counter(), Counter()
    for r in rows:
        if r["state"] == "NO_EVIDENCE":
            causes["No posted results and no results paper found"] += 1
            codes["NO_EVIDENCE"] += 1
        elif r["state"] == "RULED" and r["verdict"] == "UNCLEAR":
            causes[CAUSE.get(r["code"], "Other: " + r["code"])] += 1
            codes[r["code"]] += 1
    decided = [r for r in rows if r["state"] == "RULED" and r["verdict"] != "UNCLEAR"]
    met = [r for r in decided if r["verdict"] in ("MET", "STOPPED_EFFICACY")]
    out = {"contract": vj.get("contract"), "version": vj.get("version"), "judged": len(rows), "no_verdict": sum(causes.values()),
           "causes": dict(causes.most_common()), "codes": dict(codes.most_common()),
           "met_rests_on": dict(Counter(evidence_kind(r) for r in met).most_common()), "met_total": len(met),
           "decided_rests_on": dict(Counter(evidence_kind(r) for r in decided).most_common()), "decided_total": len(decided),
           "with_context": sum(1 for r in decided if r.get("context")),
           "direction_flagged": codes.get("Q_DIRECTION", 0)}
    (ROOT / "docs" / "data" / "unclear.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
