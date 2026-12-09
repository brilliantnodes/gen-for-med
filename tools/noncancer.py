#!/usr/bin/env python3
"""Which trials in the frozen "cancer" cohort are not cancer trials (audit 3, finding 1).

    python3 tools/noncancer.py     # reads data/selection/selection-v1.jsonl; writes data/selection/non-cancer-v1.csv and docs/data/non-cancer.json

Why there are any: step 1 of the selection rule (data/selection/RULE.md) is the registry's condition search
"neoplasms". The registry expands that search well beyond cancer, so the frozen list also holds trials of psoriasis,
myasthenia gravis, uterine fibroids, polycystic ovary syndrome and other conditions. The list was frozen before any
run, so they stay in the record; this file only labels them.

The rule, fixed in code (no model, no hand-picking): a trial of the cancer cohort is "not a cancer trial" when NEITHER
its registry conditions NOR its title contains any word of CANCER_WORDS (case ignored) or any abbreviation of
CANCER_ABBR (case kept). Each such trial is then labelled "benign or pre-cancerous growth" if its conditions or title
match BENIGN, otherwise "not a cancer or tumour condition". The reason column shows the registry conditions that were
read. AL (light-chain) amyloidosis counts as cancer here: it is a plasma-cell disorder treated with myeloma drugs.
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANCER_WORDS = re.compile(r"cancer|carcinom|tumou?r|neoplas|malignan|leuk(a)?emi|lymphom|myelom|sarcom|melanom|gliom|glioblastom|blastoma|"
                          r"mesotheliom|metasta|oncolog|myelodysplas|myeloprolif|macroglobulin|seminoma|germ cell|mycosis fungoides|"
                          r"s[eé]zary|carcinoid|neuroendocrine|thymom|astrocytom|ependymom|hodgkin|polycythemia|thrombocythemia|"
                          r"myelofibrosis|mastocytosis|histiocytos|cholangio|hepatoma|hepatocellular|amyloidosis", re.I)
CANCER_ABBR = re.compile(r"\b(AML|ALL|CLL|CML|MDS|MPN|NHL|GIST|NSCLC|SCLC|CRPC|mCRPC|DLBCL|HCC|RCC|HNSCC|SCCHN|MM)\b")
BENIGN = re.compile(r"hemangioma|haemangioma|actinic kerato|\bwarts?\b|fibroid|leiomyom|lymphangioleiomyomatosis|\bLAM\b|pituitary adenoma|"
                    r"acromegaly|dysplasia|intraepithelial|\bHSIL\b", re.I)


def is_not_cancer(s: dict) -> bool:
    text = (s.get("conditions") or "") + " " + (s.get("title") or "")
    return s.get("cohort") == "ONCOLOGY" and not CANCER_WORDS.search(text) and not CANCER_ABBR.search(text)


def label(s: dict) -> str:
    text = (s.get("conditions") or "") + " " + (s.get("title") or "")
    return "benign or pre-cancerous growth" if BENIGN.search(text) else "not a cancer or tumour condition"


def load():
    sel = [json.loads(x) for x in (ROOT / "data" / "selection" / "selection-v1.jsonl").read_text().splitlines() if x.strip()]
    return [s for s in sel if is_not_cancer(s)]


def main():
    rows = load()
    out = ROOT / "data" / "selection" / "non-cancer-v1.csv"
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["nct", "group", "reason", "conditions", "title"])
        for s in sorted(rows, key=lambda x: x["nct"]):
            w.writerow([s["nct"], label(s), "no cancer word in the registry conditions or title (rule in tools/noncancer.py)",
                        s["conditions"], s["title"]])
    groups = {}
    for s in rows:
        groups[label(s)] = groups.get(label(s), 0) + 1
    (ROOT / "docs" / "data" / "non-cancer.json").write_text(json.dumps({
        "what": "Trials in the frozen cancer cohort that are not cancer trials: the registry's 'neoplasms' search reaches beyond cancer. "
                "They stay in the record (the list was frozen before any run); this list labels them.",
        "rule": " ".join(__doc__.split("\n\n")[2].split()), "count": len(rows), "groups": groups,
        "rows": [{"nct": s["nct"], "group": label(s), "conditions": s["conditions"]} for s in sorted(rows, key=lambda x: x["nct"])]}, indent=1))
    print(len(rows), groups, "->", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
