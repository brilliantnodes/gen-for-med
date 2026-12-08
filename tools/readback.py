#!/usr/bin/env python3
"""Read the whole record back from the ONE canonical contract (audit C1) and write the site's data. Nothing else is
read: no receipt, no earlier contract, no merge.

    /home/claude/live-venv/bin/python tools/readback.py [--contract 0x...] [--run canonical-v23]

Writes, under docs/data/ (CC BY 4.0):
  contract.json     the canonical contract (address, network, version, code hash, deploy tx) - the CLI default
  verdicts.json/csv every trial on the contract with its CURRENT ruling, the stored context (the whole posted analysis
                    or the paper sentence), the model's one-line reason, the paper, the ruling number and the
                    registry-derived facts as the contract computed them
  run-summary.json  transactions, consensus outcomes (agreement and no-agreement rates), seconds, test GEN
  votes.json        the vote table of every transaction (leader, votes, rounds, rotations, outcome)
"""
import csv
import hashlib
import json
import sys
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "docs" / "data"
LOCK = threading.Lock()


def client():
    from genlayer_py import create_account, create_client
    from genlayer_py.chains import studionet
    return create_client(chain=studionet, account=create_account())


def a_args():
    return sys.argv[1:]


def view(c, addr, fn, args, tries=6):
    import time
    for i in range(tries):
        try:
            return c.read_contract(address=addr, function_name=fn, args=args)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def row_of(t: dict, addr: str) -> dict:
    cur = next(r for r in t["rulings"] if r["seq"] == t["current"])
    f = t.get("facts") or {}
    return {"nct": t["nct"], "state": t["state"], "verdict": t.get("verdict", ""), "design": t.get("design", ""),
            "code": cur.get("code", ""), "model_verdict": cur.get("model_verdict", ""), "quote": cur.get("quote", ""),
            "segment": cur.get("segment", ""), "context": cur.get("context", ""), "why": cur.get("why", ""),
            "paper_pmid": (cur.get("paper") or {}).get("pmid", ""), "paper_journal": (cur.get("paper") or {}).get("journal", ""),
            "paper_year": (cur.get("paper") or {}).get("year", ""), "ruling": cur["seq"], "rulings": len(t["rulings"]),
            "submitted_by": cur.get("by", ""), "version": cur.get("version", ""), "registry_last_update": cur.get("registry_last_update", ""),
            "evidence_sha256": cur.get("evidence_sha256", ""), "title": f.get("title", ""), "acronym": f.get("acronym", ""),
            "status": f.get("status", ""), "phase": f.get("phase", ""), "area": f.get("area", ""), "endpoint_type": f.get("endpoint_type", ""),
            "modality": f.get("modality", ""), "sponsor_class": f.get("sponsor_class", ""), "biomarker_words": f.get("biomarker_words", ""),
            "ni_words": f.get("ni_words", ""), "has_results": f.get("has_results", ""), "enrollment": f.get("enrollment", ""),
            "primary_completion": f.get("primary_completion", ""), "conditions": " | ".join(f.get("conditions") or []),
            "primary_outcomes": " | ".join(f.get("primary_outcomes") or []), "naive": f.get("naive", ""), "naive_p": f.get("naive_p", ""),
            "contract": addr}


def read_all(addr: str) -> list:
    c = client()
    ncts, start = [], 0
    while True:
        page = view(c, addr, "list_trials", [start, 100])
        if not page:
            break
        ncts += [r["nct"] for r in page]
        start += len(page)

    def one(n):
        return row_of(view(client(), addr, "get_trial", [n]), addr)

    with ThreadPoolExecutor(8) as ex:
        rows = list(ex.map(one, ncts))
    return sorted(rows, key=lambda r: r["nct"]), view(c, addr, "totals", []), view(c, addr, "version", [])


def run_summary(run: dict) -> tuple:
    txs, votes, outcomes, secs = 0, [], Counter(), []
    for b in run["batches"]:
        for a in b["attempts"]:
            if a.get("status") == "SENT":
                continue
            txs += 1
            ok = a.get("result_name") == "MAJORITY_AGREE" and a.get("status") in ("ACCEPTED", "FINALIZED") and isinstance(a.get("result"), dict)
            dup = a.get("result_name") == "MAJORITY_AGREE" and isinstance(a.get("result"), str) and "already recorded" in a["result"]
            outcomes["agreement" if ok else ("duplicate send refused by the contract (nothing written)" if dup else
                                             (a.get("result_name") or a.get("status") or "unknown"))] += 1
            if a.get("seconds"):
                secs.append(a["seconds"])
            v = Counter((a.get("votes") or {}).values())
            votes.append({"tx": a["tx"], "batch": b["i"], "ncts": a.get("ncts", b["ncts"]), "status": a.get("status"), "outcome": a.get("result_name"),
                          "decision": a.get("decision"), "rounds": a.get("rounds"), "rotations": a.get("rotations"), "leader": a.get("leader", ""),
                          "leader_model": a.get("leader_model", ""), "agree": v.get("agree", 0), "disagree": v.get("disagree", 0),
                          "timeout": v.get("timeout", 0), "idle": v.get("idle", 0), "counted": ok, "votes": a.get("votes") or {}})
    secs.sort()
    agreed = [x for x in votes if x["counted"]]
    s = {"transactions": txs, "outcomes": dict(outcomes),
         "no_agreement": sum(v for k, v in outcomes.items() if k not in ("agreement", "duplicate send refused by the contract (nothing written)")),
         "duplicate_sends": outcomes.get("duplicate send refused by the contract (nothing written)", 0),
         "agreed_with_a_dissent": sum(1 for x in agreed if x["disagree"] > 0),
         "agreed_transactions": len(agreed),
         "agree_votes_per_agreed_tx": dict(Counter(x["agree"] for x in agreed)),
         "seconds_median": secs[len(secs) // 2] if secs else None, "test_gen_spent_estimate": round(0.1 * txs + 0.1, 1)}
    return s, votes


def retry_stats(run: dict) -> dict:
    """Audit 2 (finding 12): how much re-sending the run needed. A trial reading with no answer from the leader's model
    (NO_ANSWER) writes nothing and is sent again; MAJORITY_DISAGREE transactions are sent again too."""
    from collections import Counter as _C
    sends, no_answer, empty = _C(), 0, 0
    for b in run["batches"]:
        for a in b["attempts"]:
            if a.get("status") == "SENT":
                continue
            for n in a.get("ncts", b["ncts"]):
                sends[n] += 1
            res = a.get("result")
            if a.get("result_name") == "MAJORITY_AGREE" and isinstance(res, dict):
                ts = res.get("trials", [])
                no_answer += sum(1 for t in ts if t.get("state") == "NO_ANSWER")
                empty += bool(ts) and not any(t.get("recorded") for t in ts)
    return {"no_answer_readings_resent": no_answer, "agreed_transactions_writing_nothing": empty,
            "retry_batches_for_no_answer": sum(1 for b in run["batches"] if b.get("why") == "no model answer"),
            "times_each_trial_was_sent": {str(k): v for k, v in sorted(_C(sends.values()).items())}}


def reconcile(run: dict, path: Path):
    """Attempts whose receipt the runner never saw (it stopped waiting: STUDIO_STALL, or a chunk ended: SENT) are looked
    up again, so the vote table and the totals count every transaction that was sent."""
    sys.path.insert(0, str(ROOT / "tools"))
    import run_canonical as RC
    import studio as S
    c = client()
    S.ACCTS.setdefault("reader", (c, None))
    changed = 0
    for b in run["batches"]:
        for a in b["attempts"]:
            if a.get("status") in ("STUDIO_STALL", "SENT"):
                res = RC.receipt(c, a["tx"], 30)
                if res.get("status") != "STUDIO_STALL":
                    a.update({k: v for k, v in res.items() if k != "result"})
                    a["result"] = res.get("result") if isinstance(res.get("result"), (dict, list, str)) else None
                    a["reconciled"] = True
                    changed += 1
    if changed:
        path.write_text(json.dumps(run, indent=1, default=str))
    return changed


def main():
    a = sys.argv[1:]
    tag = a[a.index("--run") + 1] if "--run" in a else "canonical-v23"
    run = json.loads((ROOT / "examples" / f"run-{tag}.json").read_text())
    if "--reconcile" in a_args():
        print("reconciled", reconcile(run, ROOT / "examples" / f"run-{tag}.json"))
    addr = a[a.index("--contract") + 1] if "--contract" in a else run["contract"]
    rows, totals, version = read_all(addr)
    code = (ROOT / "contracts" / "gen_for_med.py").read_bytes()
    D.mkdir(parents=True, exist_ok=True)
    meta = {"network": "studionet", "address": addr, "version": version, "deploy_tx": run.get("deploy_tx"), "deployed_utc": run.get("deployed"),
            "code_file": "contracts/gen_for_med.py", "code_sha256": hashlib.sha256(code).hexdigest(), "run": tag, "totals": totals,
            "read_back_trials": len(rows)}
    (D / "contract.json").write_text(json.dumps(meta, indent=1))
    (D / "verdicts.json").write_text(json.dumps({"licence": "CC BY 4.0", "network": "studionet", "contract": addr, "version": version,
                                                 "rows": rows}, indent=1))
    with open(D / "verdicts.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    s, votes = run_summary(run)
    lab = Counter((r["verdict"] if r["state"] == "RULED" else r["state"]) for r in rows)
    import datetime as _dt
    stamps = sorted(x["at"] for b in run["batches"] for x in b["attempts"] if x.get("at"))
    dub = lambda t: (_dt.datetime.strptime(t, "%Y-%m-%d %H:%M:%S") + _dt.timedelta(hours=4)).strftime("%d %b %Y %H:%M") if t else ""
    s.update({"started_utc": run.get("deployed"), "finished_utc": stamps[-1] if stamps else "", "started_dubai": dub(run.get("deployed")),
              "finished_dubai": dub(stamps[-1] if stamps else ""), "sequential_note": "One contract; Studio executes its transactions one after another."})
    s.update({"contract": addr, "version": version, "trials": len(rows), "labels": dict(lab),
              "never_written": sorted({n for b in run["batches"] for n in (b.get("no_answer_final") or [])})})
    s["retries"] = retry_stats(run)
    ph = ROOT / "examples" / "phoenix-submit.json"
    if ph.exists():
        s["phoenix"] = json.loads(ph.read_text())
    (D / "run-summary.json").write_text(json.dumps(s, indent=1))
    (D / "votes.json").write_text(json.dumps({"contract": addr, "rows": votes}, indent=1))
    print(json.dumps({"trials": len(rows), "labels": dict(lab), "totals": totals, "tx": s["transactions"], "outcomes": s["outcomes"]}))


if __name__ == "__main__":
    main()
