#!/usr/bin/env python3
"""Accuracy against the frozen hand labels (eval/handcheck-final-v1.csv): the validators (contract v2, run full-v2)
and the plain p < 0.05 rule (registry column `naive` of the frozen selection), on the same 60 trials.

    python3 tools/accuracy.py [run-tags]       # default full-v2,full-v2s5; writes eval/ACCURACY.md and docs/data/accuracy.json

Definitions (DESIGN.md section 8):
- coverage: share of the 60 where the method gives a verdict (validators: RULED and not UNCLEAR; plain rule: not VOID);
- exact: the method's verdict equals the hand verdict, over the trials it covers;
- MET vs not-MET: MET and STOPPED_EFFICACY are "met"; NOT_MET, MIXED and the other STOPPED_* are "not met"; computed
  where both the method and the hand label give a verdict (hand UNCLEAR is left out);
- end to end: over all 60, an abstention counts as wrong unless the hand label is UNCLEAR too.
Wilson 95% intervals throughout. We are not clinicians.
"""
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MET_LIKE = {"MET", "STOPPED_EFFICACY"}
DESIGN = {"superiority": "SUPERIORITY", "non-inferiority": "NON_INFERIORITY", "single-arm": "SINGLE_ARM", "other": "OTHER"}


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(p, 3), round(max(0, c - h), 3), round(min(1, c + h), 3)]


def ratio(k, n):
    return {"k": k, "n": n, "wilson": wilson(k, n)}


def binary(v):
    if v in MET_LIKE:
        return "met"
    if v in ("NOT_MET", "MIXED", "STOPPED_FUTILITY", "STOPPED_SAFETY", "STOPPED_OTHER"):
        return "not_met"
    return None


def validators(tags):
    """Verdicts read back from every contract of the named runs (docs/data/verdicts.json, built by tools/site_data.py
    from the contracts themselves, so a slow transaction that finished after its chunk ended still counts). Only rows
    judged by the current contract code are used."""
    code_sha = json.loads((ROOT / "examples" / f"run-{tags[0]}.json").read_text())["code_sha256"]
    out = {}
    for r in json.loads((ROOT / "docs" / "data" / "verdicts.json").read_text())["rows"]:
        if r.get("run") in tags and r.get("code_sha256") == code_sha:
            out[r["nct"]] = {"verdict": r["verdict"] if r["state"] == "RULED" else r["state"], "design": r.get("design", ""),
                             "code": r.get("code", ""), "tx": "", "contract": r.get("contract", "")}
    return out, code_sha


def score(name, rows, get):
    cov = [r for r in rows if get(r) not in (None, "UNCLEAR", "VOID", "NO_EVIDENCE", "NOT_ELIGIBLE", "NOT_FOUND", "MISSING")]
    exact = sum(get(r) == r["hand"] for r in cov)
    bin_rows = [r for r in cov if binary(get(r)) and binary(r["hand"])]
    bok = sum(binary(get(r)) == binary(r["hand"]) for r in bin_rows)
    e2e = sum((get(r) == r["hand"]) or (get(r) in ("UNCLEAR", "VOID", "NO_EVIDENCE") and r["hand"] == "UNCLEAR") for r in rows)
    tp = sum(binary(get(r)) == "met" and binary(r["hand"]) == "met" for r in bin_rows)
    fn = sum(binary(get(r)) == "not_met" and binary(r["hand"]) == "met" for r in bin_rows)
    tn = sum(binary(get(r)) == "not_met" and binary(r["hand"]) == "not_met" for r in bin_rows)
    fp = sum(binary(get(r)) == "met" and binary(r["hand"]) == "not_met" for r in bin_rows)
    hand_met = sum(binary(r["hand"]) == "met" for r in rows)
    hand_not = sum(binary(r["hand"]) == "not_met" for r in rows)
    return {"method": name, "coverage": ratio(len(cov), len(rows)), "exact_when_answering": ratio(exact, len(cov)),
            "met_vs_not_when_answering": ratio(bok, len(bin_rows)), "end_to_end_exact": ratio(e2e, len(rows)),
            "met_sensitivity_when_answering": ratio(tp, tp + fn), "met_specificity_when_answering": ratio(tn, tn + fp),
            "hand_met_found": ratio(tp, hand_met), "hand_not_met_found": ratio(tn, hand_not)}


def main():
    tags = (sys.argv[1] if len(sys.argv) > 1 else "full-v2,full-v2s5").split(",")
    tag = ",".join(tags)
    hand = list(csv.DictReader(open(ROOT / "eval" / "handcheck-final-v1.csv")))
    strata = {r["nct"]: r["stratum"] for r in csv.DictReader(open(ROOT / "eval" / "handcheck-draft-v1.csv"))}
    sel = {json.loads(x)["nct"]: json.loads(x) for x in (ROOT / "data" / "selection" / "selection-v1.jsonl").read_text().splitlines() if x.strip()}
    val, code_sha = validators(tags)
    rows = []
    for h in hand:
        n = h["nct"]
        v = val.get(n, {"verdict": "MISSING"})
        rows.append({"nct": n, "stratum": strata.get(n, "?"), "hand": h["verdict"], "hand_design": DESIGN.get(h["design"].lower(), h["design"]),
                     "validators": v["verdict"], "validators_design": v.get("design", ""), "code": v.get("code", ""), "tx": v.get("tx", ""),
                     "naive": sel[n]["naive"], "naive_p": sel[n]["p"]})
    missing = [r["nct"] for r in rows if r["validators"] == "MISSING"]
    res = {"run": tag, "contract_code_sha256": code_sha, "n": len(rows), "missing_from_run": missing,
           "validators": score("validators (contract v2)", [r for r in rows if r["validators"] != "MISSING"], lambda r: r["validators"]),
           "plain_rule": score("plain p<0.05 rule", rows, lambda r: r["naive"]),
           "plain_rule_same_trials": score("plain p<0.05 rule", [r for r in rows if r["validators"] != "MISSING"], lambda r: r["naive"]),
           "design_agreement": ratio(sum(r["validators_design"] == r["hand_design"] for r in rows if r["validators"] not in ("MISSING", "UNCLEAR", "NO_EVIDENCE", "NOT_ELIGIBLE")),
                                     sum(1 for r in rows if r["validators"] not in ("MISSING", "UNCLEAR", "NO_EVIDENCE", "NOT_ELIGIBLE"))),
           "confusion_validators": {f"{h}->{v}": c for (h, v), c in sorted(Counter((r["hand"], r["validators"]) for r in rows).items())},
           "confusion_plain_rule": {f"{h}->{v}": c for (h, v), c in sorted(Counter((r["hand"], r["naive"]) for r in rows).items())},
           "unclear_codes": dict(Counter(r["code"] for r in rows if r["validators"] == "UNCLEAR")), "per_stratum": {}, "rows": rows}
    by = defaultdict(list)
    for r in rows:
        by[r["stratum"]].append(r)
    for s, rs in by.items():
        ok = [r for r in rs if r["validators"] != "MISSING"]
        res["per_stratum"][s] = {"n": len(rs), "validators": score("validators", ok, lambda r: r["validators"]) if ok else None,
                                 "plain_rule": score("plain rule", rs, lambda r: r["naive"])}
    (ROOT / "docs" / "data" / "accuracy.json").write_text(json.dumps(res, indent=1))
    write_md(res)
    v, p = res["validators"], res["plain_rule_same_trials"]
    print(json.dumps({"n": len(rows) - len(missing), "validators": {k: v[k]["wilson"] for k in ("coverage", "exact_when_answering", "met_vs_not_when_answering", "end_to_end_exact")},
                      "plain": {k: p[k]["wilson"] for k in ("coverage", "exact_when_answering", "met_vs_not_when_answering", "end_to_end_exact")}}))


def pct(x):
    if not x or x["n"] == 0:
        return "n/a"
    w = x["wilson"]
    return f"{x['k']}/{x['n']} = {100 * w[0]:.0f}% (95% CI {100 * w[1]:.0f}-{100 * w[2]:.0f})"


def write_md(res):
    v, p = res["validators"], res["plain_rule_same_trials"]
    L = ["# Accuracy against the hand-checked set (v1)", "",
         f"Run `{res['run']}`, contract code sha256 `{res['contract_code_sha256'][:16]}` (version v2, rulebook v2). Hand labels frozen in commit "
         "4b4c47b before this comparison. 60 trials drawn to over-sample hard cases, so these numbers are for hard cases, not for an average trial. "
         "We are not clinicians.", ""]
    if res["missing_from_run"]:
        L += [f"Not yet judged in the run: {len(res['missing_from_run'])} trials ({', '.join(res['missing_from_run'])}); numbers below use the judged ones.", ""]
    L += ["| measure | validators | plain p<0.05 rule (same trials) |", "|---|---|---|"]
    for k, lab in (("coverage", "coverage (gives a verdict)"), ("exact_when_answering", "exact verdict, when it answers"),
                   ("met_vs_not_when_answering", "MET vs not-MET, when it answers"), ("end_to_end_exact", "exact over all (abstaining counts wrong unless hand says UNCLEAR)"),
                   ("met_sensitivity_when_answering", "MET sensitivity, when it answers"), ("met_specificity_when_answering", "MET specificity, when it answers"),
                   ("hand_met_found", "hand-MET trials it calls met"), ("hand_not_met_found", "hand not-MET trials it calls not met")):
        L.append(f"| {lab} | {pct(v[k])} | {pct(p[k])} |")
    L += ["", f"Design agreement (validators, when answering): {pct(res['design_agreement'])}.", "",
          "The plain rule can only say MET or NOT_MET, so its exact score is capped on trials whose true verdict is MIXED, STOPPED_* or UNCLEAR.", "",
          "## Per stratum", "", "| stratum | n | validators coverage | validators exact | plain coverage | plain exact |", "|---|---|---|---|---|---|"]
    for s, x in res["per_stratum"].items():
        vv = x["validators"]
        L.append(f"| {s} | {x['n']} | {pct(vv['coverage']) if vv else 'n/a'} | {pct(vv['exact_when_answering']) if vv else 'n/a'} | "
                 f"{pct(x['plain_rule']['coverage'])} | {pct(x['plain_rule']['exact_when_answering'])} |")
    L += ["", "## Every trial", "", "| nct | stratum | hand | validators | code | plain rule (p) |", "|---|---|---|---|---|---|"]
    for r in res["rows"]:
        L.append(f"| {r['nct']} | {r['stratum']} | {r['hand']} | {r['validators']} | {r['code']} | {r['naive']} ({r['naive_p']}) |")
    L += ["", "Confusion (hand -> validators): " + ", ".join(f"{k}: {c}" for k, c in res["confusion_validators"].items()), "",
          "Confusion (hand -> plain rule): " + ", ".join(f"{k}: {c}" for k, c in res["confusion_plain_rule"].items()), ""]
    (ROOT / "eval" / "ACCURACY.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
