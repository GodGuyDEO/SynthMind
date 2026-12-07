"""Role-routed fleet (OUTLINE §4, M2b): cheap fast model diverges
(SEED/WIREFRAME), strong model converges (SIMULATE/RESOLVE). Evidence:
LFM3-1.7B 270 tok/s 56 MiB/seq for ideation; Qwen3.5-9B math 3/3 for
simulation. Deterministic routing = resource decision (code); phase
content = intellectual decision (model)."""


class RoleFleet:
    def __init__(self, ideation, simulation):
        self.ideation = ideation
        self.simulation = simulation

    def for_phase(self, phase):
        if phase in ("SEED", "WIREFRAME"):
            return self.ideation
        return self.simulation


class BackendPool:
    """Round-robin across multiple backends — shard one role over several GPUs.
    Saturation finding: routing simulation to a single GPU pegs it at 100%
    while the other cards idle. A pool spreads the bottleneck phase across
    all available cards (e.g. 9B simulation on GPU1/2/3).

    `weights` makes the share proportional to backend speed: a hetero fleet
    (GPU + CPU) must not give a 3.5 tok/s CPU leg an equal share of the work,
    or the slowest leg gates the whole fleet. Weights are relative integers
    (e.g. tok/s from the scaling benchmark)."""

    def __init__(self, backends, weights=None):
        self.backends = list(backends)
        if weights is None:
            weights = [1] * len(self.backends)
        if len(weights) != len(self.backends):
            raise ValueError("weights must match backends")
        ring = []
        for i, w in enumerate(weights):
            ring.extend([i] * max(0, int(w)))
        self._ring = ring or list(range(len(self.backends)))
        self._i = 0

    async def chat(self, *args, **kwargs):
        be = self.backends[self._ring[self._i % len(self._ring)]]
        self._i += 1
        return await be.chat(*args, **kwargs)
