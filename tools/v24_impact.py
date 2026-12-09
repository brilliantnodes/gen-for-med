#!/usr/bin/env python3
"""Which current verdicts in the 1,000-trial record (contract v2.3) the two new v2.4 quote checks would have left
undecided. The record itself cannot change; this list is published so readers can see the size of the effect.

    python3 tools/v24_impact.py              # v2.4 checks   -> eval/v24-would-change.json
    python3 tools/v24_impact.py v2.4.1       # v2.4.1 checks -> eval/v241-would-change.json

Q_DEFINITION: a met / not met / mixed verdict resting on the registered outcome definition, the title, the status or
the design line (v2.4.1: also the results header R.result.N). Q_RANGE: a superiority MET (v2.4.1: or STOPPED_EFFICACY)
whose quoted 95%-or-wider intervals all include "no difference" (for a posted registry analysis, the stored context holds
that analysis's estimate). Uses the chosen contract's own functions.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


V241 = len(sys.argv) > 1 and sys.argv[1] == "v2.4.1"


def core():
    import types
    src = (ROOT / "contracts" / ("gen_for_med_v241.py" if V241 else "gen_for_med_v24.py")).read_text()
    block = src[src.index("# ==== gfm_core: begin"):src.index("# ==== gfm_core: end ====")]
    ns = {"__name__": "gfm_core_block"}
    exec(compile(block, "gen_for_med_v24.py:core", "exec"), ns)
    return types.SimpleNamespace(**ns)


def main():
    C = core()
    sel = {json.loads(x)["nct"] for x in (ROOT / "data" / "selection" / "selection-v1.jsonl").read_text().splitlines() if x.strip()}
    rows = [r for r in json.loads((ROOT / "docs" / "data" / "verdicts.json").read_text())["rows"] if r["state"] == "RULED"]
    out = []
    for r in rows:
        v, seg = r["verdict"], r["segment"]
        header = V241 and bool(re.match(r"^R\.result\.\d+$", seg))
        if v in ("MET", "NOT_MET", "MIXED") and (seg.startswith("R.primary.") or seg in ("R.title", "R.status", "R.design") or header):
            out.append({"nct": r["nct"], "verdict": v, "would_be": "UNCLEAR", "code": "Q_DEFINITION", "segment": seg, "quote": r["quote"]})
            continue
        if (v == "MET" or (V241 and v == "STOPPED_EFFICACY")) and r["design"] == "SUPERIORITY":
            text = r["quote"] + (" ; " + r["context"] if seg.startswith("R.result") and ".analysis." in seg else "")
            iv = C.intervals(text)
            if iv and all(lo <= null <= hi for lo, hi, null in iv):
                out.append({"nct": r["nct"], "verdict": v, "would_be": "UNCLEAR", "code": "Q_RANGE", "segment": seg, "quote": r["quote"],
                            "intervals": iv, "in_selection": r["nct"] in sel})
    res = {"what": __doc__.split("\n\n")[0].replace("\n", " "), "how": " ".join(__doc__.split("\n\n")[2].split()),
           "checks_of": "contract v2.4.1" if V241 else "contract v2.4",
           "record": "0xEa6ACaB6d5d60d9629e4124fD1De3363809e3F2E (contract v2.3)", "decided_verdicts": sum(r["verdict"] != "UNCLEAR" for r in rows),
           "would_change": len(out), "rows": out}
    (ROOT / "eval" / ("v241-would-change.json" if V241 else "v24-would-change.json")).write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("decided_verdicts", "would_change")}), [(x["nct"], x["code"]) for x in out])


if __name__ == "__main__":
    main()
