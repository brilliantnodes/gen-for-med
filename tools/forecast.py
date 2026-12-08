#!/usr/bin/env python3
"""The sealed forecast board, v2 (audit C2): base-rate probabilities for ongoing cancer trials with no published or
presented main result, sealed on the ONE canonical record before the trial is judged in it.

    /home/claude/live-venv/bin/python tools/forecast.py build   # data/forecast/board-v2.json from candidates-v2.json + the record
    /home/claude/live-venv/bin/python tools/forecast.py seal    # seal_forecast for each trial on the canonical contract
    python3 tools/forecast.py notes                             # add the company / non-company split (changes nothing sealed)

Candidates (data/forecast/candidates-v2.json) were pulled from ClinicalTrials.gov on 7 Dec 2026 by an AI agent with a
browser (query in the file's notes: active, not recruiting; randomized phase 3 treatment trials; enrolment finished,
at least 100; main goal due 7 Dec 2026 to end of 2027; started 2015 or later; no posted results; a drug or biologic;
non-company lead sponsor), each checked on Europe PMC and the web for a published or presented main result.

The fixed rule, applied by code below, in this order (a trial failing any step is listed in `excluded` with why):
  1. no RESULT or DERIVED paper linked on the registry (even when the linked paper looks like another study);
  2. no published or presented main result found (checker said "no");
  3. started in 2015 or later;
  4. an anticancer efficacy main goal (survival, progression, recurrence or disease-free, response);
  5. not run by a company in substance (a company-named sponsor is excluded even if the registry class says OTHER).
Probability: the met-rate of decided cancer phase 3 trials in the canonical record with the same kind of main goal,
(met + 1) / (decided + 2). No other adjustment, no model, no skill claimed, no backtest. Not investment advice.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
MET = {"MET", "STOPPED_EFFICACY"}
DECIDED = {"MET", "NOT_MET", "MIXED", "STOPPED_EFFICACY", "STOPPED_FUTILITY", "STOPPED_SAFETY"}
GROUP = {"OS": "OS", "PFS": "PFS", "EFS_DFS": "EFS_DFS", "RESPONSE": "RESPONSE", "PCR": "RESPONSE"}
WORDS = {"OS": "how long patients lived", "PFS": "time before the cancer grew", "EFS_DFS": "time free of the disease coming back",
         "RESPONSE": "tumour shrinkage"}
COMPANY = re.compile(r"\b(co\.?,? ?ltd|ltd\.?|inc\.?|corp|gmbh(?! study)|pharma|bioscience|biotech|therapeutics|s\.a\.|ag)\b", re.I)
EFFICACY = re.compile(r"overall survival|\bos\b|progression[- ]free|\bpfs\b|disease[- ]free|\bdfs\b|\bidfs\b|recurrence|\brfs\b|event[- ]free|"
                      r"response|5 year overall survival|survival", re.I)
NOT_CANCER = re.compile(r"hepatic decompensation|erectile|sleep|quality index", re.I)
FLAGS = {  # the checker's flags (7 Dec 2026) and how each was handled
    "NCT03654053": "SACRED: a cirrhosis trial (main goal: survival free from liver decompensation), out of scope for an anticancer board",
    "NCT05474846": "sleep quality in advanced cancer (supportive care), out of scope",
    "NCT04263025": "erectile function after prostatectomy (not a drug-efficacy goal), out of scope",
    "NCT05180734": "sponsor is a company (Shanghai Junshi Bioscience) although the registry class is OTHER",
    "NCT03859128": "JUPITER-04: sponsor is a company (Shanghai Junshi Bioscience) although the registry class is OTHER",
    "NCT05183035": "its DERIVED registry link seems to be a different (phase 1) study, but the fixed rule excludes any RESULT/DERIVED link",
    "NCT04055493": "ADAPTcycle: only a secondary result has been presented, but the fixed rule excludes any RESULT/DERIVED link",
    "NCT03574571": "kept, with a warning: its overall-survival readout is expected around the end of 2026, so this may resolve soon",
    "NCT04540692": "NEOSAMBA: kept; the published results the checker found are from an earlier phase 2 study, not this trial",
}


def core():
    """The contract's pure-Python block (the same keyword rules the contract uses), loaded without GenLayer."""
    import types
    src = (ROOT / "contracts" / "gen_for_med.py").read_text()
    block = src[src.index("# ==== gfm_core: begin"):src.index("# ==== gfm_core: end ====")]
    ns = {"__name__": "gfm_core_block"}
    exec(compile(block, "gen_for_med.py:core", "exec"), ns)
    return types.SimpleNamespace(**ns)


def rates():
    sel = {json.loads(x)["nct"]: json.loads(x) for x in (ROOT / "data" / "selection" / "selection-v1.jsonl").read_text().splitlines() if x.strip()}
    vj = json.loads((ROOT / "docs" / "data" / "verdicts.json").read_text())
    out = {}
    for v in vj["rows"]:
        s = sel.get(v["nct"])
        if not s or s["cohort"] != "ONCOLOGY":
            continue
        lab = v["verdict"] if v["state"] == "RULED" else v["state"]
        if lab not in DECIDED:
            continue
        g = GROUP.get(v.get("endpoint_type") or s["endpoint_type"], "OTHER")
        r = out.setdefault(g, [0, 0])
        r[0] += lab in MET
        r[1] += 1
    return out, vj.get("contract")


def build():
    C = core()
    rt, contract = rates()
    cand = json.loads((ROOT / "data" / "forecast" / "candidates-v2.json").read_text())
    board, excluded = [], []
    for t in sorted(cand, key=lambda x: C.sha("gen-for-med|forecast|v2|" + x["nct"])):
        prim = t.get("primary_outcomes") or ""
        why = ""
        if [r for r in t.get("registry_refs") or [] if r.get("type") in ("RESULT", "DERIVED")]:
            why = "the registry links a results paper (RESULT/DERIVED)"
        elif t.get("primary_result_published") != "no":
            why = "a main result has already been published or presented"
        elif (t.get("start") or "0000") < "2015":
            why = "started before 2015"
        elif NOT_CANCER.search(prim) or not EFFICACY.search(prim):
            why = "the main goal is not an anticancer efficacy goal"
        elif COMPANY.search(t.get("sponsor") or ""):
            why = "run by a company in substance"
        if why:
            excluded.append({"nct": t["nct"], "acronym": t.get("acronym") or "", "reason": why + (f" ({FLAGS[t['nct']]})" if t["nct"] in FLAGS else "")})
            continue
        et = C.endpoint_type(prim.split(" | ")[0])
        g = GROUP.get(et, "OTHER")
        k, d = rt.get(g, [0, 0])
        p = (k + 1) / (d + 2)
        board.append({"nct": t["nct"], "acronym": t.get("acronym") or "", "title": t["title"], "start": t.get("start"), "primary_completion": t["primary_completion"],
                      "enrollment": t.get("enrollment"), "sponsor": t.get("sponsor"), "primary_outcome": prim, "endpoint_group": g,
                      "endpoint_words": WORDS.get(g, "other"), "base_met": k, "base_decided": d, "prob_bp": round(p * 10000),
                      "note": FLAGS.get(t["nct"], ""),
                      "formula": f"Gen for Med v2.3 base rate: decided cancer phase 3 trials in the record with a {g} main goal met {k}/{d}; p=(k+1)/(d+2). No adjustment, no skill claimed."})
    out = {"version": "forecast board v2", "built_from": f"the canonical record {contract} (contract v2.3)", "contract": contract, "rates": rt,
           "rule": __doc__.split("The fixed rule, applied by code below, in this order (a trial failing any step is listed in `excluded` with why):")[1].split("Probability:")[0].strip(),
           "candidates": "data/forecast/candidates-v2.json (checked 7 Dec 2026 by an AI agent with a browser; conservative: any sign of a result = excluded)",
           "replaces": "board v1 (18 trials, 0x61F9010a7b3ccCAAF0134Bfd91475b21BD6dd3f0) is withdrawn: at least three of its trials (ATLAS NCT02659293, ALTERNATE NCT01953588, "
                       "PCS IV NCT00223171) had published their main result years earlier. data/forecast/board-v1.json is kept for the record.",
           "small_board_note": "The fixed rule leaves only a few trials. We did not loosen it.",
           "board": board, "excluded": excluded}
    old = ROOT / "data" / "forecast" / "board-v2.json"
    if old.exists():  # keep seal transactions already made
        prev = {b["nct"]: b for b in json.loads(old.read_text()).get("board", [])}
        for b in board:
            for k in ("seal_tx", "seal_status", "sealed"):
                if k in prev.get(b["nct"], {}):
                    b[k] = prev[b["nct"]][k]
    old.write_text(json.dumps(out, indent=1))
    (ROOT / "docs" / "data" / "forecast.json").write_text(json.dumps(out, indent=1))
    for b in board:
        print(b["nct"], b["endpoint_group"], f"{b['base_met']}/{b['base_decided']}", b["prob_bp"])
    print(len(board), "on the board,", len(excluded), "excluded")


def seal():
    import studio as S
    f = ROOT / "data" / "forecast" / "board-v2.json"
    out = json.loads(f.read_text())
    keyfile = S.KEY_DIR / "studio-forecast-v2.json"
    if keyfile.exists():
        S.load_account("forecast-v2", "board")
    else:
        S.make_accounts("forecast-v2", ["board"], fund=100)
    for b in out["board"]:
        if b.get("seal_status") in ("ACCEPTED", "FINALIZED"):
            continue
        tx, res = S.send("board", out["contract"], "seal_forecast", [b["nct"], b["prob_bp"], b["formula"]])
        b["seal_tx"], b["seal_status"], b["sealed"] = tx, res.get("status"), res.get("result")
        f.write_text(json.dumps(out, indent=1))
        print(b["nct"], res.get("status"), str(res.get("result"))[:80])
    (ROOT / "docs" / "data" / "forecast.json").write_text(json.dumps(out, indent=1))


def notes():
    """Audit 2 (finding 14): the base rates pool company and non-company trials, but all board trials are academic.
    Adds `academic_note` (met / with a verdict among trials NOT run by a company, same pool and groups as the base
    rates: cancer phase 3 and phase 2/3 trials) to the board files. Nothing sealed is changed."""
    sel = {json.loads(x)["nct"]: json.loads(x) for x in (ROOT / "data" / "selection" / "selection-v1.jsonl").read_text().splitlines() if x.strip()}
    vj = json.loads((ROOT / "docs" / "data" / "verdicts.json").read_text())
    nc = {}
    for v in vj["rows"]:
        s = sel.get(v["nct"])
        lab = v["verdict"] if v["state"] == "RULED" else v["state"]
        if not s or s["cohort"] != "ONCOLOGY" or lab not in DECIDED or v["sponsor_class"] == "INDUSTRY":
            continue
        r = nc.setdefault(GROUP.get(v.get("endpoint_type") or s["endpoint_type"], "OTHER"), [0, 0])
        r[0] += lab in MET
        r[1] += 1
    for f in (ROOT / "data" / "forecast" / "board-v2.json", ROOT / "docs" / "data" / "forecast.json"):
        out = json.loads(f.read_text())
        groups = []
        for b in out["board"]:
            if b["endpoint_group"] not in [g["group"] for g in groups]:
                groups.append({"group": b["endpoint_group"], "words": b["endpoint_words"], "non_company": nc.get(b["endpoint_group"], [0, 0]),
                               "all": [b["base_met"], b["base_decided"]], "board_bp": b["prob_bp"]})
        out["academic_note"] = groups
        out["academic_note_how"] = " ".join(notes.__doc__.split())
        f.write_text(json.dumps(out, indent=1))
    print(json.dumps(nc))


if __name__ == "__main__":
    {"build": build, "seal": seal, "notes": notes}[sys.argv[1]]()
