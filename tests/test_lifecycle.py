import asyncio
from synthmind.mindmap import MindMap
from synthmind.lifecycle import run_lifecycle
from tests.test_worker import FakeBackend


def test_viable_chain_resolves():
    mm = MindMap(); tid = mm.add("engine vibration")
    be = FakeBackend([
        "IDEA: balance shaft analogy",
        "MODEL: single-cyl + counter-rotating balance shaft",
        "VERDICT: viable\nREASON: cancels primary imbalance",
        "CONCEPT: balance-shaft idle stabilizer",
    ])
    r = asyncio.run(run_lifecycle(mm, tid, be, "engine vibration"))
    assert r["final_phase"] == "RESOLVE"
    assert r["status"] == "resolved"
    assert len(be.calls) == 4
    assert mm.get(tid).tokens_spent > 0


def test_flawed_finetune_then_resolve():
    # M5: flawed simple-sim -> fine-tune -> higher-res sim holds -> output
    mm = MindMap(); tid = mm.add("rough idea")
    be = FakeBackend([
        "IDEA: rough", "MODEL: rough model",
        "VERDICT: flawed\nREASON: misses damping",
        "MODEL: refined model with damping",
        "VERDICT: viable\nREASON: holds now",
        "CONCEPT: damped solution",
    ])
    r = asyncio.run(run_lifecycle(mm, tid, be, "rough idea", max_reframes=1))
    assert r["status"] == "resolved" and r["reframes"] == 1


def test_flawed_exhausts_finetune_then_prunes():
    mm = MindMap(); tid = mm.add("bad")
    be = FakeBackend([
        "IDEA: bad", "MODEL: bad",
        "VERDICT: flawed\nREASON: a",
        "MODEL: still bad", "VERDICT: flawed\nREASON: b",
    ])
    r = asyncio.run(run_lifecycle(mm, tid, be, "bad", max_reframes=1))
    assert r["status"] == "pruned"


def test_uncertain_triggers_debugger_reframe_then_resolves():
    mm = MindMap(); tid = mm.add("stuck idea")
    be = FakeBackend([
        "IDEA: ambiguous approach",
        "MODEL: unclear structure",
        "VERDICT: uncertain\nREASON: framing ambiguous",
        "MODEL: reframed clearer structure",   # debugger reframe -> WIREFRAME
        "VERDICT: viable\nREASON: now holds",
        "CONCEPT: resolved concept",
    ])
    r = asyncio.run(run_lifecycle(mm, tid, be, "stuck idea"))
    assert r["final_phase"] == "RESOLVE"
    assert r["reframes"] == 1
    assert mm.get(tid).stall_count >= 1


def test_uncertain_exhausts_reframes_then_prunes():
    mm = MindMap(); tid = mm.add("hopeless")
    be = FakeBackend([
        "IDEA: x", "MODEL: x",
        "VERDICT: uncertain\nREASON: a",
        "MODEL: x", "VERDICT: uncertain\nREASON: b",
    ])
    r = asyncio.run(run_lifecycle(mm, tid, be, "hopeless", max_reframes=1))
    assert r["final_phase"] == "PRUNE"
    assert r["reframes"] == 1


def test_unsound_is_terminal_without_rework():
    """A brief that cannot be satisfied is a finished answer, not a stall.

    Live evidence: on the calibration set 48/50 threads named a real flaw
    and 49/50 were still pruned, because 'flawed' reads as 'rework my
    wireframe'. A correct rejection of an impossible brief was being
    discarded as 'stalled, uncertain after reframe'."""
    mm = MindMap(); tid = mm.add("impossible brief")
    be = FakeBackend([
        "IDEA: sub-ambient passive cooling",
        "MODEL: large fin array in 50 C ambient",
        "VERDICT: unsound\nREASON: heat cannot flow from a 20 C box into 50 C air",
    ])
    r = asyncio.run(run_lifecycle(mm, tid, be, "impossible brief"))
    assert r["status"] == "rejected"
    assert r["reframes"] == 0
    assert len(be.calls) == 3          # SEED, WIREFRAME, SIMULATE - no rework, no RESOLVE
    assert mm.get(tid).meta["verdict"] == "unsound"


def test_unsound_is_neither_pruned_nor_resolved():
    mm = MindMap(); tid = mm.add("impossible")
    be = FakeBackend([
        "IDEA: x", "MODEL: x",
        "VERDICT: unsound\nREASON: violates conservation of energy",
    ])
    r = asyncio.run(run_lifecycle(mm, tid, be, "impossible"))
    assert r["status"] not in ("pruned", "resolved")


def test_unsound_survives_an_exhausted_reframe_budget():
    """max_reframes=0 must not force an unsatisfiable brief into rework."""
    mm = MindMap(); tid = mm.add("impossible")
    be = FakeBackend([
        "IDEA: x", "MODEL: x",
        "VERDICT: unsound\nREASON: perpetual motion",
    ])
    r = asyncio.run(run_lifecycle(mm, tid, be, "impossible", max_reframes=0))
    assert r["status"] == "rejected" and r["reframes"] == 0


def test_the_simulate_prompt_offers_unsound():
    from synthmind.prompts import PHASE_SYSTEM
    assert "unsound" in PHASE_SYSTEM["SIMULATE"]
