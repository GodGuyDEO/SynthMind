import asyncio
from synthmind.mindmap import MindMap
from synthmind.fleet import RoleFleet
from synthmind.fleet_scheduler import ActivePool, FleetScheduler
from synthmind.debugger import DebuggerPool
from tests.test_scheduler import PhaseFake
from tests.test_worker import FakeBackend


def test_scheduler_accepts_and_uses_debugger():
    mm = MindMap(); mm.add("problem")
    pool = ActivePool({"ideation": 8, "simulation": 4})
    # PhaseFake returns viable -> resolves; debugger present but not triggered (no stall)
    dbg = DebuggerPool(FakeBackend([]), FakeBackend([]))
    sched = FleetScheduler(mm, RoleFleet(PhaseFake("viable"), PhaseFake("viable")),
                           pool, "p", arousal=1.0, debugger=dbg)
    s = asyncio.run(sched.run())
    assert len(s["resolved"]) == 1   # debugger param accepted, viable path unaffected


def test_scheduler_debugger_prunes_stalled_flawed():
    # simulation always uncertain -> stall -> debugger lenient flawed -> prune
    class UncertainFake(PhaseFake):
        def __init__(self): super().__init__("uncertain")
    mm = MindMap(); mm.add("hopeless")
    pool = ActivePool({"ideation": 8, "simulation": 4})
    dbg = DebuggerPool(FakeBackend(["VERDICT: flawed"]*10), FakeBackend(["VERDICT: flawed"]*10))
    sched = FleetScheduler(mm, RoleFleet(UncertainFake(), UncertainFake()),
                           pool, "p", arousal=1.0, max_reframes=1, debugger=dbg)
    s = asyncio.run(sched.run())
    assert len(s["pruned"]) == 1
    assert "lenient" in mm.get(s["pruned"][0]).meta["prune_reason"]
