"""Contract v2.4 (second independent audit, 8 Dec 2026): reopen links compared without query string or fragment, a
decided reopen ruling replaces the current verdict only when it rests on new substance, each stored record read once
per call in reopen and forecast_board, no verdict on a registered definition, no superiority MET on a range that
includes no difference, and a per-account forecast cap. Skipped when the suite runs on v2.3 (GFM_CONTRACT)."""
import contextlib

import pytest

from .common import *  # noqa: F401,F403
from .test_core import chk
from .test_v23 import addr

pytestmark = v24_only

PAGE = "https://pubmed.ncbi.nlm.nih.gov/31000001/"
NEW_RESULT = "the primary endpoint of overall survival was met (P=0.01)"


def page(n=1, text=NEW_RESULT):
    return f"<html><body><p>Trial {nct(n)}: {text}.</p></body></html>"


@contextlib.contextmanager
def count_reads(key):
    """Counts reads of one key from any TreeMap while the block runs (the trials map is keyed by registry number)."""
    from genlayer.py.storage.tree_map import TreeMap
    orig, hits = TreeMap.__getitem__, []

    def counted(self, k):
        if k == key:
            hits.append(k)
        return orig(self, k)

    TreeMap.__getitem__ = counted
    try:
        yield hits
    finally:
        TreeMap.__getitem__ = orig


# ---------------------------------------------------------------- reopen links: query strings, fragments, spelling


@pytest.mark.parametrize("a,b", [
    ("https://pubmed.ncbi.nlm.nih.gov/31000001/?v=0", "https://pubmed.ncbi.nlm.nih.gov/31000001/?v=1"),
    ("https://pubmed.ncbi.nlm.nih.gov/31000001/", "https://pubmed.ncbi.nlm.nih.gov/31000001"),
    ("https://pubmed.ncbi.nlm.nih.gov/31000001/#abstract", "https://pubmed.ncbi.nlm.nih.gov/31000001/"),
    ("https://PubMed.NCBI.nlm.nih.gov/31000001/", "https://pubmed.ncbi.nlm.nih.gov//31000001//"),
    ("https://pmc.ncbi.nlm.nih.gov/articles/PMC123/", "https://pmc.ncbi.nlm.nih.gov/articles/pmc123"),
    ("https://pubmed.ncbi.nlm.nih.gov/3100%30001/", "https://pubmed.ncbi.nlm.nih.gov/31000001/"),
])
def test_url_key_treats_variants_as_one_page(C, a, b):
    assert C.url_key(a) == C.url_key(b) != ""


def test_url_key_keeps_different_pages_apart(C):
    assert C.url_key("https://pubmed.ncbi.nlm.nih.gov/31000001/") != C.url_key("https://pubmed.ncbi.nlm.nih.gov/31000002/")
    assert C.url_key("https://www.fda.gov/media/1/download") != C.url_key("https://www.ema.europa.eu/media/1/download")


@v24_exact
def test_url_key_v24_keeps_mirrors_apart(C):
    """v2.4 still treats two addresses of one paper as two pages (audit 3, finding 6); v2.4.1 maps both to the paper."""
    assert C.url_key("https://europepmc.org/article/MED/31000001") != C.url_key("https://pubmed.ncbi.nlm.nih.gov/31000001/")


def test_fetch_url_drops_only_the_fragment(C):
    assert C.fetch_url("https://pubmed.ncbi.nlm.nih.gov/31000001/?format=pubmed#x") == "https://pubmed.ncbi.nlm.nih.gov/31000001/?format=pubmed"


def test_audit_probe_P1_query_string_trick_no_longer_flips_a_verdict(env):
    """The auditor's probe: two reopens from two fresh accounts, ?v=0 then ?v=1, on a page that only names the trial,
    with a NOT_MET reading resting on the unchanged registry. v2.4: the first is kept in history without replacing MET,
    the second is refused as the same page."""
    submit(env, [study(1)], model(ans(1)))
    only_names = f"<p>{nct(1)}</p>"
    with env.vm.prank(addr("c")):
        warp(env, 60)
        serve(env, [study(1)], answer=model(ans(1, verdict="NOT_MET", quote="p-value 0.003")), extra=only_names)
        r = env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000001/?v=0")["trials"][0]
    assert r["verdict"] == "NOT_MET" and r["current_kept"] is True and "does not rest on the new page" in r["kept_why"]
    assert env.c.get_trial(nct(1))["verdict"] == "MET"
    with env.vm.prank(addr("d")):
        warp(env, 60)
        serve(env, [study(1)], answer=model(ans(1, verdict="NOT_MET", quote="p-value 0.003")), extra=only_names)
        with pytest.raises(Exception, match="already used"):
            env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000001/?v=1")
    rec = env.c.get_trial(nct(1))
    assert rec["verdict"] == "MET" and rec["current"] == 0 and len(rec["history"]) == 2
    assert rec["urls"] == [("paper:pmid31000001" if IS_V241 else "https://pubmed.ncbi.nlm.nih.gov/31000001")]


@pytest.mark.parametrize("second", ["https://pubmed.ncbi.nlm.nih.gov/31000001", "https://pubmed.ncbi.nlm.nih.gov/31000001/#results",
                                    "https://PUBMED.ncbi.nlm.nih.gov/31000001/?utm=x"])
def test_same_page_spelled_differently_is_refused(env, second):
    s = study(1, has_results=False)
    submit(env, [s])
    serve(env, [s], answer=model(ans(1, segment="X.extra", quote=NEW_RESULT)), extra=page())
    env.c.reopen(nct(1), PAGE)
    with env.vm.prank(addr("e")):
        warp(env, 60)
        with pytest.raises(Exception, match="already used"):
            env.c.reopen(nct(1), second)


def test_the_query_string_is_still_sent_when_fetching(env):
    """Only the remembered key drops the query: the page is fetched as given (minus the fragment)."""
    s = study(1, has_results=False)
    submit(env, [s])
    serve(env, [s], answer=model(ans(1, segment="X.extra", quote=NEW_RESULT)), extra=page())
    env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000001/?format=pubmed#top")
    rec = env.c.get_trial(nct(1))
    assert rec["rulings"][1]["extra_url"] == "https://pubmed.ncbi.nlm.nih.gov/31000001/?format=pubmed"
    assert rec["urls"] == [("paper:pmid31000001" if IS_V241 else "https://pubmed.ncbi.nlm.nih.gov/31000001")]


# ---------------------------------------------------------------- new substance


def test_genuine_new_page_replaces_the_verdict(env):
    first = paper(abstract=f"Background: x. Methods: randomized ({nct(1)}). Results: At the interim analysis overall survival did not differ "
                           "between the groups (hazard ratio, 0.97; P=0.80). Conclusions: y.")
    s = study(1, has_results=False, refs=(("31000001", "RESULT"),))
    submit(env, [s], model(ans(1, verdict="NOT_MET", segment="P31000001.abstract", quote="overall survival did not differ between the groups")),
           by_pmid=[first])
    assert env.c.get_trial(nct(1))["verdict"] == "NOT_MET"
    warp(env, 60)
    serve(env, [s], by_pmid=[first], answer=model(ans(1, verdict="MET", segment="X.extra", quote="the primary endpoint of overall survival was met")),
          extra=page())
    r = env.c.reopen(nct(1), PAGE)["trials"][0]
    assert (r["verdict"], r["current_kept"], r["new_source"], r["kept_why"]) == ("MET", False, True, "")
    rec = env.c.get_trial(nct(1))
    assert rec["verdict"] == "MET" and rec["current"] == 1 and rec["rulings"][1]["segment"] == "X.extra"


def test_page_that_repeats_a_paper_already_read_is_not_new_substance(env):
    p = paper()
    s = study(1, has_results=False, refs=(("31000001", "RESULT"),))
    submit(env, [s], model(ans(1, verdict="UNCLEAR", quote="", segment="")), by_pmid=[p])
    warp(env, 60)
    same = page(text="The trial met its primary end point; overall survival was longer with exampletinib (hazard ratio, 0.71)")
    serve(env, [s], by_pmid=[p], answer=model(ans(1, segment="X.extra", quote="overall survival was longer with exampletinib")), extra=same)
    r = env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000002/")["trials"][0]
    assert r["verdict"] == "MET" and r["new_source"] is False and r["current_kept"] is True
    assert env.c.get_trial(nct(1))["verdict"] == "UNCLEAR"


def test_reading_that_quotes_the_registry_on_a_reopen_page_is_kept_not_current(env):
    submit(env, [study(1)], model(ans(1, verdict="UNCLEAR", quote="", segment="")))
    warp(env, 60)
    serve(env, [study(1)], answer=model(ans(1)), extra=page(text="a press release with no result"))
    r = env.c.reopen(nct(1), PAGE)["trials"][0]
    assert r["verdict"] == "MET" and r["current_kept"] is True
    rec = env.c.get_trial(nct(1))
    assert rec["verdict"] == "UNCLEAR" and rec["current"] == 0 and len(rec["history"]) == 2


def test_registry_route_unchanged_text_does_not_flip(env):
    submit(env, [study(1)], model(ans(1)))
    warp(env, 86400)
    serve(env, [study(1, last_update="2023-01-01")], answer=model(ans(1, verdict="NOT_MET", quote="p-value 0.003")))
    r = env.c.reopen(nct(1), "")["trials"][0]
    assert r["current_kept"] is True and "has not changed" in r["kept_why"]
    assert env.c.get_trial(nct(1))["verdict"] == "MET"


def test_registry_route_unchanged_text_does_not_turn_undecided_into_a_verdict(env):
    submit(env, [study(1)], model(ans(1, verdict="UNCLEAR", quote="", segment="")))
    warp(env, 86400)
    serve(env, [study(1, last_update="2023-01-01")], answer=model(ans(1)))
    r = env.c.reopen(nct(1), "")["trials"][0]
    assert r["verdict"] == "MET" and r["current_kept"] is True
    assert env.c.get_trial(nct(1))["verdict"] == "UNCLEAR"


def test_registry_route_newly_posted_results_count(env):
    submit(env, [study(1, has_results=False, summary="This study compares exampletinib with placebo.")], model(ans(1, verdict="UNCLEAR", quote="", segment="")))
    warp(env, 86400)
    serve(env, [study(1, last_update="2023-01-01")], answer=model(ans(1)))
    r = env.c.reopen(nct(1), "")["trials"][0]
    assert r["current_kept"] is False and env.c.get_trial(nct(1))["verdict"] == "MET"


def test_validator_rejects_a_forged_new_source_flag(env):
    submit(env, [study(1)], model(ans(1, verdict="UNCLEAR", quote="", segment="")))
    warp(env, 60)
    serve(env, [study(1)], answer=model(ans(1)), extra=page(text="no result here"))
    env.c.reopen(nct(1), PAGE)
    from .common import leader as L
    lt = L(env)
    assert lt["trials"][0]["new_source"] is False
    lt["trials"][0]["new_source"] = True
    env.vm._captured_validators[-1] = (lt,) + tuple(env.vm._captured_validators[-1][1:])
    serve(env, [study(1)], answer=model(ans(1)), extra=page(text="no result here"))
    assert env.vm.run_validator() is False


def test_validator_accepts_an_honest_new_source_flag(env):
    s = study(1, has_results=False)
    submit(env, [s])
    serve(env, [s], answer=model(ans(1, segment="X.extra", quote=NEW_RESULT)), extra=page())
    env.c.reopen(nct(1), PAGE)
    serve(env, [s], answer=model(ans(1, segment="X.extra", quote=NEW_RESULT)), extra=page())
    assert env.vm.run_validator() is True


def test_rests_on_new_page_unit(C):
    s = study(1, has_results=False)
    segs = C.segments_of(s, None) + [("X.extra", "PAPER", f"Trial {nct(1)}: {NEW_RESULT}.")]
    t = {"state": "RULED", "verdict": "MET", "segment": "X.extra", "quote": "the primary endpoint of overall survival was met"}
    assert C.rests_on_new_page(t, segs) is True
    assert C.rests_on_new_page(dict(t, verdict="UNCLEAR"), segs) is False
    assert C.rests_on_new_page(dict(t, segment="R.title"), segs) is False
    segs2 = segs + [("P1.abstract", "PAPER", NEW_RESULT)]
    assert C.rests_on_new_page(t, segs2) is False


# ---------------------------------------------------------------- read once per call


def test_reopen_reads_the_stored_record_once(env):
    s = study(1, has_results=False)
    submit(env, [s])
    serve(env, [s], answer=model(ans(1, segment="X.extra", quote=NEW_RESULT)), extra=page())
    with count_reads(nct(1)) as hits:
        env.c.reopen(nct(1), PAGE)
    assert len(hits) == 1


def test_forecast_board_reads_each_trial_once(env):
    for who in ("a", "b", "c"):
        with env.vm.prank(addr(who)):
            env.c.seal_forecast(nct(1), 5000, "PFS base rate from the record's own met-rate")
    submit(env, [study(1)], model(ans(1)))
    with count_reads(nct(1)) as hits:
        board = env.c.forecast_board()
    assert len(board) == 3 and [f["verdict"] for f in board] == ["MET"] * 3 and len(hits) == 1


# ---------------------------------------------------------------- quote checks


def test_audit_probe_P2_definition_quote_is_refused(C):
    s = study(1, has_results=False, primaries=(("Overall Survival", "OS was defined as the time from randomization to death from any cause."),))
    r = C.apply_check({"verdict": "NOT_MET", "design": "SUPERIORITY", "segment": "R.primary.1",
                       "quote": "OS was defined as the time from randomization to death from any cause", "why": ""}, C.segments_of(s, None), C.facts_of(s))
    assert (r["verdict"], r["code"]) == ("UNCLEAR", "Q_DEFINITION")


@pytest.mark.parametrize("verdict,segment,quote", [
    ("MET", "R.primary.1", "Time from randomization to death from any cause."),
    ("MIXED", "R.primary.1", "Time from randomization to death from any cause."),
    ("MET", "R.title", "A Randomized Phase 3 Study of Exampletinib Versus Placebo"),
    ("NOT_MET", "R.design", "Allocation: RANDOMIZED; arms: 2"),
    ("MET", "R.status", "Overall status: COMPLETED; results posted: yes"),
])
def test_no_verdict_on_registry_labels(C, verdict, segment, quote):
    r = chk(C, ans(verdict=verdict, segment=segment, quote=quote))
    assert (r["verdict"], r["code"]) == ("UNCLEAR", "Q_DEFINITION")


def test_case_NCT02252042_registry_range_includes_one(C):
    a = analysis(p="0.0316", value="0.82", lo="0.67", hi="1.01")
    for q, seg in (("Hazard Ratio (HR) 0.82 (95% CI 0.67 to 1.01)", "R.result.1.analysis.1.estimate"), ("p-value 0.0316", "R.result.1.analysis.1")):
        r = chk(C, ans(quote=q, segment=seg), results=[result(analyses=[a])])
        assert (r["verdict"], r["code"]) == ("UNCLEAR", "Q_RANGE"), q


def test_registry_range_touching_one_counts_as_including_it(C):
    r = chk(C, ans(quote="p-value 0.05"), results=[result(analyses=[analysis(p="0.05", value="0.76", lo="0.58", hi="1.00")])])
    assert r["code"] == "Q_RANGE"


def test_registry_range_excluding_one_stands(C):
    r = chk(C, ans(quote="p-value 0.003"), results=[result(analyses=[analysis(p="0.003", value="0.71", lo="0.58", hi="0.86")])])
    assert (r["verdict"], r["code"]) == ("MET", "")


def test_registry_difference_range_including_zero(C):
    a = analysis(p="0.0496", param="Percentage Difference", value="5.05", lo="0.00", hi="10.10")
    r = chk(C, ans(quote="p-value 0.0496"), results=[result(title="Overall Survival", analyses=[a])])
    assert r["code"] == "Q_RANGE"


@pytest.mark.parametrize("abstract,quote,code", [
    ("Results: Overall survival was longer with exampletinib (hazard ratio [HR] 0.76; 95% confidence interval 0.58-1.00; P = 0.05). Conclusions: y.",
     "Overall survival was longer with exampletinib (hazard ratio [HR] 0.76; 95% confidence interval 0.58-1.00; P = 0.05)", "Q_RANGE"),
    ("Results: Overall survival was longer with exampletinib (HR 0.71, 95% CI 0.58 to 0.86). Conclusions: y.",
     "Overall survival was longer with exampletinib (HR 0.71, 95% CI 0.58 to 0.86)", ""),
    ("Results: Overall survival responders 9/16 vs 3/15 (relative risk=2.81, 95% CI 0.94 to 8.45; risk difference: 36.3%, 95% CI 2.1 to 60.6). Conclusions: y.",
     "Overall survival responders 9/16 vs 3/15 (relative risk=2.81, 95% CI 0.94 to 8.45; risk difference: 36.3%, 95% CI 2.1 to 60.6)", ""),
    ("Results: Overall survival was longer with exampletinib (HR 0.80, 90% CI 0.66 to 0.97). Conclusions: y.",
     "Overall survival was longer with exampletinib (HR 0.80, 90% CI 0.66 to 0.97)", ""),
    ("Results: Overall survival was longer with exampletinib (HR 0·76, 95% CI 0·58–1·01). Conclusions: y.",
     "Overall survival was longer with exampletinib (HR 0·76, 95% CI 0·58–1·01)", "Q_RANGE"),
])
def test_paper_range_check(C, abstract, quote, code):
    r = chk(C, ans(segment="P31000001.abstract", quote=quote), paper_rec=paper(abstract=abstract), has_results=False)
    assert r["code"] == code


def test_range_check_spares_non_inferiority_and_not_met(C):
    a = analysis(p="0.40", hyp="NON_INFERIORITY", value="0.95", lo="0.80", hi="1.12")
    assert chk(C, ans(quote="p-value 0.40", design="NON_INFERIORITY"), results=[result(analyses=[a])])["code"] != "Q_RANGE"
    assert chk(C, ans(quote="p-value 0.40", verdict="NOT_MET"), results=[result(analyses=[a])])["verdict"] == "NOT_MET"


def test_intervals_unit(C):
    assert C.intervals("HR 0.82 (95% CI 0.67 to 1.01)") == [(0.67, 1.01, 1.0)]
    assert C.intervals("mean difference 2.1 (95% CI -0.3 to 4.5)") == [(-0.3, 4.5, 0.0)]
    assert C.intervals("median 12 months (95% CI 10 to 14)") == []          # no measure named: skipped
    assert C.intervals("odds ratio 1.5 (80% CI 1.1 to 2.0)") == []          # narrower than 95%: skipped


# ---------------------------------------------------------------- forecasts


def test_forecast_cap_is_per_account(env, monkeypatch):
    cap = env.c.version() and 50
    for i in range(cap):
        env.c.seal_forecast(nct(100 + i), 5000, "PFS base rate from the record's own met-rate")
    with pytest.raises(Exception, match="at most 50 forecasts"):
        env.c.seal_forecast(nct(999), 5000, "PFS base rate from the record's own met-rate")
    with env.vm.prank(addr("f")):
        assert env.c.seal_forecast(nct(999), 5000, "PFS base rate from the record's own met-rate")["prob_bp"] == 5000
    assert len(env.c.forecast_board()) == cap + 1


def test_version_string(env):
    assert env.c.version() == ("gen-for-med v2.4.1 (rulebook v2, 9 Dec 2026)" if IS_V241 else "gen-for-med v2.4 (rulebook v2, 8 Dec 2026)")
