#!/usr/bin/env python3
"""Mutation testing for the contract: apply one textual change at a time to a copy of the contract and run the
direct-mode suite against it (tests/direct/common.py reads GFM_CONTRACT). A mutation is KILLED when at least one test
fails. M1 to M15 are the independent auditor's 15 mutations of 7 Dec 2026 (rewritten for v2.3 where the code moved);
M16 to M31 pin the v2.3 fixes; M32 to M53 pin the v2.4 fixes (second audit, 8 Dec 2026); M54 onwards pin the v2.4.1
fixes (third audit, 9 Dec 2026).

    python tools/mutate.py                       # all, on contracts/gen_for_med_v241.py -> eval/mutation-v2.4.1.json
    GFM_MUT_CONTRACT=contracts/gen_for_med_v24.py python tools/mutate.py  # on v2.4 -> eval/mutation-v2.4.json
    GFM_MUT_CONTRACT=contracts/gen_for_med.py python tools/mutate.py    # on v2.3 -> eval/mutation-v2.3.json
    python tools/mutate.py M1 M13                # some (nothing written)

Resumable: each result is appended to eval/mutation-<version>.partial.jsonl as it finishes, and a restarted full run
skips the mutations already there (same contract hash). The final JSON is written when every mutation has run.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = Path(os.environ.get("GFM_MUT_CONTRACT", str(ROOT / "contracts" / "gen_for_med_v241.py")))
if not CONTRACT.is_absolute():
    CONTRACT = ROOT / CONTRACT
SRC = CONTRACT.read_text()
V24 = 'VERSION = "gen-for-med v2.4' in SRC      # v2.4 and v2.4.1
V241 = 'VERSION = "gen-for-med v2.4.1' in SRC
TAG = "v2.4.1" if V241 else ("v2.4" if V24 else "v2.3")
PY = os.environ.get("GFM_PY", sys.executable)

MUTS = [
    ("M1 ellipsis pieces may be 1 word", "all(len(x) >= 2 for x in pieces)", "all(len(x) >= 1 for x in pieces)"),
    ("M2 ellipsis pieces in any order", "            k = t.find(nd, end)  # the nearest next piece", "            k = t.find(nd, 0)  # the nearest next piece"),
    ("M2b sentence finder ignores piece order", "        at = 0\n        for nd in needles:\n            k = t.find(nd, at)\n            if k < 0:\n                return False\n            at = k + 1",
     "        at = 0\n        for nd in needles:\n            k = t.find(nd, 0)\n            if k < 0:\n                return False\n            at = 0"),
    ("M3 quote words as a bag, not a sequence", "    return (\" \" + \" \".join(q) + \" \") in (\" \" + \" \".join(t) + \" \")", "    return set(q) <= set(t)"),
    ("M4 drop Q_HEDGE on the quote's sentence", "if v in (\"MET\", \"STOPPED_EFFICACY\") and ctx != qf and re.search(HEDGE_RE, ctx):", "if False:"),
    ("M5 drop C_REGISTRY_CONFLICT", "if v == \"MET\" and dsg == \"SUPERIORITY\" and facts.get(\"primary_p\")", "if False and facts.get(\"primary_p\")"),
    ("M6 drop Q_SECONDARY", "and re.search(SECONDARY_RE, ctx) and not re.search(PRIMARY_PHRASE, ctx):", "and False:"),
    ("M7 validators accept any verdict with the same design", "return mine.get(\"verdict\") == leader[\"verdict\"] and mine.get(\"design\") == leader[\"design\"]",
     "return mine.get(\"design\") == leader[\"design\"]"),
    ("M8 leader quote never re-checked", "    ans = {\"verdict\": leader[\"verdict\"], \"design\": leader[\"design\"], \"quote\": leader[\"quote\"]",
     "    return True\n    ans = {\"verdict\": leader[\"verdict\"], \"design\": leader[\"design\"], \"quote\": leader[\"quote\"]"),
    ("M9 family joins all analyses of a result", "m = re.match(r\"^(R\\.result\\.\\d+\\.analysis\\.\\d+)(\\.(estimate|method|comment))?$\", sid)",
     "m = re.match(r\"^(R\\.result\\.\\d+)\\.analysis\\.\\d+(\\.(estimate|method|comment))?$\", sid)"),
    ("M10 sentence window 6 sentences", "    for w in (1, 2):", "    for w in (1, 2, 3, 4, 5, 6):"),
    ("M10b sentence window 3 sentences", "    for w in (1, 2):", "    for w in (1, 2, 3):"),
    ("M11 drop Q_VALUES_ONLY", "if kind == \"PRIMARY_VALUE\" and v in (\"MET\", \"NOT_MET\", \"MIXED\") and dsg != \"SINGLE_ARM\":", "if False:"),
    ("M12 minimum quote length 1", "MIN_QUOTE, MAX_QUOTE = 12, 320", "MIN_QUOTE, MAX_QUOTE = 1, 320"),
    ("M13 OS alias back to any 'hazard ratio ... death'", "r\"(hazard ratio|\\bhr\\b)[^.;]{0,30}\\bdeath (from|due to|of) any cause\"",
     "r\"(hazard ratio|\\bhr\\b)[^.;]{0,20}\\bdeath\\b\""),
    ("M14 any paper sentence counts as primary", "    if re.search(PRIMARY_PHRASE, quote_f):\n        return True",
     "    if kind in (\"PAPER\", \"PAPER_TITLE\") or re.search(PRIMARY_PHRASE, quote_f):\n        return True"),
    ("M15 validators reject a leader FETCH_FAILED", "            return True  # nothing is written; the trials stay open", "            return False"),
    # ---- v2.3
    ("M16 ellipsis gap unlimited", "ELLIPSIS_GAP = 80", "ELLIPSIS_GAP = 100000"),
    ("M17 ellipsis gap may hold a negation", "            if k < 0 or k - end > max_gap or re.search(GAP_DENIAL_RE, t[end:k + 1]):",
     "            if k < 0 or k - end > max_gap:"),
    ("M18 ellipsis pieces across sentences", "            if any(_pieces_in(pieces, snt, ELLIPSIS_GAP) for snt in sentences(c[2])):",
     "            if _pieces_in(pieces, c[2], ELLIPSIS_GAP):"),
    ("M19 progression words do not block the weak survival aliases", "            if not_os and (k, i) in WEAK_ALIASES:", "            if False:"),
    ("M20 a failed model call is written as UNCLEAR again", "        if x[\"state\"] == \"RULED\" and not isinstance(answers.get(n), dict):",
     "        if False:"),
    ("M21 NOT_ELIGIBLE / NOT_FOUND / NO_ANSWER written", "        if t[\"state\"] not in STORED:", "        if False:"),
    ("M22 an UNCLEAR reopen replaces a decided verdict", "        kept = decided_now and not decided_new", "        kept = False"),
    ("M23 reopen needs no new registry update", "            if not str(t[\"facts\"].get(\"last_update\", \"\")) > str(cur.get(\"registry_last_update\", \"\")):",
     "            if False:"),
    ("M24 reopen page need not name the trial", "            if \"X.extra\" not in (t.get(\"segment_ids\") or []):", "            if False:"),
    ("M25 reopen limit per trial, not per account", "        cnt, last = rec.get(\"reopeners\", {}).get(self._me(), [0, 0])",
     "        cnt, last = rec.get(\"reopens\", 0), 0"),
    ("M26 the same page may be used twice", "        if extra_url and extra_url in rec.get(\"urls\", []):", "        if False:"),
    ("M27 drop the hazard-ratio direction check", "    if v in (\"MET\", \"STOPPED_EFFICACY\") and against_direction(seg, segs):", "    if False:"),
    ("M28 validators ignore the stored context", "            and r[\"context\"] == leader.get(\"context\", \"\"))", "            and True)"),
    ("M29 a validator without an answer confirms anything", "        return leader[\"verdict\"] == \"UNCLEAR\" and canon_json(mine[\"facts\"]) == canon_json(leader[\"facts\"])",
     "        return True"),
    ("M30 check_preview ignores the month", "\"eligibility\": eligibility(f, ym_of(int(self.clock))) or \"OK\"", "\"eligibility\": eligibility(f) or \"OK\""),
    ("M31 plain rule reads only 3 analyses", "        for a in (pres[0].get(\"analyses\") or []):  # v2.3", "        for a in (pres[0].get(\"analyses\") or [])[:3]:  # v2.3"),
]

# v2.4 moved the code of three v2.3 mutations: the same mutation, the new text
V24_SAME = {
    "M22": ("        kept = (decided_now and not decided_new) or (decided_new and bool(keep_why))", "        kept = (decided_new and bool(keep_why))"),
    "M23": ("        elif not str(t[\"facts\"].get(\"last_update\", \"\")) > str(cur.get(\"registry_last_update\", \"\")):", "        elif False:"),
    "M26": ("        if extra_url and key in rec.get(\"urls\", []):", "        if False:"),
}
V24_MUTS = [
    ("M32 reopen link keeps its query string", "    u = url.split(\"#\")[0].split(\"?\")[0]", "    u = url.split(\"#\")[0]"),
    ("M33 reopen link keeps its fragment", "    u = url.split(\"#\")[0].split(\"?\")[0]", "    u = url.split(\"?\")[0]"),
    ("M34 reopen link case matters", "    return \"https://\" + host.lower() + path.lower()", "    return \"https://\" + host.lower() + path"),
    ("M35 reopen link trailing slash matters", "    path = re.sub(r\"/+\", \"/\", \"/\" + path).rstrip(\"/\")", "    path = re.sub(r\"/+\", \"/\", \"/\" + path)"),
    ("M36 used-page check compares the raw link", "        if extra_url and key in rec.get(\"urls\", []):", "        if extra_url and extra_url in rec.get(\"urls\", []):"),
    ("M37 fetch drops the query string too", "    return url.split(\"#\")[0] if isinstance(url, str) else \"\"", "    return url.split(\"#\")[0].split(\"?\")[0] if isinstance(url, str) else \"\""),
    ("M38 a reopen page need not carry the new reading", "            if extra_url and not t.get(\"new_source\"):", "            if False:"),
    ("M39 new page counts even when its words are already in the record",
     "    return locate(t.get(\"quote\", \"\"), \"\", [sg for sg in segs if sg[0] != \"X.extra\"]) is None", "    return True"),
    ("M40 validators do not check the new-page flag",
     "            if lt[\"state\"] == \"RULED\" and lt.get(\"new_source\", False) != rests_on_new_page(lt, own[\"segs\"]):", "            if False:"),
    ("M41 registry reopen on unchanged text replaces the verdict", "                if not (fresh or changed):", "                if False:"),
    ("M42 _store ignores 'no new substance'", "        kept = (decided_now and not decided_new) or (decided_new and bool(keep_why))", "        kept = decided_now and not decided_new"),
    ("M43 reopen reads the stored record twice", "self._store(t, \"REOPEN\", now, fetched_url, rec=rec, keep_why=why, page_key=key)",
     "self._store(t, \"REOPEN\", now, fetched_url, keep_why=why, page_key=key)"),
    ("M44 forecast board reads a trial once per forecast", "                if f[\"nct\"] not in seen:", "                if True:"),
    ("M45 drop Q_DEFINITION", "    if kind in (\"PRIMARY_REGISTERED\", \"TITLE\", \"STATUS\", \"DESIGN\") and v in (\"MET\", \"NOT_MET\", \"MIXED\"):", "    if False:"),
    ("M46 drop Q_RANGE", "    if v == \"MET\" and dsg == \"SUPERIORITY\" and range_includes_null(seg, q, segs):", "    if False:"),
    ("M47 range check fires when any interval includes no difference", "    return bool(iv) and all(lo <= null <= hi for lo, hi, null in iv)",
     "    return bool(iv) and any(lo <= null <= hi for lo, hi, null in iv)"),
    ("M48 a bound equal to no difference counts as excluding it", "    return bool(iv) and all(lo <= null <= hi for lo, hi, null in iv)",
     "    return bool(iv) and all(lo < null < hi for lo, hi, null in iv)"),
    ("M49 range check reads 90% intervals", "        if float(m.group(1)) < 95:", "        if float(m.group(1)) < 0:"),
    ("M50 range check ignores the registry estimate", "        text += \" ; \" + next((sg[2] for sg in segs if sg[0] == fam + \".estimate\"), \"\")", "        text += \"\""),
    ("M51 differences use 1 as no difference", "        null = 1.0 if (max(r) if r else -1) > (max(d) if d else -1) else 0.0", "        null = 1.0"),
    ("M52 drop the per-account forecast cap", "        if mine >= MAX_FORECASTS_PER_ACCOUNT:", "        if False:"),
    ("M53 forecasts per account never counted", "        self.forecasters[me] = u256(mine + 1)", "        self.forecasters[me] = u256(mine)"),
]
# v2.4.1 moved the code of five v2.4 mutations
V241_SAME = {
    "M34": ("    path = (\"/\" + \"/\".join(parts)).lower()", "    path = (\"/\" + \"/\".join(parts))"),
    "M35": ("        elif seg not in (\"\", \".\"):", "        elif seg != \".\":"),
    "M45": ("    if (kind in (\"PRIMARY_REGISTERED\", \"TITLE\", \"STATUS\", \"DESIGN\") or re.match(r\"^R\\.result\\.\\d+$\", seg[0])) and v in (\"MET\", \"NOT_MET\", \"MIXED\"):",
            "    if False:"),
    "M46": ("    if v in (\"MET\", \"STOPPED_EFFICACY\") and dsg == \"SUPERIORITY\" and (range_includes_null(seg, q, segs)",
            "    if False and (range_includes_null(seg, q, segs)"),
    "M49": ("        if lvl < 95:", "        if lvl < 0:"),
}
V241_MUTS = [
    ("M54 dot segments kept", "        if seg == \"..\":\n            if parts:\n                parts.pop()", "        if False:\n            if parts:\n                parts.pop()"),
    ("M55 '..' kept as a segment", "            if parts:\n                parts.pop()", "            parts.append(seg)"),
    ("M56 PMC copies not merged", "    if pmc:  # v2.4.1", "    if False:  # v2.4.1"),
    ("M57 PubMed record addresses not merged", "        if m:  # v2.4.1", "        if False:  # v2.4.1"),
    ("M58 BioC address not a PubMed record", "r\"^/research/bionlp/restful/pubmed\\.cgi/bioc_(?:json|xml)/(\\d+)(?:/(?:unicode|ascii))?$\"", "r\"^/never$\""),
    ("M59 earlier reopen quotes not compared",
     "            elif extra_url and any(same_words(t.get(\"quote\", \"\"), q) for q in rec.get(\"quotes\", []) + ([cur.get(\"quote\", \"\")] if cur.get(\"segment\") == \"X.extra\" else [])):",
     "            elif False:"),
    ("M60 reopen quotes never remembered", "            if decided_new and t.get(\"segment\") == \"X.extra\":  # v2.4.1", "            if False:  # v2.4.1"),
    ("M61 same_words compares exact strings only",
     "    return bool(ta) and bool(tb) and ((\" \" + ta + \" \") in (\" \" + tb + \" \") or (\" \" + tb + \" \") in (\" \" + ta + \" \"))",
     "    return bool(a) and a == b"),
    ("M62 Q_DEFINITION misses the results header", " or re.match(r\"^R\\.result\\.\\d+$\", seg[0])) and v in (\"MET\", \"NOT_MET\", \"MIXED\"):",
     ") and v in (\"MET\", \"NOT_MET\", \"MIXED\"):"),
    ("M63 Q_RANGE skips STOPPED_EFFICACY", "    if v in (\"MET\", \"STOPPED_EFFICACY\") and dsg == \"SUPERIORITY\" and (range_includes_null(seg, q, segs)",
     "    if v == \"MET\" and dsg == \"SUPERIORITY\" and (range_includes_null(seg, q, segs)"),
    ("M64 intervals without 'CI' ignored", "    for m in re.finditer(NAMED_EST_RE, t):", "    for m in re.finditer(r\"(?!x)x\", t):"),
    ("M65 'CI' after the numbers ignored", "    for m in re.finditer(CI_AFTER_RE, t):", "    for m in re.finditer(r\"(?!x)x\", t):"),
    ("M66 '95 percent' not read", "    t = re.sub(r\"(?i)(\\d) ?per ?cent\\b\", r\"\\1%\", t)", "    t = t"),
    ("M67 measure must be named within 90 characters", "        add(float(m.group(1)), float(m.group(2)), float(m.group(3)), m.start(), 150)",
     "        add(float(m.group(1)), float(m.group(2)), float(m.group(3)), m.start(), 90)"),
    ("M68 no per-trial reopen cap", "        if rec.get(\"reopens\", 0) >= MAX_REOPENS_PER_TRIAL:", "        if False:"),
    ("M69 context falls back to the head of the page", "        txt = txt or window_of(seg[2], quote)", "        txt = txt or seg[2]"),
    ("M70 a MET ignores the other primary results' ranges", "or (v == \"MET\" and primary_ranges_include_null(segs))):", "or False):"),
    ("M71 all-primaries rule also judges non-inferiority analyses",
     "        if re.search(r\"(?i)non_?inferiority|equivalence\", meth):\n            continue", "        if False:\n            continue"),
    ("M72 a MET may rest on an analysis that calls itself nominal",
     "    if v in (\"MET\", \"MIXED\") and fam.startswith(\"R.result.\") and \".analysis.\" in fam and re.search(NOMINAL_RE, fold(family_text(fam, segs))):",
     "    if False:"),
    ("M73 'nominal significance level' counts as a nominal analysis", "NOMINAL_RE = (r\"\\bnominal (p\\b|", "NOMINAL_RE = (r\"\\bnominal|(p\\b|"),
]
if V24:
    MUTS = [(name, *V24_SAME[name.split()[0]]) if name.split()[0] in V24_SAME else (name, old, new) for name, old, new in MUTS] + V24_MUTS
if V241:
    MUTS = [(name, *V241_SAME[name.split()[0]]) if name.split()[0] in V241_SAME else (name, old, new) for name, old, new in MUTS] + V241_MUTS


def main():
    only = sys.argv[1:]
    sha = hashlib.sha256(SRC.encode()).hexdigest()
    part = ROOT / "eval" / f"mutation-{TAG}.partial.jsonl"
    done = {}
    if not only and part.exists():
        for line in part.read_text().splitlines():
            x = json.loads(line)
            if x.get("contract_sha256") == sha:
                done[x["mutation"]] = x
    rows = []
    tmp = Path(tempfile.mkdtemp(prefix="gfm-mut-"))
    for name, old, new in MUTS:
        tag = name.split()[0]
        if only and tag not in only:
            continue
        if name in done:
            rows.append({k: v for k, v in done[name].items() if k != "contract_sha256"})
            print("already done:", rows[-1], flush=True)
            continue
        n = SRC.count(old)
        if n != 1:
            row = {"mutation": name, "result": f"SKIP (pattern found {n} times)"}
        else:
            p = tmp / f"{tag}.py"
            p.write_text(SRC.replace(old, new))
            env = dict(os.environ, GFM_CONTRACT=str(p))
            r = subprocess.run([PY, "-m", "pytest", "tests/direct", "-q", "-x", "--no-header"], cwd=ROOT, env=env,
                               capture_output=True, text=True)
            failed = [line.split(" ")[1] for line in r.stdout.splitlines() if line.startswith("FAILED")]
            row = {"mutation": name, "result": "KILLED" if r.returncode else "SURVIVED", "killed_by": failed[0] if failed else ""}
        rows.append(row)
        print(row, flush=True)
        if not only:
            with open(part, "a") as fh:
                fh.write(json.dumps(dict(row, contract_sha256=sha)) + "\n")
    out = ROOT / "eval" / f"mutation-{TAG}.json"
    if not only:
        out.write_text(json.dumps({"contract": str(CONTRACT.relative_to(ROOT)), "contract_sha256": sha, "rows": rows,
                                   "killed": sum(r["result"] == "KILLED" for r in rows), "total": len(rows)}, indent=1))
        part.unlink()
    print(sum(r["result"] == "KILLED" for r in rows), "of", len(rows), "killed")


if __name__ == "__main__":
    main()
