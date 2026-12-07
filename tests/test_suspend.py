"""M7 (b) — SUSPEND: an incubation state so hard threads aren't pruned early.

The self-optimization pass found prunes cluster on hard sub-problems that
merely exhausted their reframes. SUSPEND parks a prune-bound thread for N
ticks instead of killing it, then re-enters the chain once. Bounded: one
suspension per thread, so it cannot loop."""
import asyncio
from synthmind.mindmap import MindMap
from synthmind.fleet import RoleFleet
from synthmind.fleet_scheduler import ActivePool, FleetScheduler
from synthmind.step import step_thread
from synthmind.phases import advance, LEGAL
from tests.test_worker import FakeBackend
from tests.test_scheduler import PhaseFake


def test_suspend_is_a_legal_simulate_transition():
    assert "SUSPEND" in LEGAL["SIMULATE"]


def test_step_thread_suspends_instead_of_pruning():
    mm = MindMap(); tid = mm.add("p")
    advance(mm.get(tid), "WIREFRAME"); advance(mm.get(tid), "SIMULATE")
    be = FakeBackend(["VERDICT: flawed\nREASON: a", "MODEL: x",
                      "VERDICT: flawed\nREASON: b"])
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1, tick=3, incubate=2))
    t = mm.get(tid)
    assert t.status == "suspended"
    assert t.phase == "SUSPEND"
    assert t.meta["suspend_until"] == 5


def test_suspension_is_bounded_so_it_cannot_loop():
    mm = MindMap(); tid = mm.add("p")
    advance(mm.get(tid), "WIREFRAME"); advance(mm.get(tid), "SIMULATE")
    be = FakeBackend(["VERDICT: flawed\nREASON: a", "MODEL: x",
                      "VERDICT: flawed\nREASON: b", "MODEL: y",
                      "VERDICT: flawed\nREASON: c"])
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1, tick=1, incubate=2))
    assert mm.get(tid).status == "suspended"
    # wake -> WIREFRAME -> SIMULATE -> flawed again -> prune (no second suspension)
    advance(mm.get(tid), "WIREFRAME")
    mm.get(tid).status = "resident"
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1, tick=9, incubate=2))
    assert mm.get(tid).status == "pruned"


def test_scheduler_incubates_then_prunes_flawed_thread():
    mm = MindMap(); mm.add("solo")
    pool = ActivePool({"ideation": 4, "simulation": 4})
    sched = FleetScheduler(mm, RoleFleet(PhaseFake("flawed"), PhaseFake("flawed")),
                           pool, "p", arousal=1.0, incubate=2)
    s = asyncio.run(sched.run())
    t = mm.get("m001")
    assert t.meta.get("suspensions") == 1
    assert t.status == "pruned"
    assert len(s["pruned"]) == 1


def test_scheduler_incubation_lets_a_late_blooming_thread_resolve():
    # a thread that fails twice, is suspended, then succeeds on the re-entry
    class LateBloom:
        def __init__(self): self.n = 0
        async def chat(self, messages, seed=0, temperature=0.7, max_tokens=512,
                       on_token=None, cancel=None):
            sys = messages[0]["content"]
            if "divergent ideation" in sys: return {"text": "IDEA: x", "eval_count": 1, "cancelled": False}
            if "wireframe thread" in sys: return {"text": "MODEL: x", "eval_count": 1, "cancelled": False}
            if "simulation thread" in sys:
                self.n += 1
                v = "flawed" if self.n <= 2 else "viable"
                return {"text": f"VERDICT: {v}\nREASON: r", "eval_count": 1, "cancelled": False}
            return {"text": "CONCEPT: mature", "eval_count": 1, "cancelled": False}
    mm = MindMap(); mm.add("solo")
    pool = ActivePool({"ideation": 4, "simulation": 4})
    sched = FleetScheduler(mm, RoleFleet(LateBloom(), LateBloom()),
                           pool, "p", arousal=1.0, incubate=2)
    s = asyncio.run(sched.run())
    assert "m001" in s["resolved"]
