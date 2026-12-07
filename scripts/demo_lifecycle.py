#!/usr/bin/env python3
"""E1-style deterministic lifecycle trace — MOCK content, REAL logic.

Shows the resident mind's logic chain firing: divergence, wireframe->
simulate->resolve, pruning, conflict bundling, debugger reframe on stall,
arousal scaling. No LLM calls; content is hand-written placeholder.
The first REAL thought is M2 (fleet integration, gated on OUTLINE approval).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from synthmind.mindmap import MindMap
from synthmind.phases import advance, budget
from synthmind.arousal import active_budget

mm = MindMap()
def show(msg): print(f"  {msg}")

print("PROBLEM: single-cylinder lawnmower engine vibrates at idle — diagnose")
print(f"\n[arousal 0.3 quiet] active budget = {active_budget(0.3, 24)} of 24 slots")

print("\nSEED — divergent ideation (cheap, short):")
m1 = mm.add("lawnmower single-cyl idle vibration"); show(f"{m1} SEED budget={budget('SEED')}")
m2 = mm.add("car-engine balance-shaft analogy", parent=m1); show(f"{m2} SEED (daughter of {m1})")
m3 = mm.add("flywheel mass tuning", parent=m1); show(f"{m3} SEED (daughter of {m1})")
m4 = mm.add("claim: vibration = ignition timing"); show(f"{m4} SEED")
m5 = mm.add("claim: vibration = mechanical imbalance"); show(f"{m5} SEED")

print("\nPRUNE — weak daughter, no strong separation:")
mm.prune(m3, reason="no strong separation from primary"); show(f"{m3} pruned (audit kept, never deleted)")

print("\nBUNDLE — conflicting claims held for later analysis:")
b = mm.bundle(m4, m5, reason="timing vs imbalance"); show(f"{b} BUNDLE node; {m4},{m5} bundled, still individually accessible")

print("\nWIREFRAME -> SIMULATE — the analogy thread converges (long budget):")
advance(mm.get(m2), "WIREFRAME"); show(f"{m2} WIREFRAME budget={budget('WIREFRAME')}")
advance(mm.get(m2), "SIMULATE"); show(f"{m2} SIMULATE budget={budget('SIMULATE')} (continuous reasoning)")

print("\nMETA-DEBUGGER — stall evidence triggers reframe:")
mm.get(m2).stall_count = 3; show(f"{m2} stall_count=3 -> 'you're looking at this wrong'")
advance(mm.get(m2), "WIREFRAME"); show(f"{m2} SIMULATE->WIREFRAME (alternative logic process)")
advance(mm.get(m2), "SIMULATE"); show(f"{m2} re-SIMULATE")
advance(mm.get(m2), "RESOLVE"); show(f"{m2} RESOLVE budget={budget('RESOLVE')} — viability confirmed, mature concept")
mm.get(m2).status = "resolved"

print(f"\n[arousal 1.0 music] active budget = {active_budget(1.0, 24)} of 24 slots")

print("\nMENTAL MAP STATE:")
for st in ("resident", "bundled", "pruned", "resolved"):
    tids = [t.tid for t in mm.by_status(st)]
    print(f"  {st:9s}: {tids}")
print(f"  edges: {len(mm.edges())} typed connections")
print(f"  bundle {b} members: {mm.get(b).meta['members']}")
print("\nLogic chain runs. Thoughts are placeholders until M2 puts a model in the slots.")
