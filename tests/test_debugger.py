import asyncio
from synthmind.mindmap import MindMap
from synthmind.debugger import detect_stall, pool_decision, DebuggerPool, STALL_THRESHOLD
from tests.test_worker import FakeBackend


def test_detect_stall_threshold():
    mm = MindMap(); t = mm.get(mm.add("x"))
    t.stall_count = STALL_THRESHOLD - 1
    assert not detect_stall(t)
    t.stall_count = STALL_THRESHOLD
    assert detect_stall(t)


def test_pool_decision_consensus_flawed_prunes():
    # agreement-dominated (probe battery): prune only on consensus flaw
    assert pool_decision("flawed", "flawed") == "prune"


def test_pool_decision_disagreement_reframes():
    # bias roles are prompt-dependent; disagreement -> test via reframe, not prune
    assert pool_decision("flawed", "ok") == "reframe"
    assert pool_decision("ok", "flawed") == "reframe"
    assert pool_decision("ok", "ok") == "reframe"


def test_review_returns_both_verdicts_and_decision():
    mm = MindMap(); t = mm.get(mm.add("x")); t.content = "some reasoning"
    harsh = FakeBackend(["VERDICT: flawed"])
    lenient = FakeBackend(["VERDICT: ok"])
    pool = DebuggerPool(harsh, lenient)
    r = asyncio.run(pool.review(t, "problem"))
    assert r["harsh"] == "flawed" and r["lenient"] == "ok"
    assert r["decision"] == "reframe"


def test_reframe_extracts_alternative_logic():
    mm = MindMap(); t = mm.get(mm.add("x")); t.content = "stuck reasoning"
    harsh = FakeBackend(["You're looking at this wrong.\nREFRAME: model it as a damped oscillator instead"])
    pool = DebuggerPool(harsh, FakeBackend([]))
    rf = asyncio.run(pool.reframe(t, "problem"))
    assert rf == "model it as a damped oscillator instead"
