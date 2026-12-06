#!/usr/bin/env python3
"""The sealed forecast board (v1): base-rate probabilities for 18 ongoing trials, sealed on-chain before any result.

    /home/claude/live-venv/bin/python tools/forecast.py build      # data/forecast/board-v1.json from our own met-rates
    /home/claude/live-venv/bin/python tools/forecast.py seal       # seal_forecast for each trial on a fresh contract (test GEN)

The formula is deliberately plain and fixed in advance: the probability that a trial meets its primary endpoint is the
met-rate of decided cancer phase 3 trials in our open record (contract v2.1/v2.2) with the same primary-endpoint type,
computed by the keyword rule of DESIGN.md section 7 from the first registered primary outcome, with one pseudo-trial
for and one against: p = (met + 1) / (decided + 2). No other adjustment, no model, no skill claimed; models know
famous outcomes, so no backtest is run. Each forecast is scored automatically by the contract once the trial is ruled
(forecast_board view, Brier score). Research record, not investment advice.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests" / "direct"))
MET = {"MET", "STOPPED_EFFICACY"}
DECIDED = {"MET", "NOT_MET", "MIXED", "STOPPED_EFFICACY", "STOPPED_FUTILITY", "STOPPED_SAFETY"}
GROUP = {"OS": "OS", "PFS": "PFS", "EFS_DFS": "EFS_DFS", "RESPONSE": "RESPONSE", "PCR": "RESPONSE"}


def core():
    from common import core_namespace
    return core_namespace(str(ROOT / "contracts" / "gen_for_med.py"))


def build():
    C = core()
    sel = {r["nct"]: r for r in json.loads((ROOT / "docs" / "data" / "selection.json").read_text())["rows"]}
    ver = [v for v in json.loads((ROOT / "docs" / "data" / "verdicts.json").read_text())["rows"] if v["nct"] in sel and sel[v["nct"]]["cohort"] == "ONCOLOGY"]
    rates = {}
    for v in ver:
        lab = v["verdict"] if v["state"] == "RULED" else v["state"]
        if lab not in DECIDED:
            continue
        g = GROUP.get(sel[v["nct"]]["endpoint_type"], "OTHER")
        r = rates.setdefault(g, [0, 0])
        r[0] += lab in MET
        r[1] += 1
    cand = json.loads((ROOT / "data" / "forecast" / "candidates-v1.json").read_text())
    board = []
    for nct, acr, title, pcd, n, sponsor, primary in cand["trials"]:
        et = C.endpoint_type(primary.split(" | ")[0])
        g = GROUP.get(et, "OTHER")
        k, d = rates[g]
        p = (k + 1) / (d + 2)
        board.append({"nct": nct, "acronym": acr, "title": title, "primary_completion": pcd, "enrollment": n, "sponsor": sponsor,
                      "primary_outcome": primary, "endpoint_group": g, "base_met": k, "base_decided": d, "prob_bp": round(p * 10000),
                      "formula": f"Gen for Med v1 base rate: decided cancer phase 3 trials with a {g} primary endpoint met {k}/{d}; p=(k+1)/(d+2). No adjustment, no skill claimed."})
    out = {"version": "forecast board v1", "built_from": "docs/data/verdicts.json (open record, contract v2.1/v2.2)", "rates": rates, "rule": cand["rule"], "board": board}
    (ROOT / "data" / "forecast" / "board-v1.json").write_text(json.dumps(out, indent=1))
    (ROOT / "docs" / "data" / "forecast.json").write_text(json.dumps(out, indent=1))
    for b in board:
        print(b["nct"], b["endpoint_group"], f"{b['base_met']}/{b['base_decided']}", b["prob_bp"])


def seal():
    import studio as S
    f = ROOT / "data" / "forecast" / "board-v1.json"
    out = json.loads(f.read_text())
    if not out.get("contract"):
        S.make_accounts("forecast-v1", ["board"], fund=100)
        tx, addr, r = S.deploy("board", (ROOT / "contracts" / "gen_for_med.py").read_text(), [])
        assert r.get("execution") == "SUCCESS", r
        out["contract"], out["deploy_tx"] = addr, tx
        f.write_text(json.dumps(out, indent=1))
    else:
        S.load_account("forecast-v1", "board")
    for b in out["board"]:
        if b.get("seal_tx") and b.get("seal_status") in ("ACCEPTED", "FINALIZED"):
            continue
        tx, res = S.send("board", out["contract"], "seal_forecast", [b["nct"], b["prob_bp"], b["formula"]])
        b["seal_tx"], b["seal_status"], b["sealed"] = tx, res.get("status"), res.get("result")
        f.write_text(json.dumps(out, indent=1))
        print(b["nct"], res.get("status"), str(res.get("result"))[:80])
    (ROOT / "docs" / "data" / "forecast.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"build": build, "seal": seal}[sys.argv[1]]()
