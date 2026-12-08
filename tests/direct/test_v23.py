"""Contract v2.3: the fixes for the independent audit of 7 Dec 2026 (audit items C2, H2, H3, H7, H8, L6, L7, M6).

The auditor's seven probes (A1 to A7) each passed when the weakness was present; here each is turned round and must
now fail to reproduce. Tests named test_kill_M* pin the three rules whose mutations survived the v2.2 suite."""
import pytest

from .common import *  # noqa: F401,F403
from .test_core import chk

def addr(ch: str):
    from genlayer.py.types import Address
    return Address(bytes.fromhex(ch * 40))


# ---------------------------------------------------------------- H2: "..." quotes and the survival aliases


def test_A1_distant_pieces_are_not_joined(C):
    ab = ("Background: phase 3. Methods: The primary end point was overall survival. " + "Patients were followed for a median of 5 years. " * 30 +
          "Results: Overall survival did not differ (hazard ratio 0.97; P=0.71). Progression-free survival, a secondary end point, "
          "was significantly improved with exampletinib (hazard ratio 0.62; P<0.001).")
    q = "The primary end point was overall survival ... was significantly improved with exampletinib (hazard ratio 0.62; P<0.001)"
    r = chk(C, ans(segment="P31000001.abstract", quote=q), paper_rec=paper(abstract=ab), has_results=False)
    assert (r["verdict"], r["code"]) == ("UNCLEAR", "Q_NOT_ON_PAGE")


def test_A2_ellipsis_cannot_hide_a_not(C):
    p = paper(abstract="The primary end point was not met. In exploratory analyses, the response end point was met in the high-dose group.")
    r = chk(C, ans(segment="P31000001.abstract", quote="The primary end point ... was met"), paper_rec=p, has_results=False)
    assert (r["verdict"], r["code"]) == ("UNCLEAR", "Q_NOT_ON_PAGE")
    # the same inside one sentence: the skipped words hold "not"
    p = paper(abstract="The primary end point was not met, while the response end point was met in the high-dose group.")
    r = chk(C, ans(segment="P31000001.abstract", quote="The primary end point ... was met"), paper_rec=p, has_results=False)
    assert r["code"] == "Q_NOT_ON_PAGE"


@pytest.mark.parametrize("gap,ok", [(60, True), (79, True), (120, False)])
def test_ellipsis_gap_limit(C, gap, ok):
    filler = ("in all randomized patients followed " * 10)[:gap].strip()
    ab = f"Overall survival, the primary end point, {filler} was significantly longer with exampletinib (hazard ratio 0.70; P=0.002)."
    q = "Overall survival, the primary end point ... was significantly longer with exampletinib"
    r = chk(C, ans(segment="P31000001.abstract", quote=q), paper_rec=paper(abstract=ab), has_results=False)
    assert (r["verdict"] == "MET") is ok


def test_kill_M1_one_word_pieces_refused(C):
    ab = "Overall survival was the primary end point and it was significantly longer with exampletinib (P=0.002)."
    r = chk(C, ans(segment="P31000001.abstract", quote="Overall survival was the primary end point ... longer"), paper_rec=paper(abstract=ab),
            has_results=False)
    assert r["code"] == "Q_NOT_ON_PAGE"
    r = chk(C, ans(segment="P31000001.abstract", quote="Overall survival was the primary end point ... significantly longer"),
            paper_rec=paper(abstract=ab), has_results=False)
    assert r["verdict"] == "MET"


def test_ellipsis_pieces_must_share_one_sentence(C):
    ab = "Overall survival was the primary end point. It was significantly longer with exampletinib (P=0.002)."
    r = chk(C, ans(segment="P31000001.abstract", quote="Overall survival was the primary end point ... significantly longer with exampletinib"),
            paper_rec=paper(abstract=ab), has_results=False)
    assert r["code"] == "Q_NOT_ON_PAGE"


def test_A3_pfs_hazard_ratio_is_not_overall_survival(C):
    p = paper(abstract="The hazard ratio for progression or death was 0.62 (95% CI 0.50 to 0.77; P<0.001) with exampletinib.")
    q = "The hazard ratio for progression or death was 0.62 (95% CI 0.50 to 0.77; P<0.001)"
    r = chk(C, ans(segment="P31000001.abstract", quote=q), paper_rec=p, has_results=False)
    assert (r["verdict"], r["code"]) == ("UNCLEAR", "Q_NOT_PRIMARY")


def test_kill_M13_os_alias_needs_death_from_any_cause(C):
    p = paper(abstract="With exampletinib the hazard ratio for death from any cause was 0.70 (95% CI 0.58 to 0.85; P<0.001).")
    q = "the hazard ratio for death from any cause was 0.70 (95% CI 0.58 to 0.85; P<0.001)"
    assert chk(C, ans(segment="P31000001.abstract", quote=q), paper_rec=p, has_results=False)["verdict"] == "MET"
    p = paper(abstract="With exampletinib the hazard ratio for death was 0.70 (95% CI 0.58 to 0.85; P<0.001) in the per-arm comparison.")
    q = "the hazard ratio for death was 0.70 (95% CI 0.58 to 0.85; P<0.001)"
    assert chk(C, ans(segment="P31000001.abstract", quote=q), paper_rec=p, has_results=False)["code"] == "Q_NOT_PRIMARY"


def test_bare_survival_alias_ignores_progression_free_survival(C):
    prim = (("Survival", "Time to death or permanent ventilation."),)
    p = paper(abstract="Progression-free survival was significantly longer with exampletinib (hazard ratio 0.60; P<0.001).")
    q = "Progression-free survival was significantly longer with exampletinib (hazard ratio 0.60; P<0.001)"
    assert chk(C, ans(segment="P31000001.abstract", quote=q), paper_rec=p, has_results=False, primaries=prim)["code"] == "Q_NOT_PRIMARY"
    p = paper(abstract="Survival was significantly longer with exampletinib (hazard ratio 0.60; P<0.001).")
    q = "Survival was significantly longer with exampletinib (hazard ratio 0.60; P<0.001)"
    assert chk(C, ans(segment="P31000001.abstract", quote=q), paper_rec=p, has_results=False, primaries=prim)["verdict"] == "MET"


def test_kill_M10_sentence_context_is_at_most_two_sentences(C):
    # the endpoint is named only in a sentence before the quote's own sentence: three sentences away is too far
    ab = ("The main analysis concerned overall survival in all patients. Follow-up was complete. Patients were well matched. "
          "The difference was significant (hazard ratio 0.71, P=0.003).")
    q = "Patients were well matched. The difference was significant (hazard ratio 0.71, P=0.003)"
    r = chk(C, ans(segment="P31000001.abstract", quote=q), paper_rec=paper(abstract=ab), has_results=False)
    assert r["code"] == "Q_NOT_PRIMARY"
    two = "Follow-up was complete. Patients were well matched. The difference was significant (hazard ratio 0.71, P=0.003)"
    r = chk(C, ans(segment="P31000001.abstract", quote=two), paper_rec=paper(abstract=ab), has_results=False)
    assert r["code"] == "Q_NOT_PRIMARY"
    assert C.sentence_of(ab, q) == q + "."
    # a quote over three sentences whose first sentence (unquoted part) names the endpoint: still too wide
    ab3 = "In the overall survival analysis follow-up was complete. Arms were well matched. The difference was significant (hazard ratio 0.71, P=0.003)."
    q3 = "follow-up was complete. Arms were well matched. The difference was significant (hazard ratio 0.71, P=0.003)"
    assert chk(C, ans(segment="P31000001.abstract", quote=q3), paper_rec=paper(abstract=ab3), has_results=False)["code"] == "Q_NOT_PRIMARY"


# ---------------------------------------------------------------- H7 and L7: the stored context and the direction check


def test_context_holds_the_whole_posted_analysis(C):
    r = chk(C, ans())  # quote "p-value 0.003"
    assert r["verdict"] == "MET"
    assert "Hazard Ratio (HR) 0.71 (95% CI 0.58 to 0.86)" in r["context"] and "method Log Rank" in r["context"]


def test_context_holds_the_quoted_sentence_of_a_paper(C):
    p = paper(abstract="Background: x. Results: The trial met its primary end point; overall survival was longer with exampletinib "
                       "(hazard ratio, 0.71). Conclusions: y.")
    r = chk(C, ans(segment="P31000001.abstract", quote="overall survival was longer with exampletinib"), paper_rec=p, has_results=False)
    assert r["verdict"] == "MET" and r["context"].startswith("Results: The trial met its primary end point") and "Conclusions" not in r["context"]


@pytest.mark.parametrize("value,lo,hi,comment,code", [
    ("1.45", "1.12", "1.88", None, "Q_DIRECTION"),                                     # whole interval above 1, no direction stated
    ("1.45", "1.12", "1.88", "A hazard ratio above 1 favors exampletinib.", ""),        # direction stated
    ("0.71", "0.58", "0.86", None, ""),
    ("1.45", "0.98", "1.88", None, "Q_RANGE" if IS_V24 else ""),                        # interval crosses 1: v2.3 lets the p-value govern; v2.4 refuses
])
def test_hazard_ratio_direction(C, value, lo, hi, comment, code):
    a = analysis(p="0.004", value=value, lo=lo, hi=hi, groupDescription=comment)
    r = chk(C, ans(quote="p-value 0.004"), results=[result(analyses=[a])])
    assert r["code"] == code


def test_validator_rejects_a_leader_with_a_forged_context(env):
    submit(env, [study(1)], model(ans(1)))
    from .common import leader as L
    lt = L(env)
    lt["trials"][0]["context"] = "p-value 0.003 in favour of exampletinib"
    env.vm._captured_validators[-1] = (lt,) + tuple(env.vm._captured_validators[-1][1:])
    serve(env, [study(1)], answer=model(ans(1)))
    assert env.vm.run_validator() is False


# ---------------------------------------------------------------- H3: a failed model call writes nothing


def test_A6_failed_model_call_is_not_a_ruling(env):
    r = submit(env, [study(1), study(2)], "this is not json")
    assert [t["state"] for t in r["trials"]] == ["NO_ANSWER", "NO_ANSWER"] and [t["recorded"] for t in r["trials"]] == [False, False]
    assert submit(env, [study(1)], model(ans(1)))["trials"][0]["verdict"] == "MET"


def test_validator_accepts_leader_no_answer_and_nothing_is_written(env):
    submit(env, [study(1)], "garbage")
    serve(env, [study(1)], answer=model(ans(1)))
    assert env.vm.run_validator() is True
    assert env.c.totals()["trials"] == 0


def test_validator_without_an_answer_cannot_confirm_a_decided_leader(env):
    submit(env, [study(1)], model(ans(1)))
    serve(env, [study(1)], answer="garbage")
    assert env.vm.run_validator() is False


def test_validator_without_an_answer_accepts_a_leader_unclear(env):
    submit(env, [study(1)], model(ans(1, verdict="UNCLEAR")))
    serve(env, [study(1)], answer="garbage")
    assert env.vm.run_validator() is True


def test_no_answer_is_well_formed_only_bare(C):
    assert C.well_formed({"batch": "OK", "trials": [{"nct": nct(1), "state": "NO_ANSWER", "facts": {"nct": nct(1)}}]})
    with pytest.raises(ValueError):
        C.well_formed({"batch": "OK", "trials": [{"nct": nct(1), "state": "NO_ANSWER", "facts": {}, "verdict": "MET"}]})


# ---------------------------------------------------------------- H8: reopen needs new evidence; early submission blocks nobody


def test_A4_reopen_without_new_evidence_is_refused(env):
    submit(env, [study(1)], model(ans(1)))
    warp(env, 86400)
    serve(env, [study(1)], answer=model(ans(1, verdict="UNCLEAR", quote="", segment="")))
    with pytest.raises(Exception, match="has not changed"):
        env.c.reopen(nct(1), "")
    assert env.c.get_trial(nct(1))["verdict"] == "MET"


def test_unclear_reopen_never_replaces_a_decided_verdict(env):
    submit(env, [study(1)], model(ans(1)))
    warp(env, 86400)
    serve(env, [study(1, last_update="2023-01-01")], answer=model(ans(1, verdict="UNCLEAR", quote="", segment="")))
    r = env.c.reopen(nct(1), "")
    assert r["trials"][0]["current_kept"] is True
    rec = env.c.get_trial(nct(1))
    assert rec["verdict"] == "MET" and rec["current"] == 0 and [x["verdict"] for x in rec["rulings"]] == ["MET", "UNCLEAR"]


def test_A5_one_account_cannot_use_up_the_reopens(env):
    submit(env, [study(1)], model(ans(1, verdict="UNCLEAR", quote="", segment="")))
    griefer = addr("b")
    with env.vm.prank(griefer):
        for k in range(2):
            warp(env, 86400)
            serve(env, [study(1, last_update=f"2023-0{k + 1}-01")], answer=model(ans(1, verdict="UNCLEAR", quote="", segment="")))
            env.c.reopen(nct(1), "")
        warp(env, 86400)
        serve(env, [study(1, last_update="2023-05-01")], answer=model(ans(1, verdict="UNCLEAR", quote="", segment="")))
        with pytest.raises(Exception, match="at most 2"):
            env.c.reopen(nct(1), "")
    # someone else, with real new evidence, is still heard
    page = f"<p>Trial {nct(1)}: the primary endpoint of overall survival was met (P=0.01).</p>"
    serve(env, [study(1, last_update="2023-05-01")], answer=model(ans(1, segment="X.extra", quote="the primary endpoint of overall survival was met")),
          extra=page)
    r = env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000001/")
    assert r["trials"][0]["verdict"] == "MET" and env.c.get_trial(nct(1))["verdict"] == "MET"


def test_reopen_with_the_same_page_twice_is_refused(env):
    s = study(1, has_results=False)
    submit(env, [s])
    page = f"<p>Trial {nct(1)}: the primary endpoint of overall survival was met (P=0.01).</p>"
    serve(env, [s], answer=model(ans(1, segment="X.extra", quote="the primary endpoint of overall survival was met")), extra=page)
    env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000001/")
    warp(env, 86400)
    with pytest.raises(Exception, match="already used"):
        env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000001/")


def test_A7_unfinished_trial_is_not_recorded_and_can_be_submitted_later(env):
    s = study(1, status="ACTIVE_NOT_RECRUITING", pcd="2027-11", has_results=False)
    r = submit(env, [s])
    assert (r["trials"][0]["state"], r["trials"][0]["recorded"]) == ("NOT_ELIGIBLE", False)
    assert submit(env, [study(1)], model(ans(1)))["trials"][0]["verdict"] == "MET"


def test_forecast_board_cannot_be_blocked_by_early_submission(env):
    s = study(1, status="ACTIVE_NOT_RECRUITING", pcd="2027-11", has_results=False)
    env.c.seal_forecast(nct(1), 4000, "PFS base rate from the record's own met-rate")
    submit(env, [s])  # someone submits it before it is finished: nothing is written
    with env.vm.prank(addr("c")):
        env.c.seal_forecast(nct(1), 5000, "a second forecaster, sealed after the early submission")
    submit(env, [study(1)], model(ans(1)))
    board = env.c.forecast_board()
    assert [f["verdict"] for f in board] == ["MET", "MET"] and [f["brier_e8"] for f in board] == [36000000, 25000000]


def test_finished_trial_submitted_before_its_results_is_scored_after_a_registry_update(env):
    env.c.seal_forecast(nct(1), 3000, "OS base rate from the record's own met-rate")
    submit(env, [study(1, has_results=False)])  # finished, nothing posted yet: NO_EVIDENCE
    warp(env, 86400)
    serve(env, [study(1, last_update="2027-03-01")], answer=model(ans(1)))
    env.c.reopen(nct(1), "")
    assert env.c.forecast_board()[0]["brier_e8"] == (3000 - 10000) ** 2


# ---------------------------------------------------------------- L6 and M6


def test_L6_check_preview_uses_the_month_rule(env):
    s = study(1, status="UNKNOWN", pcd="2024-01")
    r = env.c.check_preview(json.dumps(s), "", json.dumps(ans(1)))
    assert r["eligibility"] == "OK" and r["check"]["verdict"] == "MET"


def test_M6_plain_rule_reads_every_analysis_of_the_first_primary(C):
    a = [analysis(p=None, value="0.9"), analysis(p=None, value="0.8"), analysis(p=None, value="0.7"), analysis(p="0.01")]
    f = C.facts_of(study(results=[result(analyses=a)]))
    assert (f["naive"], f["naive_p"]) == ("MET", "0.01")


def test_recorded_view_never_raises(env):
    submit(env, [study(1)], model(ans(1)))
    assert env.c.recorded(f"{nct(1)},{nct(2)}") == [nct(1)]


def test_kill_M19_progression_words_block_the_weak_aliases(C):
    # "progression or death from any cause" is how PFS is defined: it is not an overall-survival result
    p = paper(abstract="The hazard ratio for disease progression or death from any cause was 0.62 (95% CI 0.50 to 0.77; P<0.001).")
    q = "The hazard ratio for disease progression or death from any cause was 0.62 (95% CI 0.50 to 0.77; P<0.001)"
    assert chk(C, ans(segment="P31000001.abstract", quote=q), paper_rec=p, has_results=False)["code"] == "Q_NOT_PRIMARY"
    prim = (("Time to death or permanent ventilation", ""),)
    p = paper(abstract="Time to progression or death was longer with exampletinib (hazard ratio 0.60; P<0.001).")
    q = "Time to progression or death was longer with exampletinib (hazard ratio 0.60; P<0.001)"
    assert chk(C, ans(segment="P31000001.abstract", quote=q), paper_rec=p, has_results=False, primaries=prim)["code"] == "Q_NOT_PRIMARY"


def test_kill_M2_sentence_finder_keeps_piece_order(C):
    text = "Survival was longer in the control group. The median was 14 months and survival was longer with exampletinib."
    q = "survival was longer ... with exampletinib"
    assert C.sentence_of(text, q) == "The median was 14 months and survival was longer with exampletinib."
    assert C.sentence_of("With exampletinib, survival was longer. Done.", q) == ""
