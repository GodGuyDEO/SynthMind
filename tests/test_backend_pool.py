import asyncio
from synthmind.fleet import BackendPool, RoleFleet
from synthmind.mindmap import MindMap
from synthmind.lifecycle import run_lifecycle
from tests.test_worker import FakeBackend


def test_pool_round_robins():
    a = FakeBackend(["r1", "r1"]); b = FakeBackend(["r2", "r2"]); c = FakeBackend(["r3", "r3"])
    pool = BackendPool([a, b, c])
    async def go():
        return [await pool.chat([]) for _ in range(6)]
    asyncio.run(go())
    assert len(a.calls) == 2 and len(b.calls) == 2 and len(c.calls) == 2


def test_rolefleet_simulation_pool_shards_phases():
    ide = FakeBackend(["IDEA: x", "MODEL: y"])
    s1 = FakeBackend(["VERDICT: viable\nREASON: z", "CONCEPT: w"])
    s2 = FakeBackend(["VERDICT: viable\nREASON: z", "CONCEPT: w"])
    fleet = RoleFleet(ide, BackendPool([s1, s2]))
    mm = MindMap(); tid = mm.add("p")
    r = asyncio.run(run_lifecycle(mm, tid, fleet, "p"))
    assert r["status"] == "resolved"
    # SIMULATE -> s1, RESOLVE -> s2 (round-robin across the 2 simulation GPUs)
    assert len(s1.calls) == 1 and len(s2.calls) == 1
    assert len(ide.calls) == 2


class _Recorder:
    def __init__(self, name):
        self.name = name
        self.calls = 0

    async def chat(self, *a, **k):
        self.calls += 1
        return {"text": self.name}


def test_pool_weights_route_proportionally():
    import asyncio
    rs = [_Recorder("a"), _Recorder("b"), _Recorder("c")]
    pool = BackendPool(rs, weights=[2, 1, 0])
    asyncio.run(_drive(pool, 6))
    assert rs[0].calls == 4 and rs[1].calls == 2 and rs[2].calls == 0


def test_pool_weights_default_is_even():
    import asyncio
    rs = [_Recorder("a"), _Recorder("b")]
    pool = BackendPool(rs)
    asyncio.run(_drive(pool, 4))
    assert rs[0].calls == 2 and rs[1].calls == 2


def test_pool_weights_length_mismatch_raises():
    import pytest
    with pytest.raises(ValueError):
        BackendPool([_Recorder("a")], weights=[1, 2])


async def _drive(pool, n):
    for _ in range(n):
        await pool.chat([{"role": "user", "content": "x"}])
