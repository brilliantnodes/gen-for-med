"""The contract in direct mode: submit in batches, registry-derived features stored by code, every trial state,
fetch failures, reopen with new evidence (separate from GenLayer's own appeal), the forecast board and the views."""
import json

import pytest

from .common import *  # noqa: F401,F403


def test_submit_one_met(env):
    r = submit(env, [study(1)], model(ans(1)))
    t = r["trials"][0]
    assert r["batch"] == "OK" and (t["nct"], t["state"], t["verdict"], t["design"], t["code"]) == (nct(1), "RULED", "MET", "SUPERIORITY", "")
    rec = env.c.get_trial(nct(1))
    assert rec["facts"]["phase"] == "PHASE3" and rec["facts"]["naive"] == "MET" and rec["facts"]["area"] == "BREAST"
    ru = rec["rulings"][0]
    assert ru["kind"] == "SUBMIT" and ru["quote"] == "p-value 0.003" and ru["segment"] == "R.result.1.analysis.1"
    assert len(ru["evidence_sha256"]) == 64 and ru["registry_last_update"] == "2021-05-04"


def test_batch_of_three_mixed(env):
    s = [study(1), study(2, results=[result(analyses=[analysis(p="0.40")])]), study(3, results=[result(analyses=[analysis(p="0.30")]),
         result(title="Progression-free survival", analyses=[analysis(p="0.001")])], primaries=(("Overall survival", ""), ("Progression-free survival", "")))]
    r = submit(env, s, model(ans(1), ans(2, verdict="NOT_MET", quote="p-value 0.40"), ans(3, verdict="MIXED", quote="p-value 0.30")))
    assert [t["verdict"] for t in r["trials"]] == ["MET", "NOT_MET", "MIXED"]
    assert env.c.totals()["verdicts"] == {"MET": 1, "NOT_MET": 1, "MIXED": 1}


def test_batch_of_ten(env):
    s = [study(i) for i in range(1, 11)]
    r = submit(env, s, model(*[ans(i) for i in range(1, 11)]))
    assert len(r["trials"]) == 10 and all(t["verdict"] == "MET" for t in r["trials"])
    assert env.c.totals()["trials"] == 10 and env.c.totals()["batches"] == 1


@pytest.mark.parametrize("ids,msg", [(",".join(nct(i) for i in range(1, 12)), "1 to 10"), ("", "1 to 10"), ("NCT123", "8 digits"),
                                     (f"{nct(1)},{nct(1)}", "twice"), ("NCT0900000A", "8 digits")])
def test_submit_bad_lists(env, ids, msg):
    serve(env, [study(1)])
    with pytest.raises(Exception, match=msg):
        env.c.submit(ids)


def test_submit_lowercase_and_spaces_normalised(env):
    serve(env, [study(1)], answer=model(ans(1)))
    r = env.c.submit(" nct09000001 ")
    assert r["trials"][0]["nct"] == nct(1)


def test_resubmit_rejected(env):
    submit(env, [study(1)], model(ans(1)))
    with pytest.raises(Exception, match="already recorded"):
        submit(env, [study(1), study(2)], model(ans(1), ans(2)))
    assert env.c.totals()["trials"] == 1


def test_not_found(env):
    r = submit(env, [study(1)], model(ans(1)), ncts=f"{nct(1)},{nct(77)}")
    assert [t["state"] for t in r["trials"]] == ["RULED", "NOT_FOUND"]
    assert r["trials"][1]["recorded"] is False  # v2.3: nothing is written for a trial the registry does not know
    with pytest.raises(Exception, match="not recorded"):
        env.c.get_trial(nct(77))


def test_not_eligible_needs_no_model(env):
    r = submit(env, [study(1, status="RECRUITING")])
    assert r["trials"][0]["state"] == "NOT_ELIGIBLE" and r["trials"][0]["verdict"] == ""
    assert r["trials"][0]["recorded"] is False and env.c.totals()["trials"] == 0
    # v2.3 (audit H8/A7): an early submission blocks nobody; once finished, the trial can be submitted
    assert submit(env, [study(1)], model(ans(1)))["trials"][0]["verdict"] == "MET"


def test_no_evidence_needs_no_model(env):
    r = submit(env, [study(1, has_results=False)])
    assert r["trials"][0]["state"] == "NO_EVIDENCE"
    assert env.c.totals()["states"] == {"NO_EVIDENCE": 1}


def test_terminated_without_results_is_read_from_why_stopped(env):
    s = study(1, status="TERMINATED", has_results=False, why_stopped="Slow accrual.")
    r = submit(env, [s], model(ans(1, verdict="STOPPED_OTHER", segment="R.why_stopped", quote="Slow accrual.", design="SUPERIORITY")))
    assert (r["trials"][0]["state"], r["trials"][0]["verdict"]) == ("RULED", "STOPPED_OTHER")


def test_paper_only_trial(env):
    s = study(1, has_results=False, refs=(("31000001", "RESULT"),))
    r = submit(env, [s], model(ans(1, segment="P31000001.abstract", quote="The trial met its primary end point")), by_pmid=[paper("31000001")])
    t = r["trials"][0]
    assert (t["state"], t["verdict"], t["segment"]) == ("RULED", "MET", "P31000001.abstract")
    assert env.c.get_trial(nct(1))["rulings"][0]["paper"] == {"pmid": "31000001", "journal": "Journal of Example Oncology", "year": "2020",
                                                                 "title": "Exampletinib in advanced breast cancer (NORTH-1)"}
    assert "P31000001.abstract" in env.c.get_trial(nct(1))["rulings"][0]["segment_ids"]


def test_paper_found_by_registry_number(env):
    s = study(1, has_results=False)
    r = submit(env, [s], model(ans(1, segment="P31000001.abstract", quote="The trial met its primary end point")), by_nct=[paper("31000001")])
    assert r["trials"][0]["verdict"] == "MET"


def test_registry_down_writes_nothing(env):
    r = submit(env, [study(1)], model(ans(1)), ctgov_status=503)
    assert r == {"batch": "FETCH_FAILED", "trials": []}
    assert env.c.totals()["trials"] == 0
    r = submit(env, [study(1)], model(ans(1)))
    assert r["trials"][0]["verdict"] == "MET"


def test_europe_pmc_down_still_reads_the_registry(env):
    r = submit(env, [study(1)], model(ans(1)), epmc_status=500)
    assert r["trials"][0]["verdict"] == "MET"


def test_model_omits_a_trial(env):
    r = submit(env, [study(1), study(2)], model(ans(1)))
    t2 = r["trials"][1]
    # v2.3 (audit H3): no answer is not a ruling: nothing is written and the trial can be sent again
    assert (t2["state"], t2["recorded"]) == ("NO_ANSWER", False) and env.c.totals()["trials"] == 1
    assert submit(env, [study(2)], model(ans(2)))["trials"][0]["verdict"] == "MET"


def test_model_garbage(env):
    r = submit(env, [study(1), study(2)], "I cannot help with that")
    assert [t["state"] for t in r["trials"]] == ["NO_ANSWER", "NO_ANSWER"] and env.c.totals()["trials"] == 0


def test_invented_quote_is_stored_as_unclear(env):
    r = submit(env, [study(1)], model(ans(1, quote="p-value 0.0000001 in favour of exampletinib")))
    t = r["trials"][0]
    assert (t["verdict"], t["code"]) == ("UNCLEAR", "Q_NOT_ON_PAGE")
    assert env.c.get_trial(nct(1))["rulings"][0]["model_verdict"] == "MET"


def test_secondary_trap_end_to_end(env):
    p = paper(abstract=f"Trial {nct(1)}. The primary endpoint of overall survival was not met. The trial met a key secondary endpoint of response rate.")
    s = study(1, has_results=False, refs=(("31000001", "RESULT"),))
    r = submit(env, [s], model(ans(1, segment="P31000001.abstract", quote="The trial met a key secondary endpoint of response rate.")), by_pmid=[p])
    assert r["trials"][0]["code"] == "Q_SECONDARY"


# ---------------------------------------------------------------- views


def filled(env):
    s = [study(1), study(2, conditions=("Amyotrophic Lateral Sclerosis",), phases=("PHASE2",), results=[result(analyses=[analysis(p="0.50")])]),
         study(3, conditions=("Lung Cancer",), sponsor_class="INDUSTRY"), study(4, has_results=False)]
    submit(env, s, model(ans(1), ans(2, verdict="NOT_MET", quote="p-value 0.50"), ans(3)))


def test_tally_by_area_and_phase(env):
    filled(env)
    assert env.c.tally("area") == {"BREAST": {"MET": 1}, "ALS": {"NOT_MET": 1}, "LUNG": {"MET": 1}}
    assert env.c.tally("phase") == {"PHASE3": {"MET": 2}, "PHASE2": {"NOT_MET": 1}}
    assert env.c.tally("design") == {"SUPERIORITY": {"MET": 2, "NOT_MET": 1}}
    assert env.c.tally("sponsor_class") == {"OTHER": {"MET": 1, "NOT_MET": 1}, "INDUSTRY": {"MET": 1}}


def test_tally_bad_dimension(env):
    with pytest.raises(Exception, match="dimension"):
        env.c.tally("sponsor")


def test_totals_and_list(env):
    filled(env)
    t = env.c.totals()
    assert t["trials"] == 4 and t["states"] == {"RULED": 3, "NO_EVIDENCE": 1} and t["rulings"] == 4
    rows = env.c.list_trials(1, 2)
    assert [r["nct"] for r in rows] == [nct(2), nct(3)] and rows[0]["area"] == "ALS" and rows[0]["naive"] == "NOT_MET"
    assert env.c.list_trials(10, 5) == []


@pytest.mark.parametrize("a,b", [(-1, 5), (0, 0), (0, 101)])
def test_list_bad_args(env, a, b):
    with pytest.raises(Exception, match="count"):
        env.c.list_trials(a, b)


def test_get_unknown_trial_and_ruling(env):
    with pytest.raises(Exception, match="not recorded"):
        env.c.get_trial(nct(9))
    with pytest.raises(Exception, match="no such ruling"):
        env.c.get_ruling(0)


def test_check_preview(env):
    out = env.c.check_preview(json.dumps(study(1)), "", json.dumps(ans(1)))
    assert out["eligibility"] == "OK" and out["check"]["verdict"] == "MET" and "R.result.1.analysis.1" in out["segments"]
    with pytest.raises(Exception, match="JSON"):
        env.c.check_preview("{", "", "{}")


# ---------------------------------------------------------------- reopen (new evidence) vs GenLayer's appeal (same input)


def test_reopen_needs_a_day(env):
    submit(env, [study(1, has_results=False)])
    serve(env, [study(1, has_results=False, last_update="2022-01-10")])
    env.c.reopen(nct(1), "")
    with pytest.raises(Exception, match="once a day"):
        serve(env, [study(1, last_update="2022-02-10")], answer=model(ans(1)))
        env.c.reopen(nct(1), "")


def test_reopen_after_results_are_posted(env):
    submit(env, [study(1, has_results=False)])
    warp(env, 86400)
    serve(env, [study(1, last_update="2022-01-10")], answer=model(ans(1)))
    r = env.c.reopen(nct(1), "")
    assert r["trials"][0]["verdict"] == "MET"
    rec = env.c.get_trial(nct(1))
    assert [x["kind"] for x in rec["rulings"]] == ["SUBMIT", "REOPEN"] and [x["state"] for x in rec["rulings"]] == ["NO_EVIDENCE", "RULED"]
    assert rec["current"] == 1 and rec["reopens"] == 1 and rec["rulings"][1]["registry_last_update"] == "2022-01-10"


def test_reopen_with_extra_page(env):
    s = study(1, has_results=False)
    submit(env, [s])
    warp(env, 86400)
    page = f"<html><body><p>Trial {nct(1)}: the primary endpoint of overall survival was met (P=0.01).</p></body></html>"
    serve(env, [s], answer=model(ans(1, segment="X.extra", quote="the primary endpoint of overall survival was met")), extra=page)
    r = env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000001/")
    assert (r["trials"][0]["state"], r["trials"][0]["verdict"]) == ("RULED", "MET")
    assert env.c.get_trial(nct(1))["rulings"][1]["extra_url"] == "https://pubmed.ncbi.nlm.nih.gov/31000001/"


def test_extra_page_that_does_not_name_the_trial_is_ignored(env):
    s = study(1, has_results=False)
    submit(env, [s])
    warp(env, 86400)
    serve(env, [s], answer=model(ans(1, segment="X.extra", quote="the primary endpoint was met")),
          extra="<p>Some other trial: the primary endpoint was met.</p>")
    with pytest.raises(Exception, match="does not name"):  # v2.3: no new evidence, nothing written
        env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000009/")
    assert len(env.c.get_trial(nct(1))["history"]) == 1


@pytest.mark.parametrize("url,msg", [("http://pubmed.ncbi.nlm.nih.gov/1", "https"), ("https://evil.example.com/x", "host"),
                                     ("https://www.fda.gov@evil.com/x", "host"), ("https://pubmed.ncbi.nlm.nih.gov/a b", "spaces")])
def test_reopen_url_rules(env, url, msg):
    submit(env, [study(1)], model(ans(1)))
    warp(env, 86400)
    with pytest.raises(Exception, match=msg):
        env.c.reopen(nct(1), url)


def test_reopen_unknown_trial(env):
    with pytest.raises(Exception, match="already recorded"):
        env.c.reopen(nct(1), "")


def test_reopen_limit(env):
    submit(env, [study(1)], model(ans(1)))
    for k in range(2):
        warp(env, 86400)
        serve(env, [study(1, last_update=f"2022-0{k + 1}-10")], answer=model(ans(1)))
        env.c.reopen(nct(1), "")
    warp(env, 86400)
    serve(env, [study(1, last_update="2022-05-10")], answer=model(ans(1)))
    with pytest.raises(Exception, match="at most 2"):
        env.c.reopen(nct(1), "")
    assert len(env.c.get_trial(nct(1))["history"]) == 3


def test_reopen_can_change_the_verdict_and_keeps_history(env):
    submit(env, [study(1)], model(ans(1)))
    warp(env, 86400)
    serve(env, [study(1, results=[result(analyses=[analysis(p="0.20")])], last_update="2023-02-02")],
          answer=model(ans(1, verdict="NOT_MET", quote="p-value 0.20")))
    env.c.reopen(nct(1), "")
    rec = env.c.get_trial(nct(1))
    assert rec["verdict"] == "NOT_MET" and [x["verdict"] for x in rec["rulings"]] == ["MET", "NOT_MET"]


def test_reopen_fetch_failure_changes_nothing(env):
    submit(env, [study(1)], model(ans(1)))
    warp(env, 86400)
    serve(env, [study(1)], answer=model(ans(1)), ctgov_status=500)
    assert env.c.reopen(nct(1), "")["batch"] == "FETCH_FAILED"
    assert len(env.c.get_trial(nct(1))["history"]) == 1


# ---------------------------------------------------------------- the sealed forecast board


def test_forecast_then_score(env):
    env.c.seal_forecast(nct(1), 6500, "Base rate 58% (Del Paggio 2021) + PFS endpoint adjustment.")
    b = env.c.forecast_board()
    assert b[0]["prob_bp"] == 6500 and b[0]["brier_e8"] is None
    submit(env, [study(1)], model(ans(1)))
    b = env.c.forecast_board()
    assert b[0]["verdict"] == "MET" and b[0]["brier_e8"] == (6500 - 10000) ** 2


def test_forecast_not_met_and_unclear_scoring(env):
    env.c.seal_forecast(nct(1), 3000, "Base rate formula version 1.")
    env.c.seal_forecast(nct(2), 3000, "Base rate formula version 1.")
    submit(env, [study(1, results=[result(analyses=[analysis(p="0.50")])]), study(2)],
           model(ans(1, verdict="NOT_MET", quote="p-value 0.50"), ans(2, verdict="UNCLEAR")))
    b = {x["nct"]: x for x in env.c.forecast_board()}
    assert b[nct(1)]["brier_e8"] == 3000 ** 2 and b[nct(2)]["brier_e8"] is None


@pytest.mark.parametrize("p,f,msg", [(-1, "formula text here", "prob_bp"), (10001, "formula text here", "prob_bp"), (5000, "short", "formula")])
def test_forecast_bad_args(env, p, f, msg):
    with pytest.raises(Exception, match=msg):
        env.c.seal_forecast(nct(1), p, f)


def test_forecast_once_per_account_and_before_ruling(env):
    env.c.seal_forecast(nct(1), 5000, "Base rate formula version 1.")
    with pytest.raises(Exception, match="already sealed"):
        env.c.seal_forecast(nct(1), 5100, "Base rate formula version 1.")
    submit(env, [study(2)], model(ans(2)))
    with pytest.raises(Exception, match="already ruled"):
        env.c.seal_forecast(nct(2), 5000, "Base rate formula version 1.")


def test_forecast_allowed_for_no_evidence_trial(env):
    submit(env, [study(1, has_results=False)])
    assert env.c.seal_forecast(nct(1), 4000, "Base rate formula version 1.")["prob_bp"] == 4000


def test_each_trial_gets_its_own_paper(env):
    s = [study(1, has_results=False), study(2, has_results=False)]
    p1, p2 = paper("31000001", n=1), paper("31000002", n=2)
    r = submit(env, s, model(ans(1, segment="P31000001.abstract", quote="The trial met its primary end point"),
                             ans(2, segment="P31000001.abstract", quote="The trial met its primary end point")), by_nct=[p1, p2])
    assert [t["verdict"] for t in r["trials"]] == ["MET", "MET"] and r["trials"][1]["segment"] == "P31000002.abstract"
    assert env.c.get_trial(nct(2))["rulings"][0]["paper"]["pmid"] == "31000002"


def test_derived_paper_end_to_end(env):
    s = study(1, has_results=False, refs=(("31000002", "DERIVED"),))
    p = paper("31000002", abstract="Results: the primary end point of overall survival was met (HR 0.71; P=0.002).")
    p["pubTypeList"] = {"pubType": ["Journal Article", "Randomized Controlled Trial"]}
    r = submit(env, [s], model(ans(1, segment="P31000002.abstract", quote="the primary end point of overall survival was met")), by_pmid=[p])
    assert r["trials"][0]["verdict"] == "MET"


def test_fulltext_read_for_trial_without_posted_p(env):
    from .test_core import JATS
    s = study(1, has_results=False, refs=(("31000001", "RESULT"),))
    p = paper("31000001", abstract=f"Trial {nct(1)}. Methods only.")
    p.update({"pmcid": "PMC7000001", "isOpenAccess": "Y"})
    a = model(ans(1, segment="P31000001.results.1", quote="Overall survival was longer with exampletinib (median 18.2 vs 14.1 months"))
    r = submit(env, [s], a, by_pmid=[p], fulltext=JATS)
    assert r["trials"][0]["verdict"] == "MET"
    assert "P31000001.results.1" in env.c.get_trial(nct(1))["rulings"][0]["segment_ids"]


def test_second_paper_from_the_trials_own_search(env):
    s = study(1, has_results=False, refs=(("31000009", "RESULT"),))
    linked = paper("31000009", title="A genetics side study", abstract="Genotypes of 1,000 patients.")
    found = paper("31000001")
    r = submit(env, [s], model(ans(1, segment="P31000001.abstract", quote="The trial met its primary end point")), by_pmid=[linked], by_nct=[found])
    t = env.c.get_trial(nct(1))["rulings"][0]
    assert r["trials"][0]["verdict"] == "MET" and "P31000009.abstract" in t["segment_ids"] and "P31000001.abstract" in t["segment_ids"]


def test_lapsed_registry_status_with_no_text_is_no_evidence(env):
    r = submit(env, [study(1, status="UNKNOWN", pcd="2024-01", has_results=False)])
    assert r["trials"][0]["state"] == "NO_EVIDENCE"
    r = submit(env, [study(2, status="UNKNOWN", pcd="2027-06", has_results=False)])
    assert r["trials"][0]["state"] == "NOT_ELIGIBLE"


def test_rulings_record_the_contract_version(env):
    submit(env, [study(1)], model(ans(1)))
    assert env.c.get_trial(nct(1))["rulings"][0]["version"].startswith(("gen-for-med v2.4" if IS_V24 else "gen-for-med v2.3"))
    assert env.c.version().startswith(("gen-for-med v2.4" if IS_V24 else "gen-for-med v2.3"))
