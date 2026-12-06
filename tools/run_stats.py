#!/usr/bin/env python3
"""Summarise a checkpointed run (examples/run-<tag>.json): states, verdicts, UNCLEAR codes, seconds, votes.

    python3 tools/run_stats.py pilot-before pilot-after
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def trials(tag):
    d = json.loads((ROOT / "examples" / f"run-{tag}.json").read_text())
    out, secs, txs = {}, [], 0
    for b in d["batches"]:
        for a in b["attempts"]:
            txs += 1
            if a.get("seconds"):
                secs.append(a["seconds"])
            r = a.get("result")
            if isinstance(r, dict) and r.get("batch") == "OK" and a.get("status") in ("ACCEPTED", "FINALIZED"):
                for t in r["trials"]:
                    out[t["nct"]] = t
    return d, out, secs, txs


def summary(tag):
    d, out, secs, txs = trials(tag)
    n = len(out)
    lab = Counter((t["verdict"] if t["state"] == "RULED" else t["state"]) for t in out.values())
    codes = Counter(t.get("code") for t in out.values() if t["state"] == "RULED" and t["verdict"] == "UNCLEAR")
    unclear = lab.get("UNCLEAR", 0)
    nov = unclear + lab.get("NO_EVIDENCE", 0) + lab.get("NOT_ELIGIBLE", 0) + lab.get("NOT_FOUND", 0)
    secs.sort()
    return {"tag": tag, "trials": n, "batches": len(d["batches"]), "batches_done": sum(b["done"] for b in d["batches"]), "transactions": txs,
            "unclear": unclear, "unclear_pct": round(100 * unclear / n, 1) if n else None,
            "no_verdict": nov, "no_verdict_pct": round(100 * nov / n, 1) if n else None, "labels": dict(lab), "unclear_codes": dict(codes),
            "seconds_median": secs[len(secs) // 2] if secs else None, "seconds_max": secs[-1] if secs else None}


if __name__ == "__main__":
    for t in sys.argv[1:]:
        print(json.dumps(summary(t)))
