#!/usr/bin/env python3
"""E2c — CONCURRENT FLEET: dozens of resident threads braided through the
dual-GPU role-routed fleet, bounded by active KV slots. The mind map, not a
single train of thought. LFM3 diverges (GPU0), 9B converges (GPU1)."""
import asyncio, os, sys, json, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.expanduser("~/NeuroWeaver"))
from neuroweaver.backend import LlamaServerBackend
from synthmind.mindmap import MindMap
from synthmind.fleet import RoleFleet
from synthmind.fleet_scheduler import ActivePool, FleetScheduler

PROBLEM = ("A multirotor drone vibrates at hover throttle, blurring the camera "
           "feed. Diagnose the cause and propose a fix via cross-domain analogy.")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
AROUSAL = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0

async def main():
    ide = LlamaServerBackend("http://127.0.0.1:8080", timeout=300,
                             extra_body={"chat_template_kwargs": {"enable_thinking": False}})
    sim = LlamaServerBackend("http://127.0.0.1:8081", timeout=300,
                             extra_body={"chat_template_kwargs": {"enable_thinking": False}})
    fleet = RoleFleet(ide, sim)
    mm = MindMap()
    for i in range(N):
        mm.add(f"drone hover vibration — divergent angle {i}")
    pool = ActivePool({"ideation": 8, "simulation": 4})
    sched = FleetScheduler(mm, fleet, pool, PROBLEM, arousal=AROUSAL,
                           max_reframes=1, seed=100, temperature=0.85)
    print(f"CONCURRENT FLEET: {N} resident threads | arousal={AROUSAL} "
          f"budget={sched.budget} | caps ideation=8 simulation=4")
    t0 = time.monotonic(); ticklog = []
    while sched.ticks < 200:
        before = {t.tid: t.phase for t in mm.by_status("resident")}
        n = await sched.tick()
        if n == 0: break
        active = [t.tid for t in mm.by_status("active")]
        ticklog.append({"tick": sched.ticks, "promoted": n,
                        "phases": [mm.get(x).phase for x in before if x in active]})
        print(f"  tick {sched.ticks}: promoted {n} concurrent | "
              f"resolved={len(mm.by_status('resolved'))} pruned={len(mm.by_status('pruned'))}")
    wall = time.monotonic() - t0
    s = sched.summary()
    total_tok = sum(t.tokens_spent for t in mm._threads.values())
    print(f"\nFINAL: ticks={s['ticks']} resolved={len(s['resolved'])} "
          f"pruned={len(s['pruned'])} resident={len(s['resident'])} "
          f"bundled={len(s['bundled'])} | total_tokens={total_tok} wall={wall:.1f}s")
    print(f"RESOLVED concepts:")
    for tid in s["resolved"]:
        t = mm.get(tid)
        from synthmind.prompts import extract_tag
        print(f"  {tid}: {extract_tag(t.content, 'CONCEPT')}")
    json.dump({"problem": PROBLEM, "n_threads": N, "arousal": AROUSAL,
               "wall": wall, "total_tokens": total_tok, "ticklog": ticklog,
               "summary": s,
               "threads": {t.tid: {"phase": t.phase, "status": t.status,
                                    "tokens": t.tokens_spent, "stall": t.stall_count,
                                    "content": t.content} for t in mm._threads.values()}},
              open(os.path.join(ROOT, "results/e2c-concurrent-fleet.json"), "w"), indent=2)
    print("Evidence: results/e2c-concurrent-fleet.json")

asyncio.run(main())
