#!/usr/bin/env python3
"""How often the validators agree with an independent AI reference, on two sets, from the ONE canonical contract.

    python3 tools/accuracy.py        # reads docs/data/verdicts.json (tools/readback.py); writes docs/data/accuracy.json and eval/ACCURACY.md

Reference sets (labels by AI agents, not clinicians; see eval/AGREEMENT.md and eval/heldout/AGREEMENT-heldout-v1.md):
- HELD-OUT (the headline): 60 trials drawn by tools/heldout.py with the development set's strata; labels frozen and
  pushed (commit 55756a5, 7 Dec 06:28:49 UTC) before the final contract read any of them; no one writing a rule saw a
  held-out label. Not held out from development runs: all 1,000 trials were read by contract v2.1, and 10 of these 60
  were in the v2.2 re-run whose UNCLEAR reason codes drove the v2.2 matcher fixes (validators 5/10 on those, 31/45 on
  the rest; audit 2, finding 4).
- DEVELOPMENT: the first 60 trials (eval/handcheck-final-v1.csv); rulebook v2 and contract v2 to v2.2 were tuned on
  them, so their numbers flatter the validators. Shown for comparison only.

Measures (DESIGN.md section 8; Wilson 95% intervals):
- headline, MET vs not-MET end to end: over the trials whose reference label is decided (not UNCLEAR), is the method's
  met / not-met call right? An abstention (validators: UNCLEAR or no evidence; plain rule: no p-value) counts as wrong.
  met = MET or STOPPED_EFFICACY; not met = NOT_MET, MIXED, STOPPED_FUTILITY, STOPPED_SAFETY, STOPPED_OTHER.
- both error types: reference-MET trials the method calls met (found) or not met; reference not-met trials it calls met.
- "missed its goal" = NOT_MET, MIXED, STOPPED_FUTILITY or STOPPED_SAFETY (STOPPED_OTHER says nothing about efficacy).
- abstention by reference label (how often the validators say nothing on MET vs not-met trials).
- exact 8-class verdict (secondary: the plain rule can only say MET or NOT_MET, so it cannot win this one).
"""
import csv
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MET = {"MET", "STOPPED_EFFICACY"}
NOT = {"NOT_MET", "MIXED", "STOPPED_FUTILITY", "STOPPED_SAFETY", "STOPPED_OTHER"}
MISSED = {"NOT_MET", "MIXED", "STOPPED_FUTILITY", "STOPPED_SAFETY"}
ABSTAIN = {"UNCLEAR", "NO_EVIDENCE", "VOID", "MISSING", "NOT_ELIGIBLE", "NOT_FOUND"}
SETS = {"heldout": ("eval/heldout/handcheck-heldout-v1.csv", "Held-out set (60; labels never seen when writing rules)"),
        "development": ("eval/handcheck-final-v1.csv", "Development set (60, used to tune the rules)")}


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(p, 3), round(max(0, c - h), 3), round(min(1, c + h), 3)]


def R(k, n):
    return {"k": k, "n": n, "wilson": wilson(k, n)}


def b(v):
    return "met" if v in MET else ("not" if v in NOT else None)


def score(rows, get):
    dec = [r for r in rows if b(r["ref"])]
    e2e = sum(b(get(r)) == b(r["ref"]) for r in dec)
    ref_met = [r for r in rows if r["ref"] in MET]
    ref_not = [r for r in rows if r["ref"] in NOT]
    ref_missed = [r for r in rows if r["ref"] in MISSED]
    answered = [r for r in rows if get(r) not in ABSTAIN]
    ans_dec = [r for r in answered if b(get(r)) and b(r["ref"])]
    return {
        "met_vs_not_end_to_end": R(e2e, len(dec)),
        "met_vs_not_when_answering": R(sum(b(get(r)) == b(r["ref"]) for r in ans_dec), len(ans_dec)),
        "coverage": R(len(answered), len(rows)),
        "ref_met_called_met": R(sum(b(get(r)) == "met" for r in ref_met), len(ref_met)),
        "ref_met_called_not_met": R(sum(b(get(r)) == "not" for r in ref_met), len(ref_met)),
        "ref_met_no_answer": R(sum(get(r) in ABSTAIN for r in ref_met), len(ref_met)),
        "ref_not_met_called_met": R(sum(b(get(r)) == "met" for r in ref_not), len(ref_not)),
        "ref_not_met_called_not_met": R(sum(b(get(r)) == "not" for r in ref_not), len(ref_not)),
        "ref_not_met_no_answer": R(sum(get(r) in ABSTAIN for r in ref_not), len(ref_not)),
        "missed_goal_called_met": R(sum(b(get(r)) == "met" for r in ref_missed), len(ref_missed)),
        "missed_goal_answered": sum(get(r) not in ABSTAIN for r in ref_missed),
        "exact_8_class_end_to_end": R(sum(get(r) == r["ref"] or (get(r) in ABSTAIN and r["ref"] == "UNCLEAR") for r in rows), len(rows)),
        "exact_when_answering": R(sum(get(r) == r["ref"] for r in answered), len(answered)),
    }


def paired(rows) -> dict:
    """Audit 3 (finding 12): on the same trials (decided reference label), how often the validators were right where the
    plain rule was wrong, and the reverse; exact two-sided McNemar test (binomial on the discordant pairs, p = 1/2)."""
    dec = [r for r in rows if b(r["ref"])]
    v_only = sum(b(r["validators"]) == b(r["ref"]) and b(r["plain"]) != b(r["ref"]) for r in dec)
    p_only = sum(b(r["plain"]) == b(r["ref"]) and b(r["validators"]) != b(r["ref"]) for r in dec)
    n, k = v_only + p_only, min(v_only, p_only)
    pv = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0
    return {"trials": len(dec), "validators_right_rule_wrong": v_only, "rule_right_validators_wrong": p_only,
            "both_right": sum(b(r["validators"]) == b(r["ref"]) and b(r["plain"]) == b(r["ref"]) for r in dec),
            "both_wrong": sum(b(r["validators"]) != b(r["ref"]) and b(r["plain"]) != b(r["ref"]) for r in dec),
            "exact_mcnemar_p": round(pv, 4)}


def one_set(key, ver, sel):
    path, title = SETS[key]
    ref = list(csv.DictReader(open(ROOT / path)))
    rows = []
    for h in ref:
        n = h["nct"]
        v = ver.get(n)
        val = "MISSING" if v is None else (v["verdict"] if v["state"] == "RULED" else v["state"])
        rows.append({"nct": n, "ref": h["verdict"].strip().upper(), "ref_design": h["design"].strip().upper().replace("-", "_"),
                     "validators": val, "validators_design": (v or {}).get("design", ""), "code": (v or {}).get("code", ""),
                     "plain": sel[n]["naive"], "plain_p": sel[n]["p"], "chain_plain": (v or {}).get("naive", "")})
    missing = [r["nct"] for r in rows if r["validators"] == "MISSING"]
    dec_val = [r for r in rows if r["validators"] not in ABSTAIN]
    return {"title": title, "reference_file": path, "n": len(rows), "missing_from_record": missing,
            "reference_labels": dict(Counter(r["ref"] for r in rows)),
            "validators": score(rows, lambda r: r["validators"]), "plain_rule": score(rows, lambda r: r["plain"]),
            "design_agreement_when_answering": R(sum(r["validators_design"] == r["ref_design"] for r in dec_val), len(dec_val)),
            "plain_rule_differs_on_chain": [r["nct"] for r in rows if r["chain_plain"] and r["chain_plain"] != r["plain"]],
            "unclear_codes": dict(Counter(r["code"] for r in rows if r["validators"] == "UNCLEAR")),
            "paired": paired(rows), "rows": rows}


def stability(ver):
    """Run-to-run: the development 60 as judged by v2.2 (commit cd93cc9, docs/data/verdicts.json then) vs v2.3 now."""
    old_path = ROOT / "eval" / "verdicts-dev60-v22.json"
    if not old_path.exists():
        return None
    old = json.loads(old_path.read_text())
    same = [n for n, lab in old.items() if n in ver and (ver[n]["verdict"] if ver[n]["state"] == "RULED" else ver[n]["state"]) == lab]
    return {"compared": len(old), "identical": len(same), "changed": sorted(set(old) - set(same)), "note": "v2.2 (models asked again) vs v2.3"}


def pct(x):
    if not x or not x["n"]:
        return "n/a"
    w = x["wilson"]
    return f"{x['k']}/{x['n']} = {100 * w[0]:.0f}% ({100 * w[1]:.0f}-{100 * w[2]:.0f})"


def main():
    sel = {json.loads(x)["nct"]: json.loads(x) for x in (ROOT / "data" / "selection" / "selection-v1.jsonl").read_text().splitlines() if x.strip()}
    vj = json.loads((ROOT / "docs" / "data" / "verdicts.json").read_text())
    ver = {r["nct"]: r for r in vj["rows"]}
    out = {"contract": vj.get("contract"), "version": vj.get("version"), "sets": {k: one_set(k, ver, sel) for k in SETS}, "stability": stability(ver)}
    (ROOT / "docs" / "data" / "accuracy.json").write_text(json.dumps(out, indent=1))
    L = ["# How often the validators agree with an independent AI reference", "",
         f"One contract, one version for every trial: `{out['contract']}` ({out['version']}). Reference labels were made by AI agents "
         "(two blind passes and an adjudicator per set), not by clinicians; on the held-out set both passes and the adjudicator were "
         "the same model (claude-opus-5-5), so their agreement may be higher than two independent people would reach. Built by "
         "`tools/accuracy.py`. Wilson 95% intervals in brackets.", ""]
    for k, s in out["sets"].items():
        v, p = s["validators"], s["plain_rule"]
        L += [f"## {s['title']}", "", f"Reference labels: {s['reference_labels']}. Not in the record: {s['missing_from_record'] or 'none'}.", "",
              "| measure | validators | plain p < 0.05 rule |", "|---|---|---|",
              f"| **met vs not met, end to end** (decided reference labels; no answer counts as wrong) | **{pct(v['met_vs_not_end_to_end'])}** | **{pct(p['met_vs_not_end_to_end'])}** |",
              f"| met vs not met, when it answers | {pct(v['met_vs_not_when_answering'])} | {pct(p['met_vs_not_when_answering'])} |",
              f"| gives an answer at all | {pct(v['coverage'])} | {pct(p['coverage'])} |",
              f"| reference-MET trials called met (found) | {pct(v['ref_met_called_met'])} | {pct(p['ref_met_called_met'])} |",
              f"| reference-MET trials called not met (wrong) | {pct(v['ref_met_called_not_met'])} | {pct(p['ref_met_called_not_met'])} |",
              f"| reference-MET trials with no answer | {pct(v['ref_met_no_answer'])} | {pct(p['ref_met_no_answer'])} |",
              f"| reference not-met trials called met (wrong) | {pct(v['ref_not_met_called_met'])} | {pct(p['ref_not_met_called_met'])} |",
              f"| reference not-met trials with no answer | {pct(v['ref_not_met_no_answer'])} | {pct(p['ref_not_met_no_answer'])} |",
              f"| trials that missed their goal called met (of those it answered: validators {v['missed_goal_answered']}, plain {p['missed_goal_answered']}) | {pct(v['missed_goal_called_met'])} | {pct(p['missed_goal_called_met'])} |",
              f"| exact verdict (8 kinds), end to end | {pct(v['exact_8_class_end_to_end'])} | {pct(p['exact_8_class_end_to_end'])} |",
              f"| exact verdict, when it answers | {pct(v['exact_when_answering'])} | {pct(p['exact_when_answering'])} |", "",
              f"Paired, on the same {s['paired']['trials']} trials: validators right and plain rule wrong {s['paired']['validators_right_rule_wrong']} times, "
              f"the reverse {s['paired']['rule_right_validators_wrong']} times (exact McNemar p = {s['paired']['exact_mcnemar_p']}).", "",
              f"Design agreement (validators, when answering): {pct(s['design_agreement_when_answering'])}. "
              f"Why the validators said nothing: {s['unclear_codes']}.", "",
              "| nct | reference | validators | reason code | plain rule (p) |", "|---|---|---|---|---|"]
        L += [f"| {r['nct']} | {r['ref']} | {r['validators']} | {r['code']} | {r['plain']} ({r['plain_p']}) |" for r in s["rows"]]
        L.append("")
    st = out["stability"]
    if st:
        L += ["## Run-to-run stability (development 60)", "", f"v2.2 vs v2.3: {st['identical']} of {st['compared']} identical; changed: {', '.join(st['changed'])}.", ""]
    (ROOT / "eval" / "ACCURACY.md").write_text("\n".join(L))
    for k, s in out["sets"].items():
        print(k, s["paired"], "validators", pct(s["validators"]["met_vs_not_end_to_end"]), "plain", pct(s["plain_rule"]["met_vs_not_end_to_end"]),
              "| abstain MET", pct(s["validators"]["ref_met_no_answer"]), "not-met", pct(s["validators"]["ref_not_met_no_answer"]))


if __name__ == "__main__":
    main()
