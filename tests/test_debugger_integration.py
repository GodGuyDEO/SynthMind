import asyncio
from synthmind.mindmap import MindMap
from synthmind.phases import advance
from synthmind.step import step_thread
from synthmind.debugger import DebuggerPool, STALL_THRESHOLD
from tests.test_worker import FakeBackend


def _stalled_sim_thread():
    mm = MindMap(); tid = mm.add("stuck problem")
    t = mm.get(tid); advance(t, "WIREFRAME"); advance(t, "SIMULATE")
    t.stall_count = STALL_THRESHOLD - 1   # next uncertain -> stall detected
    t.content = "stuck reasoning content"
    return mm, tid


def test_debugger_prunes_when_lenient_confirms_flaw():
    mm, tid = _stalled_sim_thread()
    be = FakeBackend(["VERDICT: uncertain\nREASON: ambiguous"])
    dbg = DebuggerPool(FakeBackend(["VERDICT: flawed"]), FakeBackend(["VERDICT: flawed"]))
    asyncio.run(step_thread(mm, tid, be, "p", debugger=dbg))
    assert mm.get(tid).status == "pruned"
    assert "lenient" in mm.get(tid).meta["prune_reason"]


def test_debugger_informed_reframe_when_harsh_only_flawed():
    mm, tid = _stalled_sim_thread()
    be = FakeBackend(["VERDICT: uncertain\nREASON: ambiguous"])
    dbg = DebuggerPool(FakeBackend(["VERDICT: flawed", "REFRAME: model as damped oscillator"]),
                       FakeBackend(["VERDICT: ok"]))
    asyncio.run(step_thread(mm, tid, be, "p", debugger=dbg))
    t = mm.get(tid)
    assert t.phase == "WIREFRAME"
    assert t.meta["reframe"] == "model as damped oscillator"
    assert "DEBUGGER REFRAME" in t.content


def test_no_debugger_backward_compat_blind_reframe():
    mm, tid = _stalled_sim_thread()
    be = FakeBackend(["VERDICT: uncertain\nREASON: ambiguous"])
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))
    assert mm.get(tid).phase == "WIREFRAME"   # blind reframe still works
    assert "reframe" not in mm.get(tid).meta
