#!/usr/bin/env python3
"""E2-chassis-pascal — SynthMind concurrent fleet on the 4x TITAN X Pascal chassis.

Backend: ollama OpenAI-compatible /v1 endpoint (cuda_v12 runner JITs to sm_61,
verified 100% GPU). LlamaServerBackend speaks it with model name in extra_body,
logprobs disabled (ollama doesn't expose them; SynthMind uses verdict tags).
RoleFleet routes ideation->sm-ideation (Granite), simulation->sm-simulation (9B).
Run ON chassis-pascal after scripts/chassis-pascal_import.sh.
"""
import asyncio, os, sys, json, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.expanduser("~/NeuroWeaver"))
from neuroweaver.backend import LlamaServerBackend
from synthmind.mindmap import MindMap
from synthmind.fleet import RoleFleet
from synthmind.fleet_scheduler import ActivePool, FleetScheduler

OLLAMA = "http://localhost:11434"
PROBLEM = ("A multirotor drone vibrates at hover throttle, blurring the camera "
           "feed. Diagnose the cause and propose a fix via cross-domain analogy.")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 8

def backend(model):
    return LlamaServerBackend(OLLAMA, timeout=300, logprobs=False,
                              extra_body={"model": model})

async def main():
    ide = backend("sm-ideation")        # Granite-4.0-h-tiny
    sim = backend("sm-simulation")      # Qwen3.5-9B
    mm = MindMap()
    for i in range(N):
        mm.add(f"drone hover vibration — angle {i}")
    # 4 Pascal GPUs: generous ideation slots, simulation bounded by 12GB cards
    pool = ActivePool({"ideation": 8, "simulation": 4})
    sched = FleetScheduler(mm, RoleFleet(ide, sim), pool, PROBLEM,
                           arousal=1.0, max_reframes=1, seed=100, temperature=0.85)
    print(f"TESTDYAD FLEET: {N} threads | 4x TITAN X Pascal sm_61 | ollama cuda_v12")
    t0 = time.monotonic()
    while sched.ticks < 200:
        n = await sched.tick()
        if n == 0: break
        print(f"  tick {sched.ticks}: {n} concurrent | "
              f"resolved={len(mm.by_status('resolved'))} pruned={len(mm.by_status('pruned'))}")
    wall = time.monotonic() - t0
    s = sched.summary()
    tok = sum(t.tokens_spent for t in mm._threads.values())
    print(f"FINAL ticks={s['ticks']} resolved={len(s['resolved'])} pruned={len(s['pruned'])} "
          f"tokens={tok} wall={wall:.1f}s")
    from synthmind.prompts import extract_tag
    for tid in s["resolved"]:
        print(f"  {tid}: {extract_tag(mm.get(tid).content,'CONCEPT')}")
    json.dump({"chassis":"chassis-pascal-4xTitanX-Pascal","backend":"ollama-cuda_v12",
               "problem":PROBLEM,"wall":wall,"total_tokens":tok,"summary":s,
               "threads":{t.tid:{"phase":t.phase,"status":t.status,"tokens":t.tokens_spent,
                                  "content":t.content} for t in mm._threads.values()}},
              open(os.path.join(ROOT,"results/e2-chassis-pascal-pascal.json"),"w"),indent=2)
    print("Evidence: results/e2-chassis-pascal-pascal.json")

asyncio.run(main())
