"""Consensus (DESIGN.md section 5): a validator fetches the batch itself, requires identical registry facts and
states, checks the leader's quotes on its own copy without a model, reads with its own model and requires the same
verdict and design for every trial the leader did not mark UNCLEAR."""
import copy

import pytest

from .common import *  # noqa: F401,F403

TWO = [study(1), study(2, results=[result(analyses=[analysis(p="0.40")])])]
TWO_ANS = model(ans(1), ans(2, verdict="NOT_MET", quote="p-value 0.40"))


def first(env, studies=TWO, answer=TWO_ANS, **kw):
    submit(env, studies, answer, **kw)
    return leader(env)


def test_honest_leader_accepted(env):
    first(env)
    assert env.vm.run_validator() is True


def test_validator_quoting_differently_same_verdict_accepts(env):
    first(env)
    serve(env, TWO, answer=model(ans(1, segment="R.result.1.analysis.1.estimate", quote="Hazard Ratio (HR) 0.71"), ans(2, verdict="NOT_MET", quote="p-value 0.40")))
    assert env.vm.run_validator() is True


def test_validator_other_verdict_rejects(env):
    first(env)
    serve(env, TWO, answer=model(ans(1), ans(2, verdict="MIXED", quote="p-value 0.40")))
    assert env.vm.run_validator() is False


def test_validator_other_design_rejects(env):
    first(env)
    serve(env, TWO, answer=model(ans(1, design="NON_INFERIORITY"), ans(2, verdict="NOT_MET", quote="p-value 0.40")))
    assert env.vm.run_validator() is False


def test_validator_whose_check_turns_unclear_rejects(env):
    first(env)
    serve(env, TWO, answer=model(ans(1, quote="not on the page at all"), ans(2, verdict="NOT_MET", quote="p-value 0.40")))
    assert env.vm.run_validator() is False


def test_leader_unclear_accepted_by_anyone(env):
    first(env, answer=model(ans(1, verdict="UNCLEAR"), ans(2, verdict="NOT_MET", quote="p-value 0.40")))
    serve(env, TWO, answer=TWO_ANS)
    assert env.vm.run_validator() is True


def test_leader_marked_unclear_by_code_accepted(env):
    first(env, answer=model(ans(1, quote="invented"), ans(2, verdict="NOT_MET", quote="p-value 0.40")))
    serve(env, TWO, answer=TWO_ANS)
    assert env.vm.run_validator() is True


def test_validator_registry_differs_rejects(env):
    first(env)
    serve(env, [study(1, last_update="2026-12-07"), TWO[1]], answer=TWO_ANS)
    assert env.vm.run_validator() is False


def test_validator_registry_down_rejects(env):
    first(env)
    serve(env, TWO, answer=TWO_ANS, ctgov_status=503)
    assert env.vm.run_validator() is False


def test_leader_fetch_failed_accepted(env):
    submit(env, TWO, TWO_ANS, ctgov_status=503)
    serve(env, TWO, answer=TWO_ANS)
    assert env.vm.run_validator() is True


def test_validator_without_the_paper_rejects_a_paper_quote(env):
    s = [study(1, has_results=False, refs=(("31000001", "RESULT"),))]
    first(env, studies=s, answer=model(ans(1, segment="P31000001.abstract", quote="The trial met its primary end point")), by_pmid=[paper("31000001")])
    serve(env, s, answer=model(ans(1, segment="P31000001.abstract", quote="The trial met its primary end point")), epmc_status=500)
    assert env.vm.run_validator() is False


def test_validator_model_error_rejects_a_verdict(env):
    first(env)
    serve(env, TWO, answer="{not json")
    assert env.vm.run_validator() is False


@pytest.mark.parametrize("mutate", [
    lambda L: L["trials"][0].__setitem__("verdict", "NOT_MET"),                         # flips a verdict
    lambda L: L["trials"][0].__setitem__("quote", "p-value 0.0001 strongly favours"),   # invented quote
    lambda L: L["trials"][0].__setitem__("segment", "R.title"),                         # quote moved to another segment
    lambda L: L["trials"][0]["facts"].__setitem__("phase", "PHASE2"),                   # edits a registry fact
    lambda L: L["trials"][0]["facts"].__setitem__("naive", "NOT_MET"),                  # edits the plain rule
    lambda L: L["trials"][1].__setitem__("state", "NO_EVIDENCE"),                       # hides a trial
    lambda L: L["trials"].reverse(),                                                    # reorders the batch
    lambda L: L["trials"].pop(),                                                        # drops a trial
    lambda L: L["trials"][0].__setitem__("bonus", "x" * 10),                            # smuggles a field
    lambda L: L["trials"][1].__setitem__("verdict", "MET"),                             # MET against p = 0.40
    lambda L: L["trials"][0].__setitem__("design", "NON_INFERIORITY"),                  # changes the design
    lambda L: L.__setitem__("batch", "MAYBE"),                                          # malformed
])
def test_lying_leader_rejected(env, mutate):
    L = first(env)
    bad = copy.deepcopy(L)
    mutate(bad)
    serve(env, TWO, answer=TWO_ANS)
    assert env.vm.run_validator(leader_result=bad) is False


def test_leader_error_rejected(env):
    first(env)
    assert env.vm.run_validator(leader_error=Exception("boom")) is False


def test_leader_fetch_failed_with_trials_is_malformed(env):
    first(env)
    assert env.vm.run_validator(leader_result={"batch": "FETCH_FAILED", "trials": [{"nct": nct(1)}]}) is False


def test_validator_accepts_unclear_quote_mismatch_between_nodes(env):
    """A leader UNCLEAR stores no verdict: any validator agrees, even one whose own model found MET."""
    first(env, answer=model(ans(1, verdict="UNCLEAR"), ans(2, verdict="UNCLEAR")))
    serve(env, TWO, answer=model(ans(1), ans(2, verdict="NOT_MET", quote="p-value 0.40")))
    assert env.vm.run_validator() is True


def test_states_must_match_even_without_model(env):
    s = [study(1, status="RECRUITING")]
    first(env, studies=s, answer=None)
    serve(env, [study(1)], answer=model(ans(1)))
    assert env.vm.run_validator() is False
    serve(env, s)
    assert env.vm.run_validator() is True


def test_reopen_validator_checks_the_extra_page(env):
    s = study(1, has_results=False)
    submit(env, [s])
    warp(env, 86400)
    page = f"<p>Trial {nct(1)}: the primary endpoint of overall survival was met (P=0.01).</p>"
    a = model(ans(1, segment="X.extra", quote="the primary endpoint of overall survival was met"))
    serve(env, [s], answer=a, extra=page)
    env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000001/")
    assert env.vm.run_validator() is True
    serve(env, [s], answer=a, extra="<p>gone</p>")
    assert env.vm.run_validator() is False
