"""The second independent audit's two probes (8 Dec 2026), kept word for word below the markers. Each probe PASSES when
the weakness is present: on v2.3 (the record's contract) both pass; on v2.4 both must FAIL, so they are strict
expected failures there (if either probe passed on v2.4, the suite would fail)."""
import pytest

from .common import IS_V24

from .common import *  # noqa
from .test_v23 import addr  # noqa


@pytest.mark.xfail(IS_V24, reason="v2.4: query strings ignored and no flip without new substance", strict=True)
def test_P1_reopen_url_variant_flips_a_decided_verdict_without_new_evidence(env):
    # MET recorded from the registry p-value
    submit(env, [study(1)], model(ans(1)))
    assert env.c.get_trial(nct(1))["verdict"] == "MET"
    # "new evidence": the same page with a different query string; the page only names the trial
    page = f"<p>{nct(1)}</p>"
    flips = []
    for i, who in enumerate(("c", "d")):
        with env.vm.prank(addr(who)):
            warp(env, 60)
            serve(env, [study(1)], answer=model(ans(1, verdict="NOT_MET", quote="p-value 0.003")), extra=page)
            env.c.reopen(nct(1), f"https://pubmed.ncbi.nlm.nih.gov/31000001/?v={i}")
            flips.append(env.c.get_trial(nct(1))["verdict"])
    # the new ruling rests on the unchanged registry segment, not on the new page, yet it replaces MET
    rec = env.c.get_trial(nct(1))
    assert flips == ["NOT_MET", "NOT_MET"] and rec["rulings"][-1]["segment"].startswith("R.result")


@pytest.mark.xfail(IS_V24, reason="v2.4: Q_DEFINITION", strict=True)
def test_P2_decided_verdict_may_rest_on_the_registered_outcome_definition(C):
    s = study(1, has_results=False, primaries=(("Overall Survival", "OS was defined as the time from randomization to death from any cause."),))
    segs = C.segments_of(s, None)
    f = C.facts_of(s)
    r = C.apply_check({"verdict": "NOT_MET", "design": "SUPERIORITY", "segment": "R.primary.1",
                       "quote": "OS was defined as the time from randomization to death from any cause", "why": ""}, segs, f)
    assert r["verdict"] == "NOT_MET"
