#!/usr/bin/env python3
"""Checkpointed batch runner for Gen for Med on GenLayer Studio: many batches of 10, several contracts in parallel,
resumable in short foreground chunks.

    /home/claude/live-venv/bin/python tools/run.py <tag> --set pilot30|all [--contracts 4] [--minutes 8]

State lives in examples/run-<tag>.json (written after every transaction): the contract per lane, every batch with its
NCTs, every attempt with tx hash, status, seconds, votes and decoded result. A rerun with the same tag resumes: it
skips batches already ACCEPTED and resends the rest (NOT_TAKEN: UNDETERMINED, timeouts, stalls; a batch whose NCTs are
"already recorded" counts as done). One account per lane (faucet-funded test GEN; keys in LIVE_KEY_DIR, never printed).

Sets (pre-registered in PROGRESS.md):
  pilot30  the first 30 trials of the frozen selection in hash order that are neither in eval/handcheck-draft-v1.csv nor
           already read by any validator (data/selection/FREEZE-AMENDMENTS.json)
  all      the whole frozen selection: the 60 development trials first, then pilot30, then the rest in hash order
"""
import calendar
import csv
import hashlib
import json
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio as S  # noqa: E402
from studio import log, utc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CODE = ROOT / "contracts" / "gen_for_med.py"
WAIT = 900
LOCK = threading.Lock()
TAKEN = ("ACCEPTED", "FINALIZED")


def selection() -> list:
    rows = [json.loads(x) for x in (ROOT / "data" / "selection" / "selection-v1.jsonl").read_text().splitlines() if x.strip()]
    return sorted(rows, key=lambda r: r["hash"])


def handcheck() -> list:
    return [r["nct"] for r in csv.DictReader(open(ROOT / "eval" / "handcheck-final-v1.csv"))]


def all_ordered() -> list:
    """The whole frozen selection: the 60 development trials first (file order), then the pilot30, then the rest in
    hash order, so accuracy and the coverage pilot come from the same contract version as everything else."""
    first = handcheck() + [n for n in pilot30() if n not in set(handcheck())]
    seen = set(first)
    return first + [r["nct"] for r in selection() if r["nct"] not in seen]


def pilot30() -> list:
    hc = {r["nct"] for r in csv.DictReader(open(ROOT / "eval" / "handcheck-draft-v1.csv"))}
    live = set(json.loads((ROOT / "data" / "selection" / "FREEZE-AMENDMENTS.json").read_text())["amendments"][0]["handcheck_excluded_already_read_live"])
    return [r["nct"] for r in selection() if r["nct"] not in hc and r["nct"] not in live][:30]


class State:
    def __init__(self, tag, ncts, lanes, size=10):
        self.path = ROOT / "examples" / f"run-{tag}.json"
        if self.path.exists():
            self.d = json.loads(self.path.read_text())
        else:
            batches = [{"i": i, "lane": i % lanes, "ncts": ncts[k:k + size], "done": False, "attempts": []}
                       for i, k in enumerate(range(0, len(ncts), size))]
            self.d = {"tag": tag, "network": "studionet", "code_sha256": hashlib.sha256(CODE.read_bytes()).hexdigest(),
                      "created": utc(), "lanes": {str(x): {} for x in range(lanes)}, "batches": batches}
        self.save()

    def save(self):
        with LOCK:  # atomic: a chunk killed mid-write never leaves a broken checkpoint
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.d, indent=1, default=str))
            tmp.replace(self.path)


def finish(role, tx, seconds=WAIT):
    c, _a = S.ACCTS[role]
    try:
        return S.result(S.wait(c, tx, seconds=seconds))
    except RuntimeError:
        return {"status": "STUDIO_STALL", "execution": None, "result": None, "votes": {}}


def record(st, b, att, res, t0):
    r = res.get("result")
    att.update({"status": res.get("status"), "execution": res.get("execution"), "seconds": round(time.time() - t0),
                "votes": res.get("votes"), "result": r if isinstance(r, (dict, list, str)) else None, "at": utc()})
    ok = att["status"] in TAKEN and att["execution"] == "SUCCESS" and isinstance(r, dict) and r.get("batch") == "OK"
    if isinstance(r, str) and "already recorded" in r:
        ok = True
    b["done"] = ok
    st.save()
    return r


def model_failed(r) -> bool:
    """Every trial the validators were asked about came back S_MISSING: the leader's model call failed, and the
    contract recorded abstentions (consensus accepts a leader's UNCLEAR). Such a batch is redone on a fresh contract."""
    if not isinstance(r, dict) or r.get("batch") != "OK":
        return False
    ruled = [t for t in r["trials"] if t.get("state") == "RULED"]
    return bool(ruled) and all(t.get("code") == "S_MISSING" for t in ruled)


def add_redos(st):
    have = {(b.get("redo_of"), b.get("gen", 0)) for b in st.d["batches"]}
    for b in list(st.d["batches"]):
        if not b["done"] or b.get("gen", 0) >= 2 or not b["attempts"]:
            continue
        if model_failed(b["attempts"][-1].get("result")) and (b["i"], b.get("gen", 0) + 1) not in have:
            ruled = [t["nct"] for t in b["attempts"][-1]["result"]["trials"] if t.get("state") == "RULED"]
            for k in range(0, len(ruled), 2):  # smaller redo batches: a failed model call is often a too-long prompt
                st.d["batches"].append({"i": len(st.d["batches"]), "lane": b["lane"], "ncts": ruled[k:k + 2], "done": False, "attempts": [],
                                        "gen": b.get("gen", 0) + 1, "redo_of": b["i"]})
    st.save()


def judged_elsewhere(tags) -> dict:
    """NCT -> run tag, for trials an ACCEPTED batch of another run (same contract version) already judged."""
    out = {}
    for t in tags:
        f = ROOT / "examples" / f"run-{t}.json"
        if not f.exists():
            continue
        for b in json.loads(f.read_text())["batches"]:
            for a in b["attempts"]:
                r = a.get("result")
                if isinstance(r, dict) and r.get("batch") == "OK" and a.get("status") in TAKEN:
                    for x in r["trials"]:
                        out[x["nct"]] = t
    return out


def deploy_lane(st, role, info, lane):
    tx, addr, r = S._backoff(lambda: S.deploy(role, CODE.read_text(), []), "deploy")
    if r.get("execution") != "SUCCESS":
        log(f"[lane {lane}] deploy failed {r.get('status')}")
        return None
    if info.get("contract"):
        info.setdefault("retired", []).append({"contract": info["contract"], "deploy_tx": info.get("deploy_tx"), "why": "stalled queue"})
    info.update({"contract": addr, "deploy_tx": tx, "deployed": utc()})
    st.save()
    log(f"[lane {lane}] deployed {addr}")
    return addr


def lane_worker(st, tag, lane, deadline):
    role = f"lane{lane}"
    info = st.d["lanes"][str(lane)]
    with LOCK:
        if info.get("contract") or info.get("retired"):
            S.load_account(f"run-{tag}", role)
        else:
            S.make_accounts(f"run-{tag}", [role], fund=1000)
    if not info.get("contract") or info.get("stalled"):
        info.pop("stalled", None)
        if deploy_lane(st, role, info, lane) is None:
            return
    c, a = S.ACCTS[role]
    order = lambda b: (b.get("redo_of") if b.get("redo_of") is not None else b["i"], b.get("gen", 0), b["i"])  # a redo runs right after the batch it redoes
    for b in sorted(list(st.d["batches"]), key=order):
        if b["lane"] != lane or b["done"]:
            continue
        if b["attempts"] and b["attempts"][-1]["status"] == "SENT":  # a chunk ended while this was waiting: poll, never resend
            att = b["attempts"][-1]
            sent = calendar.timegm(time.strptime(att["sent"], "%Y-%m-%d %H:%M:%S"))
            t0 = time.time()
            res = finish(role, att["tx"], 240 if time.time() - sent < 2400 else 20)  # slow is not stalled: wait a while
            if res["status"] == "STUDIO_STALL" and time.time() - sent < 2400:
                log(f"[lane {lane} batch {b['i']}] still running after {round(time.time() - sent)} s; next chunk polls again")
                continue
            record(st, b, att, res, t0)
            log(f"[lane {lane} batch {b['i']}] resumed {att['status']}")
            if att["status"] == "STUDIO_STALL":  # a stalled queue: this lane moves to a fresh contract
                if deploy_lane(st, role, info, lane) is None:
                    return
            if b["done"]:
                continue
        if len(b["attempts"]) >= 4 or time.time() > deadline:
            continue
        judged = judged_elsewhere(st.skip_from)
        todo = [n for n in b["ncts"] if n not in judged]
        if not todo:
            b["done"], b["judged_in"] = True, sorted({judged[n] for n in b["ncts"]})
            st.save()
            continue
        if todo != b["ncts"]:
            b["skipped_judged_elsewhere"] = sorted(set(b["ncts"]) - set(todo))
            b["ncts"] = todo
        gen = b.get("gen", 0)
        if gen == 0:
            addr = info["contract"]
        else:  # a redo goes to this lane's redo contract of that generation (the first contract already holds the abstentions)
            redo = info.setdefault("redo", {})
            if str(gen) not in redo:
                tx, raddr, rr = S._backoff(lambda: S.deploy(role, CODE.read_text(), []), "deploy")
                if rr.get("execution") != "SUCCESS":
                    continue
                redo[str(gen)] = {"contract": raddr, "deploy_tx": tx, "deployed": utc()}
                st.save()
                log(f"[lane {lane}] redo contract gen {gen} {raddr}")
            addr = redo[str(gen)]["contract"]
        args = [",".join(b["ncts"])]
        t0 = time.time()
        fees = S._backoff(lambda: S._fees(c, a, addr, "submit", args, 0), "fee estimate")
        tx = S._backoff(lambda: c.write_contract(address=addr, function_name="submit", args=args, value=0, fees=fees), "submit")
        att = {"tx": tx, "contract": addr, "status": "SENT", "fee_wei": int(fees.get("feeValue") or 0), "sent": utc()}
        b["attempts"].append(att)
        st.save()
        r = record(st, b, att, finish(role, tx), t0)
        if model_failed(r):
            add_redos(st)
        verdicts = [t.get("verdict") or t.get("state") for t in (r or {}).get("trials", [])] if isinstance(r, dict) else str(r)[:80]
        log(f"[lane {lane} batch {b['i']}] {att['status']} {att['execution']} {att['seconds']}s {verdicts}")
        if att["status"] == "STUDIO_STALL":
            if deploy_lane(st, role, info, lane) is None:
                return


def main():
    a = sys.argv
    tag = a[1]
    which = a[a.index("--set") + 1]
    lanes = int(a[a.index("--contracts") + 1]) if "--contracts" in a else 4
    minutes = float(a[a.index("--minutes") + 1]) if "--minutes" in a else 8
    if which.startswith("list:"):  # a fixed list file, one NCT per line (e.g. eval/rerun-v22-list.txt)
        ncts = [x.strip() for x in open(ROOT / which[5:]).read().split() if x.strip()]
    else:
        ncts = pilot30() if which == "pilot30" else all_ordered()
    size = int(a[a.index("--size") + 1]) if "--size" in a else 10
    st = State(tag, ncts, lanes, size)
    st.skip_from = a[a.index("--skip-from") + 1].split(",") if "--skip-from" in a else []
    if lanes > len(st.d["lanes"]):  # more lanes: unsent batches are dealt round-robin over all lanes
        for x in range(len(st.d["lanes"]), lanes):
            st.d["lanes"][str(x)] = {}
        fresh = [b for b in st.d["batches"] if not b["attempts"] and not b["done"]]
        for k, b in enumerate(fresh):
            b["lane"] = k % lanes
        st.save()
    lanes = len(st.d["lanes"])
    add_redos(st)
    deadline = time.time() + minutes * 60
    th = [threading.Thread(target=lane_worker, args=(st, tag, x, deadline)) for x in range(lanes)]
    for t in th:
        t.start()
    for t in th:
        t.join()
    done = sum(b["done"] for b in st.d["batches"])
    log(f"{done}/{len(st.d['batches'])} batches done")


if __name__ == "__main__":
    main()
