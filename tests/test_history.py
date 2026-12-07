import asyncio
from synthmind.mindmap import MindMap
from synthmind.fleet import RoleFleet
from synthmind.lifecycle import run_lifecycle
from tests.test_worker import FakeBackend


def _run(prune=False):
    ide = FakeBackend(["IDEA: x", "MODEL: y", "MODEL: refined"])
    sim = FakeBackend(["VERDICT: flawed\nREASON: z", "VERDICT: flawed\nREASON: z2", "CONCEPT: w"] if prune
                      else ["VERDICT: viable\nREASON: z", "CONCEPT: w"])
    mm = MindMap(); tid = mm.add("p")
    asyncio.run(run_lifecycle(mm, tid, RoleFleet(ide, sim), "p"))
    return mm, tid


def test_history_records_full_chain():
    mm, tid = _run()
    phases = [h["phase"] for h in mm.get(tid).history]
    assert phases == ["SEED", "WIREFRAME", "SIMULATE", "RESOLVE"]


def test_history_records_prune_endpoint():
    mm, tid = _run(prune=True)
    phases = [h["phase"] for h in mm.get(tid).history]
    # M5: flawed -> fine-tune (WIREFRAME) -> higher-res SIMULATE -> still flawed -> PRUNE
    assert phases == ["SEED", "WIREFRAME", "SIMULATE", "WIREFRAME", "SIMULATE", "PRUNE"]


def test_history_tokens_monotonic_and_in_export():
    mm, tid = _run()
    toks = [h["tokens"] for h in mm.get(tid).history]
    assert toks == sorted(toks)
    d = mm.to_dict()
    th = [t for t in d["threads"] if t["tid"] == tid][0]
    assert th["history"][0]["phase"] == "SEED"
    assert len(th["history"]) == 4
