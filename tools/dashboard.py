#!/usr/bin/env python3
""""How often trials met their goal": met-rates from the ONE canonical contract, by group, with Wilson 95% intervals,
the undecided share per group, bounds for what the undecided trials could change, an estimate corrected for uneven
abstention, and a matched comparison with Del Paggio et al. 2021.

    python3 tools/dashboard.py   # reads docs/data/verdicts.json (read back from the contract) and docs/data/accuracy.json

met = MET or STOPPED_EFFICACY. decided = MET, NOT_MET, MIXED, STOPPED_EFFICACY, STOPPED_FUTILITY, STOPPED_SAFETY.
STOPPED_OTHER says nothing about efficacy; UNCLEAR and NO_EVIDENCE are undecided. Group features (cancer type, endpoint,
drug type, sponsor, phase) are the contract's own keyword rules over the registry record (the `facts` stored on chain),
so `tally` on the contract gives the same counts. Linked to, not caused by. Not medical advice.
"""
import json
import math
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MET = {"MET", "STOPPED_EFFICACY"}
DECIDED = {"MET", "NOT_MET", "MIXED", "STOPPED_EFFICACY", "STOPPED_FUTILITY", "STOPPED_SAFETY"}
MISSED = {"NOT_MET", "MIXED", "STOPPED_FUTILITY", "STOPPED_SAFETY"}
UNDECIDED = {"UNCLEAR", "NO_EVIDENCE"}
MIN_N = 20
DEL_PAGGIO = {
    "source": "Del Paggio JC et al., JAMA Oncol 2021;7(5):728-734 (PMC7995135)",
    "scope": "298 phase 3 randomized trials of systemic anticancer therapy in breast, colorectal and non-small cell lung cancer, "
             "published 2010-2020 in 7 major journals",
    "met_all": [173, 298],
    "palliative_superiority_pfs_primary": [84, 115], "palliative_superiority_os_primary": [28, 66],
    "note": "The PFS and OS figures are for palliative (advanced-disease) superiority trials only, not for all 298."}


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [None, None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(p, 4), round(max(0, c - h), 4), round(min(1, c + h), 4)]


AREA = {"BREAST": "Breast", "LUNG": "Lung", "COLORECTAL": "Bowel (colorectal)", "PROSTATE": "Prostate", "HEMATOLOGIC": "Blood cancers",
        "GI_OTHER": "Other digestive", "GENITOURINARY": "Kidney and bladder", "GYNECOLOGIC": "Womb, ovary, cervix", "HEAD_NECK": "Head and neck",
        "SKIN": "Skin (melanoma)", "BRAIN": "Brain", "SARCOMA": "Sarcoma", "OTHER_ONCOLOGY": "Other cancers", "OTHER": "Other cancers"}
ENDPOINT = {"OS": "How long patients lived (overall survival)", "PFS": "Time before the cancer grew (progression-free survival)",
            "RESPONSE": "Tumour shrinkage (response)", "PCR": "Tumour shrinkage (response)",
            "EFS_DFS": "Time free of the disease coming back (event- or disease-free survival)"}
MOD = {"CELL": "Cell therapy", "GENETIC": "Gene-based", "ADC": "Antibody carrying a drug (ADC)", "CHECKPOINT": "Immune checkpoint drug",
       "ANTIBODY": "Other antibody", "KINASE_INHIBITOR": "Targeted pill (kinase inhibitor)", "HORMONAL": "Hormone therapy", "CHEMO": "Chemotherapy",
       "VACCINE": "Vaccine", "OTHER": "Other or not classified"}
SPONSOR = {"INDUSTRY": "Company", "NIH": "Government", "FED": "Government", "OTHER_GOV": "Government", "NETWORK": "Academic network",
           "OTHER": "University or hospital"}
DESIGN = {"SUPERIORITY": "Better than the comparison (superiority)", "NON_INFERIORITY": "Not worse than the comparison (non-inferiority)",
          "SINGLE_ARM": "One group against a target", "OTHER": "Other"}

DIMS = [
    ("area", "Disease", lambda v, s: "ALS" if s["cohort"] == "ALS" else AREA.get(v["area"], "Other cancers"), ""),
    ("phase", "Trial phase", lambda v, s: (v["phase"] or s["phase"]).replace("PHASE", "Phase ").replace("/", " / "), ""),
    ("endpoint", "Main goal measured", lambda v, s: ENDPOINT.get(v["endpoint_type"], "Other"), ""),
    ("biomarker", "Patients chosen by a tumour marker (registry words)", lambda v, s: "Marker words" if str(v["biomarker_words"]) == "1" else "No marker words", ""),
    ("modality", "Kind of drug (keyword rule)", lambda v, s: MOD.get(v["modality"], "Other or not classified"), ""),
    ("sponsor", "Who ran the trial", lambda v, s: SPONSOR.get(v["sponsor_class"], v["sponsor_class"].title() or "Unknown"),
     "Company-run trials had far fewer undecided trials than government or academic ones, so these rates are not like for like. "
     "The record does not say why the rates differ. Linked to, not caused by."),
    ("design", "Design (as the validators read it)", lambda v, s: DESIGN.get(v["design"], "Unknown") if v["verdict"] not in ("", "UNCLEAR") else "Unknown", ""),
    ("results", "Where the evidence was", lambda v, s: "Results posted on the registry" if str(v["has_results"]) == "1" else "Paper only", ""),
]


def lab(v):
    return v["verdict"] if v["state"] == "RULED" else v["state"]


def tally(items):
    x = {"met": 0, "decided": 0, "undecided": 0, "judged": 0, "stopped_other": 0}
    for v in items:
        L = lab(v)
        x["judged"] += 1
        x["undecided"] += L in UNDECIDED
        x["stopped_other"] += L == "STOPPED_OTHER"
        x["decided"] += L in DECIDED
        x["met"] += L in MET
    pool = x["decided"] + x["undecided"]
    x["rate"] = wilson(x["met"], x["decided"])
    x["undecided_share"] = wilson(x["undecided"], x["judged"])
    # what the undecided trials could do: none of them met / all of them met
    x["bounds_if_undecided_counted"] = [round(x["met"] / pool, 4), round((x["met"] + x["undecided"]) / pool, 4)] if pool else [None, None]
    return x


def abstention_rates():
    """From the held-out reference set: how often the validators gave no answer on trials that met their goal vs trials
    that missed it (STOPPED_OTHER left out, as in the met-rate)."""
    acc = json.loads((ROOT / "docs" / "data" / "accuracy.json").read_text())
    out = {}
    for key in ("heldout", "development"):
        rows = [r for r in acc["sets"][key]["rows"] if r["validators"] != "MISSING"]  # only trials already in the record
        m = [r for r in rows if r["ref"] in MET]
        n = [r for r in rows if r["ref"] in MISSED]
        ab = lambda rs: sum(r["validators"] in UNDECIDED or r["validators"] == "STOPPED_OTHER" for r in rs)
        out[key] = {"met_no_answer": [ab(m), len(m)], "missed_no_answer": [ab(n), len(n)],
                    "complete": len(rows) == len(acc["sets"][key]["rows"])}
    return out


COMPLETE = [True]


def adjusted(met, decided, a_m, a_n):
    """The met-rate the record would show if trials that met and trials that missed were left undecided equally often:
    p = p_d (1 - a_n) / (p_d (1 - a_n) + (1 - p_d)(1 - a_m)). An estimate with wide uncertainty, not a measurement."""
    if not decided or a_m >= 1 or a_n >= 1 or not COMPLETE[0]:
        return None
    pd = met / decided
    return round(pd * (1 - a_n) / (pd * (1 - a_n) + (1 - pd) * (1 - a_m)), 4)


NSCLC_ONLY = re.compile(r"small cell|sclc|mesothelioma|thymic|thymoma", re.I)
NOT_SCLC = re.compile(r"non[- ]small|nsclc", re.I)
ADVANCED = re.compile(r"metasta|advanced|stage iv|recurrent|unresectable|refractory|relapsed|second[- ]line|first[- ]line", re.I)
EARLY = re.compile(r"adjuvant|neoadjuvant|early[- ]stage|operable|resected|resectable|curative|stage i(i|ii)?\b(?!v)", re.I)
SUPPORTIVE = re.compile(r"neutropeni|nausea|vomit|mucositis|pain|fatigue|cachexia|anorexia|anaemia|anemia|infection|thrombo|cardiotox|"
                        r"biosimilar|pharmacokinetic|bioequival|skin toxicity|hand-foot|alopecia|analges", re.I)


def del_paggio_subset(ver, sel):
    """Matched as far as the registry allows: phase 3 only; breast, colorectal or NON-small cell lung cancer; anticancer
    efficacy as the main goal (survival, progression, response, disease-free); no supportive-care, biosimilar or
    pharmacokinetic trials; no non-inferiority wording; for PFS and OS, advanced-disease (palliative) trials only."""
    out = []
    for n, v in ver.items():
        s = sel[n]
        text = " ".join([v["title"], v["conditions"], s["title"], v["primary_outcomes"]])
        if s["cohort"] != "ONCOLOGY" or (v["phase"] or s["phase"]) != "PHASE3" or v["area"] not in ("BREAST", "COLORECTAL", "LUNG"):
            continue
        if v["area"] == "LUNG" and NSCLC_ONLY.search(text) and not NOT_SCLC.search(text):
            continue
        if v["endpoint_type"] not in ("OS", "PFS", "EFS_DFS", "RESPONSE", "PCR") or SUPPORTIVE.search(text) or str(v["ni_words"]) == "1":
            continue
        if v["design"] == "NON_INFERIORITY" or v["design"] == "SINGLE_ARM":
            continue
        out.append((v, bool(ADVANCED.search(text)) and not EARLY.search(text)))
    return out


def main():
    sel = {r["nct"]: r for r in json.loads((ROOT / "docs" / "data" / "selection.json").read_text())["rows"]}
    vj = json.loads((ROOT / "docs" / "data" / "verdicts.json").read_text())
    ver = {r["nct"]: r for r in vj["rows"] if r["nct"] in sel}  # the frozen 1,000 (held-out trials are part of it)
    out = {"definition": __doc__.split("\n\n")[1], "contract": vj.get("contract"), "version": vj.get("version"), "min_n": MIN_N,
           "judged": len(ver), "dimensions": []}
    for key, title, fn, note in DIMS:
        g = defaultdict(list)
        for n, v in ver.items():
            grp = fn(v, sel[n])
            if key == "design" and grp == "Unknown":
                continue
            g[grp].append(v)
        rows = [dict(tally(items), group=grp, small=sum(lab(v) in DECIDED for v in items) < MIN_N) for grp, items in g.items()]
        rows.sort(key=lambda r: -r["decided"])
        out["dimensions"].append({"key": key, "title": title, "note": note, "rows": rows})
    ov = tally(ver.values())
    ab = abstention_rates()
    h = ab["heldout"]
    if not h["complete"]:
        COMPLETE[0] = False
        h = {"met_no_answer": [0, 0], "missed_no_answer": [0, 0]}  # no correction until the held-out trials are all in the record
    a_m = h["met_no_answer"][0] / h["met_no_answer"][1] if h["met_no_answer"][1] else 0
    a_n = h["missed_no_answer"][0] / h["missed_no_answer"][1] if h["missed_no_answer"][1] else 0
    ov["abstention"] = ab
    ov["adjusted_for_uneven_abstention"] = {"rate": adjusted(ov["met"], ov["decided"], a_m, a_n), "a_met": round(a_m, 3), "a_missed": round(a_n, 3),
                                            "how": adjusted.__doc__.strip()}
    out["overall"] = ov
    sub = del_paggio_subset(ver, sel)
    allv = [v for v, _ in sub]
    pal = [v for v, adv in sub if adv]
    dp = {"scope": del_paggio_subset.__doc__.strip(), "all": tally(allv),
          "palliative_pfs_primary": tally([v for v in pal if v["endpoint_type"] == "PFS"]),
          "palliative_os_primary": tally([v for v in pal if v["endpoint_type"] == "OS"]),
          "differences": ["Our trials finished (primary completion) 2010-2023; Del Paggio's were published 2010-2020 in 7 major journals, "
                          "which favours trials that reported, and reported well.",
                          "Ours include trials that only posted registry results and were never published.",
                          "Our filters are keyword rules over registry text; some trials will be misfiled."]}
    for k in ("all", "palliative_pfs_primary", "palliative_os_primary"):
        x = dp[k]
        x["adjusted_for_uneven_abstention"] = adjusted(x["met"], x["decided"], a_m, a_n)
    out["del_paggio"] = DEL_PAGGIO
    out["ours_matched_to_del_paggio"] = dp
    (ROOT / "docs" / "data" / "dashboard.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"overall": {k: ov[k] for k in ("met", "decided", "undecided", "judged", "rate", "bounds_if_undecided_counted")},
                      "adjusted": ov["adjusted_for_uneven_abstention"]["rate"], "abstention": ab,
                      "del_paggio": {k: (dp[k]["met"], dp[k]["decided"], dp[k]["undecided"], dp[k]["bounds_if_undecided_counted"], dp[k]["adjusted_for_uneven_abstention"])
                                     for k in ("all", "palliative_pfs_primary", "palliative_os_primary")}}, indent=1))


if __name__ == "__main__":
    main()
