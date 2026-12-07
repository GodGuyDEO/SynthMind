import pytest
from synthmind.mindmap import MindMap
from synthmind.phases import advance, budget, LEGAL, BUDGETS


def test_legal_chain_seed_to_resolve():
    mm = MindMap()
    t = mm.get(mm.add("idea"))
    for phase in ("WIREFRAME", "SIMULATE", "RESOLVE"):
        advance(t, phase)
    assert t.phase == "RESOLVE"


def test_illegal_transitions_rejected():
    mm = MindMap()
    t = mm.get(mm.add("idea"))
    with pytest.raises(ValueError):
        advance(t, "RESOLVE")  # cannot skip wireframe+simulate
    advance(t, "WIREFRAME")
    advance(t, "SIMULATE")
    advance(t, "RESOLVE")
    with pytest.raises(ValueError):
        advance(t, "SEED")  # terminal


def test_debugger_reframe_simulate_to_wireframe():
    mm = MindMap()
    t = mm.get(mm.add("stuck idea"))
    advance(t, "WIREFRAME")
    advance(t, "SIMULATE")
    advance(t, "WIREFRAME")  # meta-debugger alternative logic process
    assert t.phase == "WIREFRAME"


def test_budgets_match_m3_evidence():
    assert BUDGETS == {"SEED": 400, "WIREFRAME": 800,
                       "SIMULATE": 4000, "RESOLVE": 2000}
    assert budget("SIMULATE") == 4000
    with pytest.raises(KeyError):
        budget("BUNDLE")  # bundle nodes inherit member budgets, no own


def test_a_host_may_raise_a_budget_without_changing_the_default(monkeypatch):
    monkeypatch.setenv("SM_BUDGET_SIMULATE", "8192")
    assert budget("SIMULATE") == 8192
    assert budget("SEED") == 400          # untouched
    assert BUDGETS["SIMULATE"] == 4000    # the M3 default is not rewritten
