import asyncio
from synthmind.fleet import RoleFleet
from synthmind.mindmap import MindMap
from synthmind.lifecycle import run_lifecycle
from tests.test_worker import FakeBackend


def test_fleet_routes_by_phase():
    ide = FakeBackend([]); sim = FakeBackend([])
    fleet = RoleFleet(ide, sim)
    assert fleet.for_phase("SEED") is ide
    assert fleet.for_phase("WIREFRAME") is ide
    assert fleet.for_phase("SIMULATE") is sim
    assert fleet.for_phase("RESOLVE") is sim


def test_lifecycle_routes_ideation_vs_simulation():
    ide = FakeBackend(["IDEA: standard fix", "MODEL: wireframe"])
    sim = FakeBackend(["VERDICT: viable\nREASON: holds", "CONCEPT: mature"])
    fleet = RoleFleet(ide, sim)
    mm = MindMap(); tid = mm.add("problem")
    r = asyncio.run(run_lifecycle(mm, tid, fleet, "problem"))
    assert r["status"] == "resolved"
    assert len(ide.calls) == 2   # SEED + WIREFRAME on ideation model
    assert len(sim.calls) == 2   # SIMULATE + RESOLVE on simulation model


def test_single_backend_still_works():
    be = FakeBackend(["IDEA: x", "MODEL: y", "VERDICT: viable\nREASON: z", "CONCEPT: w"])
    mm = MindMap(); tid = mm.add("p")
    r = asyncio.run(run_lifecycle(mm, tid, be, "p"))
    assert r["status"] == "resolved"
    assert len(be.calls) == 4
