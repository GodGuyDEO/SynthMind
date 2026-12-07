"""Resident mind: persistent thread state + typed mental-map edges.

Two-tier architecture (OUTLINE §2): resident threads are cheap persistent
state (dozens-hundreds); active threads are KV slots (12-24/GPU, M2).
Pure logic, no LLM calls.
"""
import json
from dataclasses import dataclass, field

EDGE_KINDS = {"analogy", "conflict", "bundle", "parent", "daughter", "sim_result"}
STATUSES = {"resident", "active", "bundled", "pruned", "resolved",
            "rejected", "suspended"}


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
    history: list = field(default_factory=list)
    problem: str | None = None      # per-thread question (battery runs)


class MindMap:
    def __init__(self):
        self._threads = {}
        self._edges = []
        self._n = 0
        self.manifest = {}

    def add(self, seed, parent=None, phase="SEED", problem=None):
        if parent is not None and parent not in self._threads:
            raise KeyError(parent)
        self._n += 1
        tid = f"m{self._n:03d}"
        self._threads[tid] = ResidentThread(tid=tid, seed=seed,
                                            parent=parent, phase=phase,
                                            problem=problem,
                                            history=[{"phase": phase, "tokens": 0}])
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

    def to_dict(self):
        return {"manifest": self.manifest,
                "threads": [{"tid": t.tid, "seed": t.seed, "phase": t.phase,
                             "status": t.status, "parent": t.parent,
                             "tokens": t.tokens_spent, "stall": t.stall_count,
                             "problem": t.problem,
                             "content": t.content, "meta": t.meta,
                             "history": t.history}
                            for t in self._threads.values()],
                "edges": [{"src": s, "dst": d, "kind": k} for s, d, k in self._edges]}

    def export_json(self, path):
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)
