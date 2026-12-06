#!/usr/bin/env python3
"""The "what works" dashboard data: met-rates from the decided verdicts, by group, with Wilson 95% intervals, the
share of UNCLEAR per group (bias risk), and the Del Paggio et al. 2021 comparison.

    python3 tools/dashboard.py        # reads docs/data/verdicts.json + docs/data/selection.json; writes docs/data/dashboard.json

met = MET or STOPPED_EFFICACY. decided = MET, NOT_MET, MIXED, STOPPED_EFFICACY, STOPPED_FUTILITY, STOPPED_SAFETY
(STOPPED_OTHER says nothing about efficacy; UNCLEAR and NO_EVIDENCE are not verdicts). Groups smaller than MIN_N decided
trials are flagged "small". Linked to, not caused by.
"""
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MET = {"MET", "STOPPED_EFFICACY"}
DECIDED = {"MET", "NOT_MET", "MIXED", "STOPPED_EFFICACY", "STOPPED_FUTILITY", "STOPPED_SAFETY"}
MIN_N = 20
DEL_PAGGIO = {"source": "Del Paggio JC et al., JAMA Oncol 2021;7(5):728-734 (PMC7995135)", "scope": "298 phase 3 RCTs, breast, colorectal and lung cancer, 2010-2020",
              "met_all": [173, 298], "met_pfs_primary": [84, 115], "met_os_primary": [28, 66]}


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [None, None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(p, 4), round(max(0, c - h), 4), round(min(1, c + h), 4)]


def endpoint4(e):
    return {"OS": "Overall survival", "PFS": "Progression-free survival", "RESPONSE": "Response rate", "PCR": "Response rate",
            "EFS_DFS": "Event/disease-free survival"}.get(e, "Other")


AREA_NAMES = {"BREAST": "Breast", "LUNG": "Lung", "COLORECTAL": "Colorectal", "PROSTATE": "Prostate", "HEMATOLOGIC": "Blood cancers",
              "GI_OTHER": "Other digestive", "GENITOURINARY": "Kidney and bladder", "GYNECOLOGIC": "Gynaecological", "HEAD_NECK": "Head and neck",
              "SKIN": "Skin (melanoma)", "BRAIN": "Brain", "SARCOMA": "Sarcoma", "OTHER_ONCOLOGY": "Other cancers"}
MOD_NAMES = {"CELL": "Cell therapy", "GENETIC": "Genetic", "ADC": "Antibody-drug conjugate", "CHECKPOINT": "Checkpoint inhibitor", "ANTIBODY": "Other antibody",
             "KINASE_INHIBITOR": "Kinase inhibitor", "HORMONAL": "Hormonal", "CHEMO": "Chemotherapy", "VACCINE": "Vaccine", "OTHER": "Other / unclassified"}

DIMS = [
    ("cohort_area", "Cancer type / ALS", lambda s, v: "ALS" if s["cohort"] == "ALS" else AREA_NAMES.get(s["area"], s["area"].title())),
    ("phase", "Phase", lambda s, v: s["phase"].replace("PHASE", "Phase ").replace("/", " / ")),
    ("endpoint", "Primary endpoint", lambda s, v: endpoint4(s["endpoint_type"])),
    ("biomarker", "Biomarker-selected (registry words)", lambda s, v: "Biomarker words" if s["biomarker_words"] else "No biomarker words"),
    ("modality", "Drug type (keyword rule)", lambda s, v: MOD_NAMES.get(s["modality"], s["modality"].title())),
    ("sponsor", "Lead sponsor", lambda s, v: {"INDUSTRY": "Industry", "NIH": "NIH / government", "FED": "NIH / government", "OTHER_GOV": "NIH / government",
                                               "NETWORK": "Academic network", "OTHER": "Academic / other"}.get(s["sponsor_class"], s["sponsor_class"])),
    ("design", "Design (validators)", lambda s, v: {"SUPERIORITY": "Randomized superiority", "NON_INFERIORITY": "Non-inferiority",
                                                    "SINGLE_ARM": "Single-arm", "OTHER": "Other"}.get(v.get("design"), "Unknown")),
    ("results", "Where the evidence was", lambda s, v: "Results posted on registry" if s["has_results"] else "Paper only"),
]


def main():
    sel = {r["nct"]: r for r in json.loads((ROOT / "docs" / "data" / "selection.json").read_text())["rows"]}
    ver = {r["nct"]: r for r in json.loads((ROOT / "docs" / "data" / "verdicts.json").read_text())["rows"] if r["nct"] in sel}
    out = {"definition": __doc__.split("\n\n")[1], "min_n": MIN_N, "judged": len(ver), "dimensions": [], "del_paggio": DEL_PAGGIO}
    for key, title, fn in DIMS:
        g = defaultdict(lambda: {"met": 0, "decided": 0, "unclear": 0, "judged": 0, "stopped_other": 0})
        for n, v in ver.items():
            lab = v["verdict"] if v["state"] == "RULED" else v["state"]
            grp = fn(sel[n], v if v["state"] == "RULED" and v["verdict"] != "UNCLEAR" else {})
            if key == "design" and grp == "Unknown":
                continue
            x = g[grp]
            x["judged"] += 1
            x["unclear"] += lab in ("UNCLEAR", "NO_EVIDENCE")
            x["stopped_other"] += lab == "STOPPED_OTHER"
            x["decided"] += lab in DECIDED
            x["met"] += lab in MET
        rows = []
        for grp, x in sorted(g.items(), key=lambda kv: -kv[1]["decided"]):
            rows.append(dict(x, group=grp, rate=wilson(x["met"], x["decided"]), unclear_rate=wilson(x["unclear"], x["judged"]), small=x["decided"] < MIN_N))
        out["dimensions"].append({"key": key, "title": title, "rows": rows})
    # Del Paggio-like subset: cancer phase 3, breast / colorectal / lung
    sub = [(n, v) for n, v in ver.items() if sel[n]["cohort"] == "ONCOLOGY" and sel[n]["area"] in ("BREAST", "COLORECTAL", "LUNG")]

    def rate(f):
        d = [v for n, v in sub if f(sel[n]) and (v["verdict"] if v["state"] == "RULED" else v["state"]) in DECIDED]
        k = sum(v["verdict"] in MET for v in d)
        return {"met": k, "decided": len(d), "rate": wilson(k, len(d))}
    out["ours_del_paggio_subset"] = {"scope": "our cancer phase 3 trials in breast, colorectal and lung cancer (primary completion 2010-2023)",
                                     "all": rate(lambda s: True), "pfs_primary": rate(lambda s: s["endpoint_type"] == "PFS"),
                                     "os_primary": rate(lambda s: s["endpoint_type"] == "OS")}
    allv = [(v["verdict"] if v["state"] == "RULED" else v["state"]) for v in ver.values()]
    k, d = sum(x in MET for x in allv), sum(x in DECIDED for x in allv)
    out["overall"] = {"met": k, "decided": d, "rate": wilson(k, d), "unclear": sum(x in ("UNCLEAR", "NO_EVIDENCE") for x in allv)}
    (ROOT / "docs" / "data" / "dashboard.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"overall": out["overall"], "del_paggio_subset": out["ours_del_paggio_subset"]}))
    for dim in out["dimensions"]:
        print(dim["title"], [(r["group"], r["met"], r["decided"], r["unclear"], r["judged"]) for r in dim["rows"]][:8])


if __name__ == "__main__":
    main()
