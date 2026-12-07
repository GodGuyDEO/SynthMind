"""Deterministic phase machine (OUTLINE §3). Transitions are code;
phase CONTENT is the model's decision. Budgets from M3 evidence:
400-tok caps fragment continuous reasoning (800-3900 tok needed)."""

import os

LEGAL = {
    "SEED": {"WIREFRAME", "PRUNE"},
    "WIREFRAME": {"SIMULATE", "PRUNE"},
    "SIMULATE": {"RESOLVE", "PRUNE", "WIREFRAME", "SUSPEND"},
    "RESOLVE": set(),
    "PRUNE": set(),
    "SUSPEND": {"WIREFRAME", "PRUNE"},
    "BUNDLE": {"SIMULATE", "PRUNE"},
}
BUDGETS = {"SEED": 400, "WIREFRAME": 800, "SIMULATE": 4000, "RESOLVE": 2000}


def _override(key, env):
    """A verbose model on a slower host overruns the M3-measured caps; the
    budgets stay the default but a host may raise them."""
    v = os.environ.get(env)
    return int(v) if v else BUDGETS[key]


def budget(phase):
    return _override(phase, f"SM_BUDGET_{phase}")


def advance(thread, to):
    if to not in LEGAL.get(thread.phase, set()):
        raise ValueError(f"illegal transition {thread.phase} -> {to}")
    thread.phase = to
    thread.history.append({"phase": to, "tokens": thread.tokens_spent})
