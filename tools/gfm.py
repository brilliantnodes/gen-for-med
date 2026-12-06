#!/usr/bin/env python3
"""Gen for Med command line: look up, submit and export trial verdicts on GenLayer Studio (studionet).

    python tools/gfm.py lookup NCT02429427 [--contract 0x...]
    python tools/gfm.py tally endpoint_type [--contract 0x...]
    python tools/gfm.py rates area [--contract 0x...]              # counts -> met-rates with Wilson 95% intervals
    python tools/gfm.py export [--contract 0x...] [--out docs/data] # verdicts.json and verdicts.csv (CC BY 4.0)
    python tools/gfm.py submit NCT...,NCT... --contract 0x...       # uses a throwaway Studio account (test GEN only)

Needs genlayer-py 0.19 (requirements-live.txt). Reads need no key. `submit` creates a throwaway Studio account,
funds it from Studio's faucet and keeps its key in LIVE_KEY_DIR (never printed). Research record, not medical advice.
"""
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "docs" / "data" / "contract.json"   # {"network": "studionet", "address": "0x..."}
MET_LIKE = ("MET", "STOPPED_EFFICACY")
DECIDED = ("MET", "NOT_MET", "MIXED", "STOPPED_EFFICACY", "STOPPED_FUTILITY", "STOPPED_SAFETY")


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple:
    """Wilson score interval for k successes out of n (off-chain only; the contract stores integers)."""
    if n == 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (p, max(0.0, c - h), min(1.0, c + h))


def rates_from_tally(t: dict) -> list:
    """Met-rate per group: MET + STOPPED_EFFICACY over trials with a decided verdict (STOPPED_OTHER and UNCLEAR left out)."""
    out = []
    for g, row in sorted(t.items()):
        n = sum(v for k, v in row.items() if k in DECIDED)
        k = sum(v for kk, v in row.items() if kk in MET_LIKE)
        p, lo, hi = wilson(k, n)
        out.append({"group": g, "met": k, "decided": n, "rate": round(p, 4), "lo95": round(lo, 4), "hi95": round(hi, 4),
                    "unclear": row.get("UNCLEAR", 0), "stopped_other": row.get("STOPPED_OTHER", 0)})
    return out


def client():
    from genlayer_py import create_account, create_client
    from genlayer_py.chains import studionet
    return create_client(chain=studionet, account=create_account())


def address(args) -> str:
    if "--contract" in args:
        return args[args.index("--contract") + 1]
    return json.loads(DEFAULT.read_text())["address"]


def view(addr, fn, fargs):
    return client().read_contract(address=addr, function_name=fn, args=fargs)


def export(addr, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    rows, start = [], 0
    while True:
        page = view(addr, "list_trials", [start, 100])
        if not page:
            break
        for r in page:
            t = view(addr, "get_trial", [r["nct"]])
            cur = t["rulings"][-1]
            f = t["facts"]
            rows.append({"nct": t["nct"], "state": t["state"], "verdict": t.get("verdict", ""), "design": t.get("design", ""),
                         "code": cur.get("code", ""), "model_verdict": cur.get("model_verdict", ""), "quote": cur.get("quote", ""),
                         "segment": cur.get("segment", ""), "why": cur.get("why", ""), "paper_pmid": (cur.get("paper") or {}).get("pmid", ""),
                         "ruling": cur["seq"], "rulings": len(t["rulings"]), "registry_last_update": cur.get("registry_last_update", ""),
                         "phase": f.get("phase", ""), "area": f.get("area", ""), "endpoint_type": f.get("endpoint_type", ""),
                         "sponsor_class": f.get("sponsor_class", ""), "naive": f.get("naive", ""), "naive_p": f.get("naive_p", ""),
                         "title": f.get("title", "")})
        start += len(page)
    (out / "verdicts.json").write_text(json.dumps({"contract": addr, "licence": "CC BY 4.0", "rows": rows}, indent=1))
    with open(out / "verdicts.csv", "w", newline="") as fh:
        if rows:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    print(f"{len(rows)} trials -> {out}")


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    cmd = a[0]
    if cmd == "lookup":
        print(json.dumps(view(address(a), "get_trial", [a[1].upper()]), indent=1))
    elif cmd == "tally":
        print(json.dumps(view(address(a), "tally", [a[1]]), indent=1))
    elif cmd == "rates":
        for r in rates_from_tally(view(address(a), "tally", [a[1]])):
            print(f"{r['group']:<22} {r['met']:>4}/{r['decided']:<4} {100 * r['rate']:5.1f}%  (95% {100 * r['lo95']:.1f}-{100 * r['hi95']:.1f})")
        print("Linked to, not caused by. Small numbers. Research record, not medical advice.")
    elif cmd == "export":
        export(address(a), Path(a[a.index("--out") + 1]) if "--out" in a else ROOT / "docs" / "data")
    elif cmd == "submit":
        sys.path.insert(0, str(ROOT / "tools"))
        import studio as S
        S.make_accounts("cli", ["cli"], fund=100)
        print(json.dumps(S.send("cli", address(a), "submit", [a[1]])[1], indent=1, default=str))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
