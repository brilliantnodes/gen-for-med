#!/usr/bin/env python3
"""Gen for Med on GenLayer Studio (studionet): live batches of real trials. A throwaway account funded from Studio's
faucet; its key is kept in LIVE_KEY_DIR (default /home/claude/ic-keys-genformed), never printed, never committed.
Only test GEN moves.

    /home/claude/live-venv/bin/python tools/live.py batch <tag> NCT...,NCT...      # deploy once, submit one batch
    /home/claude/live-venv/bin/python tools/live.py batch <tag> --l1               # the pre-registered first live batch
    /home/claude/live-venv/bin/python tools/live.py more <tag> <contract> NCT...   # another batch on the same contract

Every transaction goes to examples/live-<tag>.json as it happens: hash, status, decoded result, validator votes,
seconds from send to ACCEPTED, and the account's balance before and after (the GEN the transaction cost on Studio).
"""
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio as S  # noqa: E402
from studio import log, utc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CODE = ROOT / "contracts" / "gen_for_med.py"
WAIT = 1500


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def l1() -> list:
    """Pre-registered (PROGRESS.md, 6 Dec 2026): the first 10 cancer-cohort trials in hash order with posted results and
    a non-industry lead sponsor (NIH, NETWORK or OTHER)."""
    rows = [json.loads(x) for x in (ROOT / "data" / "selection" / "selection-v1.jsonl").read_text().splitlines() if x.strip()]
    rows.sort(key=lambda r: r["hash"])
    return [r["nct"] for r in rows if r["cohort"] == "ONCOLOGY" and r["has_results"] and r["sponsor_class"] in ("NIH", "NETWORK", "OTHER")][:10]


class Record:
    def __init__(self, path: Path, head: dict):
        self.path = path
        self.data = json.loads(path.read_text()) if path.exists() else dict(head, rows=[], started=utc())
        self.flush()

    def add(self, row):
        self.data["rows"].append(row)
        self.flush()

    def flush(self):
        self.path.write_text(json.dumps(self.data, indent=1, default=str))


def votes_of(v) -> dict:
    out = {}
    for _addr, x in (v or {}).items():
        out[str(x)] = out.get(str(x), 0) + 1
    return out


def send(role, addr, fn, fargs):
    c, a = S.ACCTS[role]
    b0 = S.balance(a.address)
    t0 = time.time()
    fees = S._backoff(lambda: S._fees(c, a, addr, fn, fargs, 0), "fee estimate")
    tx = S._backoff(lambda: c.write_contract(address=addr, function_name=fn, args=fargs, value=0, fees=fees), fn)
    try:
        res = S.result(S.wait(c, tx, seconds=WAIT))
    except RuntimeError:
        res = {"status": "STUDIO_STALL", "execution": None, "result": None, "votes": {}}
    secs = round(time.time() - t0)
    b1 = S.balance(a.address)
    return tx, res, secs, b0 - b1, fees


def run_batch(rec, role, addr, ncts):
    args = [",".join(ncts)]
    for attempt in range(1, 4):
        tx, res, secs, spent, fees = send(role, addr, "submit", args)
        r = res.get("result")
        row = {"step": "submit", "attempt": attempt, "contract": addr, "tx": tx, "status": res.get("status"), "execution": res.get("execution"),
               "seconds": secs, "spent_wei": spent, "spent_gen": spent / S.G, "fee_value_wei": int(fees.get("feeValue") or 0) if isinstance(fees, dict) else None,
               "votes": res.get("votes"), "vote_counts": votes_of(res.get("votes")), "ncts": ncts,
               "result": r if isinstance(r, (dict, list, str)) else None, "at": utc()}
        rec.add(row)
        verdicts = [(t.get("nct"), t.get("state"), t.get("verdict"), t.get("code")) for t in (r or {}).get("trials", [])] if isinstance(r, dict) else r
        log(f"[submit try {attempt}] {row['status']} {row['execution']} {secs}s spent={row['spent_gen']:.4f} GEN votes={row['vote_counts']} {str(verdicts)[:900]}")
        if row["status"] in ("ACCEPTED", "FINALIZED") and row["execution"] == "SUCCESS":
            return row
        if isinstance(r, str) and "already recorded" in r:
            return row
    return row


def batch(tag, ncts):
    rec = Record(ROOT / "examples" / f"live-{tag}.json", {"kind": "live", "tag": tag, "network": "studionet", "code_sha256": sha_file(CODE)})
    S.make_accounts(f"live-{tag}", ["desk"], fund=1000)
    c, a = S.ACCTS["desk"]
    b0 = S.balance(a.address)
    t0 = time.time()
    tx, addr, r = S._backoff(lambda: S.deploy("desk", CODE.read_text(), []), "deploy")
    rec.add({"step": "deploy", "contract": addr, "tx": tx, "status": r.get("status"), "execution": r.get("execution"),
             "seconds": round(time.time() - t0), "spent_gen": (b0 - S.balance(a.address)) / S.G, "at": utc()})
    log(f"deployed {addr} {r.get('status')} {r.get('execution')}")
    if r.get("execution") != "SUCCESS":
        return
    rec.data["contract"] = addr
    run_batch(rec, "desk", addr, ncts)
    rec.data["totals"] = S.view(addr, "totals", [])
    rec.data["finished"] = utc()
    rec.flush()


def more(tag, addr, ncts):
    rec = Record(ROOT / "examples" / f"live-{tag}.json", {"kind": "live", "tag": tag, "network": "studionet", "code_sha256": sha_file(CODE)})
    S.load_account(f"live-{tag}", "desk")
    run_batch(rec, "desk", addr, ncts)
    rec.data["totals"] = S.view(addr, "totals", [])
    rec.flush()


def main():
    a = sys.argv
    if a[1] == "batch":
        ncts = l1() if a[3] == "--l1" else a[3].split(",")
        batch(a[2], ncts)
    elif a[1] == "more":
        more(a[2], a[3], a[4].split(","))


if __name__ == "__main__":
    main()
