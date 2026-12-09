#!/usr/bin/env python3
"""Live demo of contract v2.4.1 on GenLayer Studio, on a fresh throwaway contract of its own (the 1,000-trial record
stays on v2.3, 0xEa6ACaB6d5d60d9629e4124fD1De3363809e3F2E, and nothing is sent to it; the v2.4 demo is examples/demo-v24.json).

    /home/claude/live-venv/bin/python tools/demo_v241.py deploy
    /home/claude/live-venv/bin/python tools/demo_v241.py submit
    /home/claude/live-venv/bin/python tools/demo_v241.py reopen      # a genuine new page (one fresh account)
    /home/claude/live-venv/bin/python tools/demo_v241.py trick       # the same page with ?v=1 (another fresh account): must be refused
    /home/claude/live-venv/bin/python tools/demo_v241.py dottrick    # the same page with a "x/../" dot segment (another fresh account): must be refused
    /home/claude/live-venv/bin/python tools/demo_v241.py mirrortrick # the same paper at another NCBI address (another fresh account): must be refused
    /home/claude/live-venv/bin/python tools/demo_v241.py read        # read every trial back

Every step appends its transaction hash, status, result and UTC/Dubai times to examples/demo-v241.json (resumable: a
step already done is skipped). Throwaway Studio accounts (test GEN only); keys kept outside the repo.
"""
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import studio as S  # noqa: E402

OUT = ROOT / "examples" / "demo-v241.json"
CODE = ROOT / "contracts" / "gen_for_med_v241.py"
TRIALS = "NCT03511664,NCT02252042,NCT02420821"   # VISION; the audit's range case; the audit's definition case
REOPEN_NCT = "NCT03511664"
# VISION's results paper (NEJM 2021, PubMed 34161051) as NCBI's BioC text service gives it: title and abstract, naming
# NCT03511664. It was not in the evidence the record read for VISION (registry results and a linked review). PubMed's
# own pages answer GenVM with a proof-of-work challenge (HTTP 203), checked with a throwaway probe on 8 Dec 2026.
PAGE = "https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pubmed.cgi/BioC_json/34161051/unicode"
TRICK = PAGE + "?v=1"
DOT_TRICK = "https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pubmed.cgi/x/../BioC_json/34161051/unicode"
MIRROR_TRICK = "https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pubmed.cgi/BioC_xml/34161051/ascii"


def now():
    t = datetime.now(timezone.utc).replace(tzinfo=None)
    return t.strftime("%Y-%m-%d %H:%M:%S"), (t + timedelta(hours=4)).strftime("%d %b %Y %H:%M")


def load():
    return json.loads(OUT.read_text()) if OUT.exists() else {"what": __doc__.split("\n\n")[0], "steps": {}}


def save(d):
    OUT.write_text(json.dumps(d, indent=1, default=str))


def accounts():
    f = S.KEY_DIR / "studio-demo-v241.json"
    roles = ["deployer", "reopener", "trickster", "dottrickster", "mirrortrickster"]
    if f.exists():
        for r in roles:
            S.load_account("demo-v241", r)
    else:
        S.make_accounts("demo-v241", roles, fund=60)
    return {r: S.ACCTS[r][1].address for r in roles}


def step(d, name, fn):
    if d["steps"].get(name, {}).get("done"):
        print(name, "already done:", d["steps"][name].get("tx"))
        return d["steps"][name]
    if name in d["steps"]:  # an earlier try that wrote nothing (for example no answer from the leader's AI): kept, then sent again
        d.setdefault("earlier_tries", []).append(dict(d["steps"].pop(name), step=name))
    utc, dub = now()
    rec = fn()
    rec.update({"sent_utc": utc, "sent_dubai": dub})
    d["steps"][name] = rec
    save(d)
    print(name, json.dumps(rec, default=str)[:1500])
    return rec


def main():
    what = sys.argv[1]
    d = load()
    d["accounts"] = accounts()
    save(d)
    if what == "deploy":
        def f():
            tx, addr, res = S.deploy("deployer", CODE.read_text(), [])
            return {"tx": tx, "contract": addr, "status": res.get("status"), "execution": res.get("execution"), "result": res.get("result"),
                    "done": res.get("execution") == "SUCCESS"}
        r = step(d, "deploy", f)
        d["contract"] = r.get("contract")
        save(d)
        return
    addr = d["steps"]["deploy"]["contract"]
    if what == "submit":
        todo = sys.argv[2] if len(sys.argv) > 2 else TRIALS   # trials still unrecorded after a no-answer try

        def f():
            tx, res = S.send("deployer", addr, "submit", [todo])
            r = res.get("result") if isinstance(res.get("result"), dict) else {}
            return {"tx": tx, "fn": "submit", "args": [todo], "status": res.get("status"), "execution": res.get("execution"),
                    "result": res.get("result"), "votes": res.get("votes"),
                    "done": res.get("execution") == "SUCCESS" and any(t.get("recorded") for t in r.get("trials", []))}
        step(d, "submit", f)
    elif what == "reopen":
        def f():
            tx, res = S.send("reopener", addr, "reopen", [REOPEN_NCT, PAGE])
            return {"tx": tx, "fn": "reopen", "args": [REOPEN_NCT, PAGE], "status": res.get("status"), "execution": res.get("execution"),
                    "result": res.get("result"), "votes": res.get("votes"), "done": res.get("execution") == "SUCCESS"}
        step(d, "reopen_genuine", f)
    elif what == "trick":
        def f():
            tx, res = S.send("trickster", addr, "reopen", [REOPEN_NCT, TRICK])
            return {"tx": tx, "fn": "reopen", "args": [REOPEN_NCT, TRICK], "status": res.get("status"), "execution": res.get("execution"),
                    "result": res.get("result"), "votes": res.get("votes"), "done": True,
                    "refused": res.get("execution") != "SUCCESS"}
        step(d, "reopen_query_string_trick", f)
    elif what in ("dottrick", "mirrortrick"):
        role, url, name = (("dottrickster", DOT_TRICK, "reopen_dot_segment_trick") if what == "dottrick"
                           else ("mirrortrickster", MIRROR_TRICK, "reopen_same_paper_other_address"))

        def f():
            tx, res = S.send(role, addr, "reopen", [REOPEN_NCT, url])
            return {"tx": tx, "fn": "reopen", "args": [REOPEN_NCT, url], "status": res.get("status"), "execution": res.get("execution"),
                    "result": res.get("result"), "votes": res.get("votes"), "done": True, "refused": res.get("execution") != "SUCCESS"}
        step(d, name, f)
    elif what == "read":
        d["read_back"] = {n: S.view(addr, "get_trial", [n]) for n in TRIALS.split(",")}
        d["totals"] = S.view(addr, "totals", [])
        d["version"] = S.view(addr, "version", [])
        d["read_utc"], d["read_dubai"] = now()
        save(d)
        for n, t in d["read_back"].items():
            print(n, t["state"], t.get("verdict"), "current", t.get("current"), "history", t.get("history"), "urls", t.get("urls"))
            for r in t["rulings"]:
                print("   ", r["seq"], r["kind"], r.get("verdict"), r.get("code"), r.get("segment"), "|", (r.get("quote") or "")[:120])


if __name__ == "__main__":
    main()
