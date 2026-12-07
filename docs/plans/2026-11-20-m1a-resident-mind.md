# SynthMind M1a — Resident Mind Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Build the resident tier of the synthetic mind — MindMap (persistent
thread state + typed edges + bundle/prune semantics), phase machine with
M3-derived token budgets, and arousal→active-budget mapping. Pure logic, mock
only, no LLM calls, no neuroweaver dependency yet (M2).

**Architecture:** Two-tier thread model (OUTLINE §2). This plan implements the
resident tier + deterministic phase/resource logic. Active-tier KV promotion
lands in M2.

**Tech Stack:** Python 3 stdlib only, pytest, dataclasses. Repo: ~/SynthMind.

---

### Task 1: ResidentThread + MindMap add/get/link

**Objective:** Persistent thread nodes with typed mental-map edges.

**Files:**
- Create: `synthmind/__init__.py` (empty)
- Create: `synthmind/mindmap.py`
- Test: `tests/test_mindmap.py`

**Step 1: Write failing test**

```python
# tests/test_mindmap.py
from synthmind.mindmap import MindMap, EDGE_KINDS


def test_add_returns_unique_ids_and_get_roundtrips():
    mm = MindMap()
    a = mm.add("lawnmower engine analogy")
    b = mm.add("car engine comparison")
    assert a != b
    assert mm.get(a).seed == "lawnmower engine analogy"
    assert mm.get(a).phase == "SEED"
    assert mm.get(a).status == "resident"


def test_parent_child_creates_typed_edges():
    mm = MindMap()
    p = mm.add("primary thread")
    c = mm.add("daughter idea", parent=p)
    assert mm.get(c).parent == p
    kinds = {(s, d, k) for s, d, k in mm.edges(c)}
    assert (c, p, "daughter") in kinds
    assert (p, c, "parent") in {(s, d, k) for s, d, k in mm.edges(p)}


def test_link_rejects_unknown_kind_and_unknown_thread():
    mm = MindMap()
    a = mm.add("a")
    b = mm.add("b")
    try:
        mm.link(a, b, "telepathy")
        assert False, "unknown edge kind accepted"
    except ValueError:
        pass
    try:
        mm.link(a, "m999", "analogy")
        assert False, "unknown thread accepted"
    except KeyError:
        pass
    mm.link(a, b, "analogy")
    assert (a, b, "analogy") in set(mm.edges())


def test_edge_kinds_cover_profile_semantics():
    assert {"analogy", "conflict", "bundle", "parent", "daughter",
            "sim_result"} <= EDGE_KINDS
```

**Step 2: Run test to verify failure**

Run: `cd ~/SynthMind && python3 -m pytest tests/test_mindmap.py -v`
Expected: FAIL — ModuleNotFoundError (synthmind.mindmap missing)

**Step 3: Write minimal implementation**

```python
# synthmind/mindmap.py
"""Resident mind: persistent thread state + typed mental-map edges.

Two-tier architecture (OUTLINE §2): resident threads are cheap persistent
state (dozens-hundreds); active threads are KV slots (12-24/GPU, M2).
Pure logic, no LLM calls.
"""
from dataclasses import dataclass, field

EDGE_KINDS = {"analogy", "conflict", "bundle", "parent", "daughter", "sim_result"}
STATUSES = {"resident", "active", "bundled", "pruned", "resolved"}


@dataclass
class ResidentThread:
    tid: str
    seed: str
    phase: str = "SEED"
    status: str = "resident"
    parent: str | None = None
    content: str = ""
    tokens_spent: int = 0
    stall_count: int = 0
    meta: dict = field(default_factory=dict)


class MindMap:
    def __init__(self):
        self._threads = {}
        self._edges = []
        self._n = 0

    def add(self, seed, parent=None, phase="SEED"):
        if parent is not None and parent not in self._threads:
            raise KeyError(parent)
        self._n += 1
        tid = f"m{self._n:03d}"
        self._threads[tid] = ResidentThread(tid=tid, seed=seed,
                                            parent=parent, phase=phase)
        if parent is not None:
            self._edges.append((parent, tid, "parent"))
            self._edges.append((tid, parent, "daughter"))
        return tid

    def get(self, tid):
        return self._threads[tid]

    def link(self, a, b, kind):
        if kind not in EDGE_KINDS:
            raise ValueError(f"unknown edge kind: {kind}")
        if a not in self._threads or b not in self._threads:
            raise KeyError(a if a not in self._threads else b)
        self._edges.append((a, b, kind))

    def edges(self, tid=None, kind=None):
        return [(s, d, k) for s, d, k in self._edges
                if (tid is None or s == tid or d == tid)
                and (kind is None or k == kind)]

    def by_status(self, status):
        return [t for t in self._threads.values() if t.status == status]
```

Also create empty `synthmind/__init__.py`.

**Step 4: Run test to verify pass**

Run: `python3 -m pytest tests/test_mindmap.py -v` → 4 passed
Run: `python3 -m pytest tests/ -q` → all pass

**Step 5: Commit**

```bash
git add synthmind/ tests/test_mindmap.py
git commit -m "M1a: MindMap resident threads + typed edges (TDD)"
```

---

### Task 2: Bundle + prune semantics (never exclude, never delete)

**Objective:** Conflicting threads bundle for later analysis and remain
individually accessible; pruned daughter ideas keep an audit record.

**Files:**
- Modify: `synthmind/mindmap.py` (add methods)
- Test: `tests/test_bundle_prune.py`

**Step 1: Write failing test**

```python
# tests/test_bundle_prune.py
from synthmind.mindmap import MindMap


def test_bundle_creates_node_marks_members_keeps_access():
    mm = MindMap()
    a = mm.add("thread A claims X")
    b = mm.add("thread B claims not-X")
    bundle = mm.bundle(a, b, reason="X vs not-X")
    assert mm.get(a).status == "bundled"
    assert mm.get(b).status == "bundled"
    assert mm.get(a).seed == "thread A claims X"  # individually accessible
    bn = mm.get(bundle)
    assert bn.phase == "BUNDLE"
    assert bn.meta["reason"] == "X vs not-X"
    assert (a, bundle, "bundle") in set(mm.edges())
    assert (a, b, "conflict") in set(mm.edges())


def test_prune_records_reason_and_never_deletes():
    mm = MindMap()
    p = mm.add("primary")
    d = mm.add("weak daughter", parent=p)
    mm.prune(d, reason="no strong separation")
    assert mm.get(d).status == "pruned"
    assert mm.get(d).meta["prune_reason"] == "no strong separation"
    assert mm.get(p).status == "resident"


def test_bundle_rejects_self_and_unknown():
    mm = MindMap()
    a = mm.add("a")
    try:
        mm.bundle(a, a, reason="self")
        assert False
    except ValueError:
        pass
    try:
        mm.bundle(a, "m999", reason="ghost")
        assert False
    except KeyError:
        pass
```

**Step 2: Run → FAIL** (AttributeError: bundle/prune missing)

**Step 3: Append to MindMap**

```python
    def bundle(self, a, b, reason=""):
        if a == b:
            raise ValueError("cannot bundle a thread with itself")
        if a not in self._threads or b not in self._threads:
            raise KeyError(a if a not in self._threads else b)
        self.link(a, b, "conflict")
        bid = self.add(f"bundle: {reason}", phase="BUNDLE")
        self._threads[bid].meta["reason"] = reason
        self._threads[bid].meta["members"] = [a, b]
        for m in (a, b):
            self._threads[m].status = "bundled"
            self.link(m, bid, "bundle")
        return bid

    def prune(self, tid, reason=""):
        t = self._threads[tid]
        t.status = "pruned"
        t.meta["prune_reason"] = reason
```

**Step 4: Run → 3 passed; full suite green. Step 5: Commit**
`git commit -am "M1a: bundle/prune semantics — never exclude, never delete (TDD)"`

---

### Task 3: Phase machine + M3 token budgets + arousal mapping

**Objective:** Deterministic legal phase transitions, per-phase token
economics from M3 evidence, arousal→active-thread budget.

**Files:**
- Create: `synthmind/phases.py`
- Create: `synthmind/arousal.py`
- Test: `tests/test_phases.py`, `tests/test_arousal.py`

**Step 1: Write failing tests**

```python
# tests/test_phases.py
import pytest
from synthmind.mindmap import MindMap
from synthmind.phases import advance, budget, LEGAL, BUDGETS


def test_legal_chain_seed_to_resolve():
    mm = MindMap()
    t = mm.get(mm.add("idea"))
    for phase in ("WIREFRAME", "SIMULATE", "RESOLVE"):
        advance(t, phase)
    assert t.phase == "RESOLVE"


def test_illegal_transitions_rejected():
    mm = MindMap()
    t = mm.get(mm.add("idea"))
    with pytest.raises(ValueError):
        advance(t, "RESOLVE")  # cannot skip wireframe+simulate
    advance(t, "WIREFRAME")
    advance(t, "SIMULATE")
    advance(t, "RESOLVE")
    with pytest.raises(ValueError):
        advance(t, "SEED")  # terminal


def test_debugger_reframe_simulate_to_wireframe():
    mm = MindMap()
    t = mm.get(mm.add("stuck idea"))
    advance(t, "WIREFRAME")
    advance(t, "SIMULATE")
    advance(t, "WIREFRAME")  # meta-debugger alternative logic process
    assert t.phase == "WIREFRAME"


def test_budgets_match_m3_evidence():
    assert BUDGETS == {"SEED": 400, "WIREFRAME": 800,
                       "SIMULATE": 4000, "RESOLVE": 2000}
    assert budget("SIMULATE") == 4000
    with pytest.raises(KeyError):
        budget("BUNDLE")  # bundle nodes inherit member budgets, no own
```

```python
# tests/test_arousal.py
from synthmind.arousal import active_budget


def test_quiet_vs_music_scaling():
    assert active_budget(0.0, slots=24) == 6    # quiet: few active
    assert active_budget(1.0, slots=24) == 24   # music: max active
    assert active_budget(0.5, slots=24) == 15


def test_bounds_and_clamping():
    assert active_budget(-1.0, slots=24) == 6
    assert active_budget(2.0, slots=24) == 24
    assert active_budget(0.0, slots=1) == 1     # never zero — mind runs
```

**Step 2: Run → FAIL** (modules missing)

**Step 3: Implement**

```python
# synthmind/phases.py
"""Deterministic phase machine (OUTLINE §3). Transitions are code;
phase CONTENT is the model's decision. Budgets from M3 evidence:
400-tok caps fragment continuous reasoning (800-3900 tok needed)."""

LEGAL = {
    "SEED": {"WIREFRAME", "PRUNE"},
    "WIREFRAME": {"SIMULATE", "PRUNE"},
    "SIMULATE": {"RESOLVE", "PRUNE", "WIREFRAME"},
    "RESOLVE": set(),
    "PRUNE": set(),
    "BUNDLE": {"SIMULATE", "PRUNE"},
}
BUDGETS = {"SEED": 400, "WIREFRAME": 800, "SIMULATE": 4000, "RESOLVE": 2000}


def advance(thread, to):
    if to not in LEGAL.get(thread.phase, set()):
        raise ValueError(f"illegal transition {thread.phase} -> {to}")
    thread.phase = to


def budget(phase):
    return BUDGETS[phase]
```

```python
# synthmind/arousal.py
"""Arousal modulation (OUTLINE §6): quiet -> dozens resident / few active;
music -> max active. v1 manual parameter; BCI input is M6 (dongle absent)."""


def active_budget(arousal, slots):
    a = min(1.0, max(0.0, arousal))
    return max(1, round(slots * (0.25 + 0.75 * a)))
```

**Step 4: Run → 6 passed; full suite green. Step 5: Commit**
`git commit -am "M1a: phase machine + M3 budgets + arousal mapping (TDD)"`

---

## Verification (end of M1a)
- `python3 -m pytest tests/ -q` → 13 passed
- E1 partial: lifecycle transitions deterministic, bundle/prune auditable
- Next plan increment (M1b): stall-evidence detection + MindMap JSON
  persistence + mock-backend lifecycle integration reusing neuroweaver EventLog.
