#!/usr/bin/env python3
"""The canonical run (audit C1): ONE contract of the final version holds every verdict. Resumable in short chunks.

    /home/claude/live-venv/bin/python tools/run_canonical.py <tag> [--deploy] [--senders 3] [--minutes 8] [--heldout]

* One contract, deployed once (`--deploy` on the first chunk); every later chunk reuses it. Nothing is ever moved to a
  fresh contract: a failed transaction is simply sent again to the same contract.
* A transaction counts only if consensus says so (audit H3): status ACCEPTED or FINALIZED **and** result_name
  MAJORITY_AGREE **and** the leader's execution SUCCESS **and** the contract's answer batch OK. MAJORITY_DISAGREE,
  UNDETERMINED, timeouts and stalls are retried. The published data are read back from the contract afterwards
  (tools/readback.py), never taken from receipts.
* Before every send the runner asks the contract which of the batch's trials are already recorded and drops them, so a
  trial is never judged twice by the runner.
* Trials the model gave no answer for (NO_ANSWER: nothing written, contract v2.3) are sent again in smaller batches.
* Several sender accounts (default 3) each keep one transaction in flight; Studio runs one contract's transactions one
  at a time, so this only keeps its queue full.
* Order: the frozen selection in hash order, without the 60 held-out trials. `--heldout` adds the held-out 60 at the
  end; it is used only after their labels are committed and pushed (eval/heldout/).

State: examples/run-<tag>.json (written after every step): the contract, every batch, every attempt with tx hash,
status, result_name, decision, votes, seconds and the decoded answer. Keys stay in LIVE_KEY_DIR, never printed.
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
LOCK = threading.Lock()
WAIT = 1800
SIZE = 5  # (7 Dec 11:47-12:47 UTC unsent work was briefly re-split into batches of 3; see "resplit" and "resplit_back" in the run file)
MAX_ATTEMPTS = 4
MAX_GEN = 3


def selection_order() -> list:
    rows = [json.loads(x) for x in (ROOT / "data" / "selection" / "selection-v1.jsonl").read_text().splitlines() if x.strip()]
    return [r["nct"] for r in sorted(rows, key=lambda r: r["hash"])]


def heldout() -> list:
    return [r["nct"] for r in csv.DictReader(open(ROOT / "eval" / "heldout" / "heldout-v1-list.csv"))]


class State:
    def __init__(self, tag):
        self.path = ROOT / "examples" / f"run-{tag}.json"
        if self.path.exists():
            self.d = json.loads(self.path.read_text())
        else:
            ho = set(heldout())
            ncts = [n for n in selection_order() if n not in ho]
            self.d = {"tag": tag, "network": "studionet", "code_sha256": hashlib.sha256(CODE.read_bytes()).hexdigest(), "created": utc(),
                      "contract": None, "batches": [], "heldout_added": False}
            self.add(ncts, gen=0, why="selection")
        self.save()

    def add(self, ncts, gen, why, parent=None):
        for k in range(0, len(ncts), SIZE if gen == 0 else max(1, SIZE // (2 ** gen))):
            step = SIZE if gen == 0 else max(1, SIZE // (2 ** gen))
            self.d["batches"].append({"i": len(self.d["batches"]), "ncts": ncts[k:k + step], "gen": gen, "why": why, "parent": parent,
                                      "done": False, "gave_up": False, "attempts": []})

    def save(self):
        with LOCK:
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.d, indent=1, default=str))
            tmp.replace(self.path)


def receipt(c, tx, seconds):
    """(status, result_name, decision, raw receipt) or STALL."""
    try:
        r = S.wait(c, tx, seconds=seconds)
    except RuntimeError:
        return {"status": "STUDIO_STALL"}
    res = S.result(r)
    cd = r.get("consensus_data") or {}
    lr = cd.get("leader_receipt")
    lr = lr[0] if isinstance(lr, list) and lr else (lr or {})
    nc = (lr.get("node_config") or {}) if isinstance(lr, dict) else {}
    model = (nc.get("primary_model") or {}).get("model", "") if isinstance(nc, dict) else ""
    return {"status": res["status"], "execution": res["execution"], "result": res["result"], "votes": res["votes"],
            "result_name": r.get("result_name"), "decision": ((r.get("consensus_history") or {}).get("latestDecision") or {}).get("status"),
            "rounds": r.get("num_of_rounds"), "rotations": r.get("rotation_count"), "leader": (nc.get("address") if isinstance(nc, dict) else "") or "",
            "leader_model": model}


def counts(res) -> bool:
    r = res.get("result")
    return (res.get("status") in ("ACCEPTED", "FINALIZED") and res.get("result_name") == "MAJORITY_AGREE" and res.get("execution") == "SUCCESS"
            and isinstance(r, dict) and r.get("batch") == "OK")


def recorded(addr, ncts) -> set:
    """Which of these trials the contract already holds (read back with the contract's own `recorded` view)."""
    c, _a = next(iter(S.ACCTS.values()))
    for i in range(6):
        try:
            return set(c.read_contract(address=addr, function_name="recorded", args=[",".join(ncts)]))
        except Exception:
            if i == 5:
                raise
            time.sleep(10)


HELDOUT = set()


def next_batch(st, busy):
    """The next open batch; batches holding held-out trials go first once they are queued (so the headline set is
    complete as early as possible), then everything else in list order."""
    with LOCK:
        if not HELDOUT and st.d.get("heldout_added"):
            HELDOUT.update(heldout())
        cands = [b for b in st.d["batches"] if not b["done"] and not b["gave_up"] and b["i"] not in busy]
        cands.sort(key=lambda b: (not (set(b["ncts"]) & HELDOUT), 0))
        if cands:
            busy.add(cands[0]["i"])
            return cands[0]
    return None


def worker(st, role, deadline, busy):
    c, a = S.ACCTS[role]
    addr = st.d["contract"]
    while time.time() < deadline:
        b = next_batch(st, busy)
        if b is None:
            return
        try:
            pending = [x for x in b["attempts"] if x["status"] == "SENT"]
            if pending:  # a chunk ended while this was waiting: poll it, never resend blindly
                att = pending[-1]
                res = receipt(c, att["tx"], 300)
                if res["status"] == "STUDIO_STALL" and time.time() - calendar.timegm(time.strptime(att["sent"], "%Y-%m-%d %H:%M:%S")) < 4 * 3600:
                    continue  # still queued behind other transactions: keep waiting, never resend while it may still run
                finish(st, b, att, res, None)
                continue
            have = recorded(addr, b["ncts"])
            if have:
                b.setdefault("already_recorded", sorted(set(b.get("already_recorded", [])) | have))
                b["ncts"] = [n for n in b["ncts"] if n not in have]
                if not b["ncts"]:
                    b["done"] = True
                    st.save()
                    continue
            if len(b["attempts"]) >= MAX_ATTEMPTS:
                b["gave_up"] = True
                if len(b["ncts"]) > 1 and b["gen"] < MAX_GEN:
                    st.add(b["ncts"], gen=b["gen"] + 1, why="split after failed attempts", parent=b["i"])
                st.save()
                continue
            args = [",".join(b["ncts"])]
            fees = S._backoff(lambda: S._fees(c, a, addr, "submit", args, 0), "fee estimate")
            t0 = time.time()
            tx = S._backoff(lambda: c.write_contract(address=addr, function_name="submit", args=args, value=0, fees=fees), "submit")
            att = {"tx": tx, "sender": a.address, "ncts": list(b["ncts"]), "status": "SENT", "sent": utc()}
            b["attempts"].append(att)
            st.save()
            res = receipt(c, tx, WAIT)
            if res["status"] == "STUDIO_STALL":
                continue  # Studio runs this contract's transactions one at a time: the next pass keeps polling it
            finish(st, b, att, res, t0)
        except Exception as e:  # a gateway error: log it, leave the batch for the next pass
            log(f"[{role} batch {b['i']}] error {str(e)[:160]}")
            time.sleep(20)
        finally:
            with LOCK:
                busy.discard(b["i"])


def finish(st, b, att, res, t0):
    att.update({k: v for k, v in res.items() if k != "result"})
    att["result"] = res.get("result") if isinstance(res.get("result"), (dict, list, str)) else None
    att["seconds"] = round(time.time() - t0) if t0 else None
    att["at"] = utc()
    r = res.get("result")
    if counts(res):
        b["done"] = True
        again = [t["nct"] for t in r["trials"] if t.get("state") == "NO_ANSWER"]
        if again and b["gen"] < MAX_GEN:
            st.add(again, gen=b["gen"] + 1, why="no model answer", parent=b["i"])
        elif again:
            b["no_answer_final"] = again
    elif isinstance(r, str) and "already recorded" in r:
        pass  # the next pass reads the contract and drops recorded trials
    st.save()
    verdicts = [t.get("verdict") or t.get("state") for t in r["trials"]] if isinstance(r, dict) and r.get("trials") else str(r)[:60]
    log(f"[batch {b['i']} gen {b['gen']}] {att.get('status')} {att.get('result_name')} {att.get('seconds')}s {verdicts}")


def main():
    a = sys.argv
    tag = a[1]
    senders = int(a[a.index("--senders") + 1]) if "--senders" in a else 3
    minutes = float(a[a.index("--minutes") + 1]) if "--minutes" in a else 8
    st = State(tag)
    roles = [f"sender{k}" for k in range(senders)]
    keyfile = S.KEY_DIR / f"studio-run-{tag}.json"
    with LOCK:
        if keyfile.exists():
            have = json.loads(keyfile.read_text())
            for r in roles:
                if r in have:
                    S.load_account(f"run-{tag}", r)
                else:
                    S.make_accounts(f"run-{tag}", [r], fund=1000)
        else:
            S.make_accounts(f"run-{tag}", roles, fund=1000)
    go = ROOT / "eval" / "heldout" / "handcheck-heldout-v1.csv"  # the frozen labels must exist (and be pushed) first
    if ("--heldout" in a or (go.exists() and Path("/home/claude/gfm-work/heldout-go").exists())) and not st.d["heldout_added"]:
        st.add(heldout(), gen=0, why="held-out set (labels pushed first)")
        st.d["heldout_added"] = utc()
        st.save()
    if not st.d["contract"]:
        if "--deploy" not in a:
            sys.exit("no contract yet: run once with --deploy")
        tx, addr, r = S._backoff(lambda: S.deploy(roles[0], CODE.read_text(), []), "deploy")
        if r.get("execution") != "SUCCESS":
            sys.exit(f"deploy failed: {r.get('status')}")
        st.d.update({"contract": addr, "deploy_tx": tx, "deployed": utc(), "deployer": S.ACCTS[roles[0]][1].address})
        st.save()
        log(f"deployed the canonical contract {addr}")
    deadline = time.time() + minutes * 60
    busy = set()
    th = [threading.Thread(target=worker, args=(st, r, deadline, busy)) for r in roles]
    for t in th:
        t.start()
    for t in th:
        t.join()
    bs = st.d["batches"]
    log(f"{sum(b['done'] for b in bs)}/{len(bs)} batches done, {sum(b['gave_up'] for b in bs)} split or given up")


if __name__ == "__main__":
    main()
