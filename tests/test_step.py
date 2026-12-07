import asyncio
from synthmind.mindmap import MindMap
from synthmind.step import step_thread
from tests.test_worker import FakeBackend


def test_seed_steps_to_wireframe():
    mm = MindMap(); tid = mm.add("p")
    be = FakeBackend(["IDEA: x"])
    asyncio.run(step_thread(mm, tid, be, "p"))
    assert mm.get(tid).phase == "WIREFRAME"


def test_simulate_viable_steps_to_resolve():
    mm = MindMap(); tid = mm.add("p")
    from synthmind.phases import advance
    t = mm.get(tid); advance(t, "WIREFRAME"); advance(t, "SIMULATE")
    be = FakeBackend(["VERDICT: viable\nREASON: holds"])
    asyncio.run(step_thread(mm, tid, be, "p"))
    assert mm.get(tid).phase == "RESOLVE"


def test_simulate_unsound_rejects_without_rework_or_prune():
    """The fleet path must honour M8, not just the single-thread lifecycle."""
    mm = MindMap(); tid = mm.add("impossible")
    from synthmind.phases import advance
    t = mm.get(tid); advance(t, "WIREFRAME"); advance(t, "SIMULATE")
    be = FakeBackend(["VERDICT: unsound\nREASON: violates the second law"])
    asyncio.run(step_thread(mm, tid, be, "impossible", max_reframes=1))
    t = mm.get(tid)
    assert t.status == "rejected"
    assert t.meta["verdict"] == "unsound"
    assert t.phase == "SIMULATE"          # terminal: no WIREFRAME rework
    assert len(be.calls) == 1


def test_flawed_finetune_to_wireframe_not_prune():
    # M5: a flawed SIMPLE simulation triggers fine-tune, not immediate prune
    mm = MindMap(); tid = mm.add("p")
    from synthmind.phases import advance
    t = mm.get(tid); advance(t, "WIREFRAME"); advance(t, "SIMULATE")
    be = FakeBackend(["VERDICT: flawed\nREASON: no"])
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))
    assert mm.get(tid).phase == "WIREFRAME"
    assert mm.get(tid).status != "pruned"


def test_flawed_after_finetune_prunes():
    mm = MindMap(); tid = mm.add("p")
    from synthmind.phases import advance
    t = mm.get(tid); advance(t, "WIREFRAME"); advance(t, "SIMULATE")
    be = FakeBackend(["VERDICT: flawed\nREASON: a", "MODEL: x", "VERDICT: flawed\nREASON: b"])
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))  # flawed -> WIREFRAME
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))  # WIREFRAME -> SIMULATE
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))  # flawed again -> prune
    assert mm.get(tid).status == "pruned"


def test_resolve_marks_resolved():
    mm = MindMap(); tid = mm.add("p")
    from synthmind.phases import advance
    t = mm.get(tid)
    for ph in ("WIREFRAME", "SIMULATE", "RESOLVE"): advance(t, ph)
    be = FakeBackend(["CONCEPT: mature"])
    asyncio.run(step_thread(mm, tid, be, "p"))
    assert mm.get(tid).status == "resolved"


def test_uncertain_reframes_then_prunes():
    mm = MindMap(); tid = mm.add("p")
    from synthmind.phases import advance
    t = mm.get(tid); advance(t, "WIREFRAME"); advance(t, "SIMULATE")
    be = FakeBackend(["VERDICT: uncertain\nREASON: a", "MODEL: reframe", "VERDICT: uncertain\nREASON: b"])
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))  # uncertain -> WIREFRAME
    assert mm.get(tid).phase == "WIREFRAME"
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))  # WIREFRAME -> SIMULATE
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))  # uncertain again -> prune
    assert mm.get(tid).status == "pruned"
