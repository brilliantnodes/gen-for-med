"""Contract v2.4.1 (third independent audit, 9 Dec 2026): dot segments and a paper's other addresses in url_key, no
replacement when a reopen quote repeats words already used for the trial, Q_DEFINITION on the results header,
Q_RANGE on more paper wordings and on STOPPED_EFFICACY, a per-trial reopen cap, and a context window around a paper
quote whose sentence cannot be found. The audit's probes A3-P1 to A3-P4 are rewritten here so that they must FAIL to
find the weakness; A3-P5 pins a limit that remains (and is documented). Skipped unless the suite runs on v2.4.1."""
import pytest

from .common import *  # noqa: F401,F403
from .test_core import chk
from .test_v23 import addr

pytestmark = v241_only

S = "the primary analysis of overall survival gave P=0.04 at the final analysis"


def page(n=1, text=S):
    return f"<html><body><p>Trial {nct(n)}: {text}.</p></body></html>"


# ---------------------------------------------------------------- url_key: dot segments and a paper's other addresses


@pytest.mark.parametrize("other", [
    "https://pubmed.ncbi.nlm.nih.gov/x/../31000001/",
    "https://pubmed.ncbi.nlm.nih.gov/./31000001/.",
    "https://pubmed.ncbi.nlm.nih.gov/a/b/../../31000001",
    "https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pubmed.cgi/BioC_json/31000001/unicode",
    "https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pubmed.cgi/BioC_xml/31000001/ascii",
    "https://www.ncbi.nlm.nih.gov/pubmed/31000001",
    "https://europepmc.org/article/MED/31000001",
    "https://europepmc.org/abstract/MED/31000001/",
])
def test_url_key_one_pubmed_record(C, other):
    assert C.url_key(other) == C.url_key("https://pubmed.ncbi.nlm.nih.gov/31000001/") == "paper:pmid31000001"


@pytest.mark.parametrize("other", ["https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7995135/", "https://europepmc.org/article/PMC/PMC7995135",
                                   "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC7995135/fullTextXML",
                                   "https://pmc.ncbi.nlm.nih.gov/articles/x/../PMC7995135"])
def test_url_key_one_pmc_copy(C, other):
    assert C.url_key(other) == C.url_key("https://pmc.ncbi.nlm.nih.gov/articles/PMC7995135/") == "paper:pmc7995135"


def test_url_key_dot_segments_on_other_hosts(C):
    assert C.url_key("https://www.fda.gov/media/x/../123/download") == C.url_key("https://www.fda.gov/media/123/download")
    assert C.url_key("https://www.fda.gov/media/123/download") != C.url_key("https://www.fda.gov/media/124/download")
    assert C.url_key("https://www.ema.europa.eu/../../en/x") == "https://www.ema.europa.eu/en/x"   # ".." never climbs above the host


def test_audit3_probe_P2_dot_segment_trick_is_refused(env):
    s = study(1, has_results=False)
    submit(env, [s])
    serve(env, [s], answer=model(ans(1, segment="X.extra", quote=S)), extra=page())
    env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000001/")
    with env.vm.prank(addr("e")):
        with pytest.raises(Exception, match="already used"):
            env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/x/../31000001/")
    assert len(env.c.get_trial(nct(1))["history"]) == 2


# ---------------------------------------------------------------- words already used for the trial


def test_audit3_probe_P1_same_words_at_a_second_address_do_not_flip(env):
    submit(env, [study(1)], model(ans(1)))
    with env.vm.prank(addr("c")):
        serve(env, [study(1)], answer=model(ans(1, verdict="NOT_MET", segment="X.extra", quote=S)), extra=page())
        r1 = env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000001/")["trials"][0]
    assert (r1["verdict"], r1["current_kept"]) == ("NOT_MET", False)
    with env.vm.prank(addr("d")):
        serve(env, [study(1)], answer=model(ans(1, verdict="MET", segment="X.extra", quote=S)), extra=page())
        r2 = env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000002/")["trials"][0]
    assert r2["current_kept"] is True and "already used" in r2["kept_why"]
    rec = env.c.get_trial(nct(1))
    assert rec["verdict"] == "NOT_MET" and len(rec["history"]) == 3 and len(rec["quotes"]) == 2


def test_reopen_quotes_are_remembered(env):
    s = study(1, has_results=False)
    submit(env, [s])
    serve(env, [s], answer=model(ans(1, segment="X.extra", quote=S)), extra=page())
    env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000001/")
    assert env.c.get_trial(nct(1))["quotes"] == [" ".join(["the", "primary", "analysis", "of", "overall", "survival", "gave", "p", "0.04",
                                                           "at", "the", "final", "analysis"])]


def test_a_new_sentence_on_a_second_page_still_counts(env):
    submit(env, [study(1)], model(ans(1)))
    with env.vm.prank(addr("c")):
        serve(env, [study(1)], answer=model(ans(1, verdict="NOT_MET", segment="X.extra", quote=S)), extra=page())
        env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000001/")
    other = "the final overall survival analysis met the primary endpoint with P=0.001"
    with env.vm.prank(addr("d")):
        serve(env, [study(1)], answer=model(ans(1, verdict="MET", segment="X.extra", quote=other)), extra=page(text=other))
        r = env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000002/")["trials"][0]
    assert r["current_kept"] is False and env.c.get_trial(nct(1))["verdict"] == "MET"


@pytest.mark.parametrize("a,b,same", [(S, "Trial NCT09000001: " + S + ".", True), ("P = 0.04", "p 0.04", True),
                                      (S, "the primary analysis of overall survival gave P=0.05", False), ("", S, False)])
def test_same_words_unit(C, a, b, same):
    assert C.same_words(a, b) is same


def test_known_limit_A3_P5_restated_registry_numbers_still_count(env):
    """A limit v2.4.1 keeps, and the docs say so: a page that restates the registry's numbers in other words is new text,
    so a reading resting on it can replace the verdict. Only the validators' agreement guards against that."""
    submit(env, [study(1)], model(ans(1, verdict="UNCLEAR", quote="", segment="")))
    restated = "survival was longer with exampletinib, the primary endpoint, with a two-sided P of three in a thousand"
    serve(env, [study(1)], answer=model(ans(1, segment="X.extra", quote=restated)), extra=page(text=restated))
    r = env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31000001/")["trials"][0]
    assert r["new_source"] is True and r["current_kept"] is False


# ---------------------------------------------------------------- per-trial reopen cap


def test_per_trial_reopen_cap(env):
    s = study(1, has_results=False)
    submit(env, [s])
    unclear = model(ans(1, verdict="UNCLEAR", quote="", segment=""))
    for i in range(10):
        with env.vm.prank(addr("0123456789"[i])):
            serve(env, [s], answer=unclear, extra=page(text=f"page {i}"))
            env.c.reopen(nct(1), f"https://pubmed.ncbi.nlm.nih.gov/3100{i:04d}/")
    with env.vm.prank(addr("a")):
        serve(env, [s], answer=unclear, extra=page(text="page 10"))
        with pytest.raises(Exception, match="the most allowed"):
            env.c.reopen(nct(1), "https://pubmed.ncbi.nlm.nih.gov/31009999/")
    assert env.c.get_trial(nct(1))["reopens"] == 10


# ---------------------------------------------------------------- Q_DEFINITION on the results header


def test_audit3_probe_P3_results_header_is_a_definition(C):
    r = chk(C, ans(verdict="NOT_MET", segment="R.result.1", quote="Time from randomization to death from any cause."))
    assert (r["verdict"], r["code"], r["segment"]) == ("UNCLEAR", "Q_DEFINITION", "R.result.1")


def test_results_analysis_still_counts(C):
    assert chk(C, ans(segment="R.result.1.analysis.1", quote="p-value 0.003"))["verdict"] == "MET"


def test_stop_on_results_header_is_not_a_definition_case(C):
    r = chk(C, ans(verdict="STOPPED_OTHER", segment="R.why_stopped", quote="Sponsor decision to close enrolment early"),
            status="TERMINATED", why_stopped="Sponsor decision to close enrolment early")
    assert r["code"] != "Q_DEFINITION"


# ---------------------------------------------------------------- Q_RANGE: more wordings, STOPPED_EFFICACY


@pytest.mark.parametrize("quote", [
    "Overall survival was longer with exampletinib (HR 0.82, 0.67-1.01; P=0.03)",
    "Overall survival was longer with exampletinib (hazard ratio 0.82 [0.67 to 1.01], 95% CI; P=0.03)",
    "Overall survival was longer with exampletinib (HR 0.82; 95 percent CI 0.67 to 1.01; P=0.03)",
    "Overall survival hazard ratio for death with exampletinib versus placebo after a median follow-up of 31 months was 0.82 with a 95% CI 0.67 to 1.01",
])
def test_audit3_probe_P4_paper_wordings(C, quote):
    r = chk(C, ans(segment="P31000001.abstract", quote=quote), paper_rec=paper(abstract="Results: " + quote + ". Conclusions: y."), has_results=False)
    assert (r["verdict"], r["code"]) == ("UNCLEAR", "Q_RANGE")


def test_paper_wording_excluding_one_stands(C):
    q = "Overall survival was longer with exampletinib (HR 0.71, 0.58-0.86; P<0.001)"
    r = chk(C, ans(segment="P31000001.abstract", quote=q), paper_rec=paper(abstract="Results: " + q + ". Conclusions: y."), has_results=False)
    assert (r["verdict"], r["code"]) == ("MET", "")


def test_stopped_for_benefit_with_a_range_including_one(C):
    q = "The trial was stopped early for efficacy at the interim analysis of overall survival (HR 0.82, 95% CI 0.67 to 1.01)"
    r = chk(C, ans(verdict="STOPPED_EFFICACY", segment="P31000001.abstract", quote=q),
            paper_rec=paper(abstract="Results: " + q + ". Conclusions: y."), has_results=False)
    assert (r["verdict"], r["code"]) == ("UNCLEAR", "Q_RANGE")


def test_stopped_for_benefit_with_a_clear_range_stands(C):
    q = "The trial was stopped early for efficacy at the interim analysis of overall survival (HR 0.62, 95% CI 0.50 to 0.77)"
    r = chk(C, ans(verdict="STOPPED_EFFICACY", segment="P31000001.abstract", quote=q),
            paper_rec=paper(abstract="Results: " + q + ". Conclusions: y."), has_results=False)
    assert (r["verdict"], r["code"]) == ("STOPPED_EFFICACY", "")


@pytest.mark.parametrize("text,want", [
    ("HR 0.82, 0.67-1.01", [(0.67, 1.01, 1.0)]),
    ("mean difference 2.1 (-0.3 to 4.5)", [(-0.3, 4.5, 0.0)]),
    ("HR 0.40 (99.2% CI 0.29-0.57)", [(0.29, 0.57, 1.0)]),
    ("HR 0.82 [0.67 to 1.01], 95% CI", [(0.67, 1.01, 1.0)]),
    ("median 12.3 vs 9.1 months (HR 0.71, P=0.003)", []),
    ("progression or death 0.5 (0.3-0.9)", []),
    ("HR 0.80 (0.66 to 0.97), 90% CI", [(0.66, 0.97, 1.0)]),   # the named-estimate form assumes 95%: the safe direction
])
def test_intervals_v241_unit(C, text, want):
    assert C.intervals(text) == want


# ---------------------------------------------------------------- context window around a paper quote


def test_context_is_a_window_around_the_quote_not_the_page_head(C):
    head = '[{"source": "PubMed", "documents": [{"passages": [{"text": "' + "Background text. " * 60
    q = "both progression-free survival (hazard ratio, 0.40; 99.2% CI, 0.29 to 0.57; P<0.001) and overall survival (hazard ratio, 0.62; P<0.001)"
    segs = [("X.extra", "PAPER", head + "Results: The drug prolonged " + q + ". Conclusions: y. " + nct(1))]
    ctx = C.context_of(segs[0], q, segs)
    assert "both progression-free survival" in ctx and not ctx.startswith('[{"source"') and len(ctx) <= C.CONTEXT_CHARS


def test_window_of_falls_back_to_the_head(C):
    assert C.window_of("abc def", "not there") == "abc def"


def test_version_v241(env):
    assert env.c.version() == "gen-for-med v2.4.1 (rulebook v2, 9 Dec 2026)"


# ---------------------------------------------------------------- found live in the v2.4.1 demo: KEYNOTE-040's second primary result


def _k040(comment="Nominal p-value Nominal HR."):
    first = result(title="Initial Overall Survival (OS) for All Participants", analyses=[analysis(p="0.03160", value="0.82", lo="0.67", hi="1.01")])
    second = result(title="Updated Final OS for All Participants",
                    analyses=[analysis(p="0.01605", value="0.80", lo="0.65", hi="0.98", estimateComment=comment)])
    return [first, second]


def test_k040_met_on_a_nominal_analysis_is_refused(C):
    r = chk(C, ans(segment="R.result.2.analysis.1", quote="p-value 0.01605"), results=_k040(),
            primaries=(("Initial Overall Survival (OS) for All Participants", "OS"), ("Updated Final OS for All Participants", "OS")))
    assert (r["verdict"], r["code"]) == ("UNCLEAR", "Q_SECONDARY")


def test_k040_met_when_another_primary_range_includes_one(C):
    r = chk(C, ans(segment="R.result.2.analysis.1", quote="p-value 0.01605"), results=_k040(comment=None),
            primaries=(("Initial Overall Survival (OS) for All Participants", "OS"), ("Updated Final OS for All Participants", "OS")))
    assert (r["verdict"], r["code"]) == ("UNCLEAR", "Q_RANGE")


def test_mixed_on_two_primaries_is_not_blocked_by_the_all_primaries_rule(C):
    r = chk(C, ans(verdict="MIXED", segment="R.result.2.analysis.1", quote="p-value 0.01605"), results=_k040(comment=None),
            primaries=(("Initial Overall Survival (OS) for All Participants", "OS"), ("Updated Final OS for All Participants", "OS")))
    assert r["verdict"] == "MIXED"


def test_non_inferiority_first_analysis_is_skipped_by_the_all_primaries_rule(C):
    ni = result(title="Overall Survival", analyses=[analysis(p="0.01", hyp="NON_INFERIORITY", value="0.95", lo="0.80", hi="1.12")])
    sup = result(title="Progression-free Survival", analyses=[analysis(p="0.003", value="0.71", lo="0.58", hi="0.86")])
    r = chk(C, ans(segment="R.result.2.analysis.1", quote="p-value 0.003"), results=[ni, sup],
            primaries=(("Overall Survival", "OS"), ("Progression-free Survival", "PFS")))
    assert (r["verdict"], r["code"]) == ("MET", "")


def test_nominal_significance_level_wording_is_not_a_nominal_analysis(C):
    a = analysis(p="0.0169", pValueComment="Tested at a nominal significance level of 0.0455 (adjusted for the interim analysis).")
    assert chk(C, ans(quote="p-value 0.0169"), results=[result(analyses=[a])])["verdict"] == "MET"


def test_primary_ranges_include_null_unit(C):
    s = study(1, results=_k040(comment=None))
    assert C.primary_ranges_include_null(C.segments_of(s, None)) is True
    assert C.primary_ranges_include_null(C.segments_of(study(1), None)) is False


def test_range_on_a_later_analysis_of_a_primary_result(C):
    """The quoted analysis is not the first one: only its own estimate shows that its range includes no difference."""
    a1 = analysis(p="0.003", value="0.71", lo="0.58", hi="0.86")
    a2 = analysis(p="0.04", value="0.85", lo="0.70", hi="1.03")
    r = chk(C, ans(segment="R.result.1.analysis.2", quote="p-value 0.04"), results=[result(analyses=[a1, a2])])
    assert (r["verdict"], r["code"]) == ("UNCLEAR", "Q_RANGE")


def test_ci_written_after_the_numbers_far_from_the_value(C):
    q = "Overall survival hazard ratio for death was 0.82 in the final analysis [0.67 to 1.01], 95% CI"
    assert C.intervals(q) == [(0.67, 1.01, 1.0)]
    r = chk(C, ans(segment="P31000001.abstract", quote=q), paper_rec=paper(abstract="Results: " + q + ". Conclusions: y."), has_results=False)
    assert (r["verdict"], r["code"]) == ("UNCLEAR", "Q_RANGE")
