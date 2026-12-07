import asyncio
from synthmind.mindmap import MindMap
from synthmind.fleet import RoleFleet
from synthmind.fleet_scheduler import ActivePool, FleetScheduler


class PhaseFake:
    """Returns phase-appropriate tagged output by inspecting the system prompt."""
    def __init__(self, verdict="viable"):
        self.verdict = verdict; self.calls = []
    async def chat(self, messages, seed=0, temperature=0.7, max_tokens=512,
                   on_token=None, cancel=None):
        sys = messages[0]["content"]; self.calls.append(sys)
        if "divergent ideation" in sys: text = "IDEA: standard fix"
        elif "wireframe thread" in sys: text = "MODEL: structure"
        elif "simulation thread" in sys: text = f"VERDICT: {self.verdict}\nREASON: r"
        elif "resolution thread" in sys: text = "CONCEPT: mature"
        else: text = ""
        return {"text": text, "eval_count": 3, "cancelled": False}


def test_tick_respects_ideation_cap():
    mm = MindMap()
    for i in range(6): mm.add(f"idea{i}")
    pool = ActivePool({"ideation": 2, "simulation": 4})
    sched = FleetScheduler(mm, RoleFleet(PhaseFake(), PhaseFake()), pool, "p", arousal=1.0)
    n = asyncio.run(sched.tick())
    assert n == 2  # only 2 ideation slots despite 6 eligible + budget 6
    assert sum(1 for t in mm.by_status("resident") if t.phase == "WIREFRAME") == 2


def test_full_run_resolves_all_and_frees_slots():
    mm = MindMap()
    for i in range(5): mm.add(f"idea{i}")
    pool = ActivePool({"ideation": 8, "simulation": 4})
    sched = FleetScheduler(mm, RoleFleet(PhaseFake("viable"), PhaseFake("viable")),
                           pool, "p", arousal=1.0)
    s = asyncio.run(sched.run())
    assert len(s["resolved"]) == 5
    assert pool.active_count() == 0  # all demoted


def test_flawed_all_pruned():
    mm = MindMap()
    for i in range(4): mm.add(f"idea{i}")
    pool = ActivePool({"ideation": 8, "simulation": 4})
    sched = FleetScheduler(mm, RoleFleet(PhaseFake("flawed"), PhaseFake("flawed")),
                           pool, "p", arousal=1.0)
    s = asyncio.run(sched.run())
    assert len(s["pruned"]) == 4
    assert len(s["resolved"]) == 0


def test_bundled_threads_parked_not_stepped():
    mm = MindMap()
    a = mm.add("A"); b = mm.add("B"); mm.bundle(a, b, "conflict")
    c = mm.add("C")
    pool = ActivePool({"ideation": 8, "simulation": 4})
    sched = FleetScheduler(mm, RoleFleet(PhaseFake(), PhaseFake()), pool, "p", arousal=1.0)
    s = asyncio.run(sched.run())
    assert c in s["resolved"]
    assert a not in s["resolved"] and b not in s["resolved"]
    assert mm.get(a).status == "bundled"


def test_routing_ideation_vs_simulation_calls():
    mm = MindMap(); mm.add("solo")
    ide = PhaseFake(); sim = PhaseFake()
    pool = ActivePool({"ideation": 8, "simulation": 4})
    sched = FleetScheduler(mm, RoleFleet(ide, sim), pool, "p", arousal=1.0)
    asyncio.run(sched.run())
    assert len(ide.calls) == 2   # SEED + WIREFRAME
    assert len(sim.calls) == 2   # SIMULATE + RESOLVE
