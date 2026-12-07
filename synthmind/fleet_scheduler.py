"""Concurrent fleet scheduler (OUTLINE §2, M2c): resident->active KV-slot
promotion/demotion for DOZENS of concurrent threads. Attention is scarce
(active slots bounded by arousal budget + per-model capacity); residence is
cheap (MindMap state). Deterministic resource decisions; models make
intellectual decisions. This is the piece that makes it a mind map, not a
single train of thought."""


class ActivePool:
    def __init__(self, caps):
        self.caps = dict(caps)
        self.used = {r: 0 for r in caps}

    def role(self, phase):
        return "ideation" if phase in ("SEED", "WIREFRAME") else "simulation"

    def try_acquire(self, phase):
        r = self.role(phase)
        if self.used[r] < self.caps[r]:
            self.used[r] += 1
            return True
        return False

    def release_role(self, role):
        self.used[role] = max(0, self.used[role] - 1)

    def active_count(self):
        return sum(self.used.values())


import asyncio
from .arousal import active_budget
from .phases import advance
from .step import step_thread

PHASE_RANK = {"SEED": 0, "WIREFRAME": 1, "SIMULATE": 2, "RESOLVE": 3}
STEP_PHASES = set(PHASE_RANK)


class FleetScheduler:
    """Promotes resident threads to active KV slots (bounded by arousal
    budget + per-model capacity), runs ONE phase each concurrently, demotes
    on completion, advances deterministically. Braids dozens of threads."""

    def __init__(self, mm, fleet, pool, problem, arousal=0.5, max_reframes=1,
                 seed=0, temperature=0.7, debugger=None, auditor=None,
                 incubate=0, gate=None):
        self.mm = mm; self.fleet = fleet; self.pool = pool
        self.problem = problem; self.max_reframes = max_reframes
        self.seed = seed; self.temperature = temperature; self.debugger = debugger
        self.auditor = auditor; self.incubate = incubate; self.gate = gate
        self.budget = active_budget(arousal, sum(pool.caps.values()))
        self.ticks = 0

    def eligible(self):
        ts = [t for t in self.mm.by_status("resident") if t.phase in STEP_PHASES]
        return sorted(ts, key=lambda t: (PHASE_RANK[t.phase], -t.stall_count, t.tid))

    def _wake(self):
        """M7: release incubated threads whose suspension has expired back
        into the chain with one fresh chance."""
        for t in self.mm.by_status("suspended"):
            if t.meta.get("suspend_until", 0) <= self.ticks:
                t.status = "resident"
                advance(t, "WIREFRAME")

    async def tick(self):
        self._wake()
        promoted = []; roles = {}
        for t in self.eligible():
            if self.pool.active_count() >= self.budget:
                break
            if self.pool.try_acquire(t.phase):
                roles[t.tid] = self.pool.role(t.phase)
                t.status = "active"; promoted.append(t)
        if not promoted:
            return 0

        async def run(t):
            try:
                tseed = self.seed + int(t.tid[1:])
                return await step_thread(self.mm, t.tid, self.fleet, self.problem,
                                         self.max_reframes, seed=tseed,
                                         temperature=self.temperature,
                                         debugger=self.debugger,
                                         auditor=self.auditor,
                                         tick=self.ticks,
                                         incubate=self.incubate,
                                         gate=self.gate)
            finally:
                self.pool.release_role(roles[t.tid])

        await asyncio.gather(*[run(t) for t in promoted])
        for t in promoted:
            if t.status not in ("resolved", "rejected", "pruned", "suspended"):
                t.status = "resident"
        self.ticks += 1
        return len(promoted)

    async def run(self, max_ticks=200):
        while self.ticks < max_ticks:
            if await self.tick() == 0:
                if not self.mm.by_status("suspended"):
                    break
                self.ticks += 1      # idle tick: incubation time still passes
        return self.summary()

    def summary(self):
        return {"ticks": self.ticks,
                "resolved": [t.tid for t in self.mm.by_status("resolved")],
                "rejected": [t.tid for t in self.mm.by_status("rejected")],
                "pruned": [t.tid for t in self.mm.by_status("pruned")],
                "bundled": [t.tid for t in self.mm.by_status("bundled")],
                "resident": [t.tid for t in self.mm.by_status("resident")]}
