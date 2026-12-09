"""Shared builders for Gen for Med's direct-mode tests.

Every trial here is fictional: registry numbers NCT090000xx, the "Exampletinib" and "Placebomab" drugs, the
"Northwind Oncology Group" sponsor and the papers. The records follow the shape of the ClinicalTrials.gov API v2
and Europe PMC REST answers. GFM_CONTRACT points the tests at another copy of the contract (tools/mutate.py).
By default the tests run on the newest contract, contracts/gen_for_med_v241.py (v2.4.1);
GFM_CONTRACT=contracts/gen_for_med_v24.py runs them on v2.4 (the first demo contract) and
GFM_CONTRACT=contracts/gen_for_med.py on v2.3, the code of the 1,000-trial record. Tests marked v24_only run on v2.4 and
v2.4.1, v241_only on v2.4.1 only; tests of older behaviour that a later version changed are marked v23_only or v24_exact.
"""
import copy
import json
import os
import sys
import types
from datetime import datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = os.environ.get("GFM_CONTRACT", str(ROOT / "contracts" / "gen_for_med_v241.py"))
IS_V24 = 'VERSION = "gen-for-med v2.4' in Path(CONTRACT).read_text()       # v2.4 and v2.4.1
IS_V241 = 'VERSION = "gen-for-med v2.4.1' in Path(CONTRACT).read_text()
v241_only = pytest.mark.skipif(not IS_V241, reason="v2.4.1 behaviour (audit 3)")
v24_exact = pytest.mark.skipif(not IS_V24 or IS_V241, reason="v2.4 behaviour that v2.4.1 changed (audit 3)")
v24_only = pytest.mark.skipif(not IS_V24, reason="v2.4 behaviour (audit 2)")
v23_only = pytest.mark.skipif(IS_V24, reason="v2.3 behaviour that v2.4 changed (audit 2)")
BEGIN, END = "# ==== gfm_core: begin", "# ==== gfm_core: end ===="
CTGOV_RE = r"^https://clinicaltrials\.gov/api/v2/studies\?"
EPMC_PMID_RE = r"^https://www\.ebi\.ac\.uk/europepmc/webservices/rest/search\?query=%28EXT_ID"
EPMC_NCT_RE = r"^https://www\.ebi\.ac\.uk/europepmc/webservices/rest/search\?query=%22NCT"
EXTRA_RE = r"^https://pubmed\.ncbi\.nlm\.nih\.gov/"
FULLTEXT_RE = r"^https://www\.ebi\.ac\.uk/europepmc/webservices/rest/PMC\d+/fullTextXML$"
PROMPT_RE = r"(?s)You judge, for each finished clinical trial below"
DEPLOY = "2026-12-07T08:00:00.000000Z"


def core_namespace(path: str = CONTRACT) -> types.SimpleNamespace:
    src = Path(path).read_text()
    block = src[src.index(BEGIN):src.index(END) + len(END)]
    ns = {"__name__": "gfm_core_block"}
    exec(compile(block, path + ":core", "exec"), ns)
    return types.SimpleNamespace(**ns)


@pytest.fixture(scope="session")
def C():
    return core_namespace()


def nct(i: int) -> str:
    return f"NCT0900{i:04d}"


def analysis(p="0.003", method="Log Rank", hyp="SUPERIORITY", param="Hazard Ratio (HR)", value="0.71", lo="0.58", hi="0.86", **kw):
    a = {"groupIds": ["OG000", "OG001"], "pValue": p, "statisticalMethod": method, "nonInferiorityType": hyp,
         "paramType": param, "paramValue": value, "ciPctValue": "95", "ciLowerLimit": lo, "ciUpperLimit": hi}
    a.update(kw)
    return {k: v for k, v in a.items() if v is not None}


def result(title="Overall Survival", analyses=None, description="Time from randomization to death from any cause.", values=("18.2", "14.1")):
    return {"type": "PRIMARY", "title": title, "description": description, "unitOfMeasure": "months",
            "groups": [{"id": "OG000", "title": "Exampletinib"}, {"id": "OG001", "title": "Placebo"}],
            "classes": [{"categories": [{"measurements": [{"groupId": "OG000", "value": values[0]}, {"groupId": "OG001", "value": values[1]}]}]}],
            "analyses": [analysis()] if analyses is None else analyses}


def study(n=1, status="COMPLETED", primaries=(("Overall Survival", "Time from randomization to death from any cause."),), results=None,
          has_results=True, why_stopped=None, refs=(), phases=("PHASE3",), conditions=("Breast Cancer",),
          interventions=(("DRUG", "Exampletinib"), ("DRUG", "Placebo")), sponsor_class="OTHER", sponsor="Northwind Oncology Group",
          enrollment=600, official_title="A Randomized Phase 3 Study of Exampletinib Versus Placebo in Advanced Breast Cancer",
          eligibility="Inclusion Criteria: HER2-positive disease. Exclusion Criteria: prior EGFR therapy.", study_type="INTERVENTIONAL",
          allocation="RANDOMIZED", arms=2, last_update="2021-05-04", summary="This study compares exampletinib with placebo.",
          acronym="NORTH-1", pcd="2019-06"):
    s = {"protocolSection": {
        "identificationModule": {"nctId": nct(n) if isinstance(n, int) else n, "briefTitle": f"Exampletinib Trial {n}",
                                 "officialTitle": official_title, "acronym": acronym},
        "statusModule": {"overallStatus": status, "startDateStruct": {"date": "2015-02-01"}, "primaryCompletionDateStruct": {"date": pcd},
                         "lastUpdatePostDateStruct": {"date": last_update}},
        "sponsorCollaboratorsModule": {"leadSponsor": {"name": sponsor, "class": sponsor_class}},
        "descriptionModule": {"briefSummary": summary},
        "conditionsModule": {"conditions": list(conditions)},
        "designModule": {"studyType": study_type, "phases": list(phases), "enrollmentInfo": {"count": enrollment, "type": "ACTUAL"},
                         "designInfo": {"allocation": allocation, "maskingInfo": {"masking": "DOUBLE"}}},
        "armsInterventionsModule": {"armGroups": [{"label": f"Arm {i}"} for i in range(arms)],
                                    "interventions": [{"type": t, "name": nm} for t, nm in interventions]},
        "outcomesModule": {"primaryOutcomes": [{"measure": m, "description": d, "timeFrame": "up to 5 years"} for m, d in primaries]},
        "eligibilityModule": {"eligibilityCriteria": eligibility},
        "referencesModule": {"references": [{"pmid": p, "type": t} for p, t in refs]},
    }, "hasResults": has_results}
    if why_stopped:
        s["protocolSection"]["statusModule"]["whyStopped"] = why_stopped
    if has_results:
        s["resultsSection"] = {"outcomeMeasuresModule": {"outcomeMeasures": [result()] if results is None else list(results)}}
    return s


def paper(pmid="31000001", n=1, title=None, abstract=None, cited=120, year="2020"):
    return {"pmid": pmid, "title": title or f"Exampletinib in advanced breast cancer (NORTH-{n})",
            "abstractText": abstract if abstract is not None else
            (f"Background: We ran a phase 3 trial. Methods: Patients were randomized (ClinicalTrials.gov number, {nct(n)}). "
             "Results: The trial met its primary end point; overall survival was longer with exampletinib (hazard ratio, 0.71). "
             "Conclusions: Exampletinib prolonged overall survival."),
            "journalTitle": "Journal of Example Oncology", "pubYear": year, "citedByCount": cited}


def ctgov_body(*studies) -> str:
    return json.dumps({"studies": list(studies)})


def epmc_body(*recs) -> str:
    return json.dumps({"hitCount": len(recs), "resultList": {"result": list(recs)}})


def ans(n=1, verdict="MET", design="SUPERIORITY", segment="R.result.1.analysis.1", quote="p-value 0.003", why="Met its primary endpoint.") -> dict:
    return {"nct": nct(n) if isinstance(n, int) else n, "verdict": verdict, "design": design, "segment": segment, "quote": quote, "why": why}


def model(*answers) -> dict:
    return {"trials": list(answers)}


class Env:
    pass


def make_env(direct_vm, direct_deploy):
    direct_vm.warp(DEPLOY)
    e = Env()
    e.vm, e.c = direct_vm, direct_deploy(CONTRACT)
    e.now = ts(DEPLOY)
    return e


@pytest.fixture
def env(direct_vm, direct_deploy):
    return make_env(direct_vm, direct_deploy)


def ts(s: str) -> int:
    return int(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())


def warp(e, seconds: int):
    e.now += seconds
    e.vm.warp(datetime.fromtimestamp(e.now, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000000Z"))


def serve(e, studies, by_pmid=(), by_nct=(), answer=None, ctgov_status=200, epmc_status=200, extra=None, extra_status=200, fulltext=None):
    """Replace every mock: the registry batch, the two Europe PMC searches, an optional extra page and the model."""
    e.vm.clear_mocks()
    e.vm.mock_web(CTGOV_RE, {"status": ctgov_status, "body": ctgov_body(*studies) if ctgov_status == 200 else "error"})
    e.vm.mock_web(EPMC_PMID_RE, {"status": epmc_status, "body": epmc_body(*by_pmid)})
    e.vm.mock_web(EPMC_NCT_RE, {"status": epmc_status, "body": epmc_body(*by_nct)})
    if extra is not None:
        e.vm.mock_web(EXTRA_RE, {"status": extra_status, "body": extra})
    if fulltext is not None:
        e.vm.mock_web(FULLTEXT_RE, {"status": 200, "body": fulltext})
    if answer is not None:
        e.vm.mock_llm(PROMPT_RE, answer if isinstance(answer, str) else json.dumps(answer))


def submit(e, studies, answer=None, ncts=None, **kw):
    serve(e, studies, answer=answer, **kw)
    ids = ncts or ",".join(s["protocolSection"]["identificationModule"]["nctId"] for s in studies)
    return e.c.submit(ids)


def leader(e) -> dict:
    return copy.deepcopy(json.loads(json.dumps(e.vm._captured_validators[-1][0])))
