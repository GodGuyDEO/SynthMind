#!/usr/bin/env python3
"""CPU-ONLY Mental Map on chassis-main — Granite ideation (:9080) + Qwen3.5-9B
simulation (:9081), both -ngl 0 on the Xeon E5-2699 v4s. Bundling OFF (CPU
budget); renders results/cpu-map.html for inspection."""
import asyncio, os, sys, json, time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT); sys.path.insert(0,os.path.expanduser("~/NeuroWeaver"))
from neuroweaver.backend import LlamaServerBackend
from synthmind.mindmap import MindMap
from synthmind.fleet import RoleFleet
from synthmind.fleet_scheduler import ActivePool, FleetScheduler

PROBLEM=("A multirotor drone vibrates at hover throttle, blurring the camera feed. "
         "Diagnose the cause and propose a fix via cross-domain analogy.")
N=int(sys.argv[1]) if len(sys.argv)>1 else 8
IDE=int(sys.argv[2]) if len(sys.argv)>2 else 8
SIM=int(sys.argv[3]) if len(sys.argv)>3 else 4
def be(p): return LlamaServerBackend(f"http://127.0.0.1:{p}",timeout=1800,
    extra_body={"chat_template_kwargs":{"enable_thinking":False}})
async def main():
    ide=be(9080); sim=be(9081)
    mm=MindMap()
    for i in range(N): mm.add(f"drone hover vibration — angle {i}")
    pool=ActivePool({"ideation":IDE,"simulation":SIM})
    sched=FleetScheduler(mm,RoleFleet(ide,sim),pool,PROBLEM,arousal=1.0,
                         max_reframes=1,seed=100,temperature=0.85)
    print(f"CPU MAP (max): {N} threads | budget={sched.budget} | ideation={IDE} CPU simulation={SIM} CPU",flush=True)
    T0=time.monotonic()
    while sched.ticks<300:
        tt=time.monotonic(); n=await sched.tick(); dt=time.monotonic()-tt
        if n==0: break
        print(f"  tick {sched.ticks}: {n} concurrent, {dt:.1f}s | resolved={len(mm.by_status('resolved'))} pruned={len(mm.by_status('pruned'))}",flush=True)
    wall=time.monotonic()-T0
    s=sched.summary(); tok=sum(t.tokens_spent for t in mm._threads.values())
    d=mm.to_dict()
    print(f"CPU FINAL ticks={s['ticks']} resolved={len(s['resolved'])} pruned={len(s['pruned'])} tok={tok} wall={wall:.1f}s agg={tok/wall:.1f} tok/s",flush=True)
    mm.export_json(os.path.join(ROOT,"results/cpu-map.json"))
    tmpl=open(os.path.join(ROOT,"display/mindmap.html")).read()
    open(os.path.join(ROOT,"results/cpu-map.html"),"w").write(tmpl.replace("__MINDMAP_JSON__",json.dumps(d).replace("</","<\\/")))
    print("Wrote results/cpu-map.json + results/cpu-map.html",flush=True)
asyncio.run(main())
