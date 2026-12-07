#!/usr/bin/env python3
"""Render the SynthMind mental map: run a live concurrent fleet (Granite
ideation + 9B simulation + bias-paired debugger), auto-bundle conflicting
resolved concepts, export the MindMap, and inject into display/mindmap.html.
Output: results/mindmap.html (open in a browser) + results/mindmap.json."""
import asyncio, os, sys, json, time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT); sys.path.insert(0,os.path.expanduser("~/NeuroWeaver"))
from neuroweaver.backend import LlamaServerBackend
from synthmind.mindmap import MindMap
from synthmind.fleet import RoleFleet
from synthmind.fleet_scheduler import ActivePool, FleetScheduler
from synthmind.debugger import DebuggerPool
from synthmind.bundler import ConflictBundler

PROBLEM=("A multirotor drone vibrates at hover throttle, blurring the camera feed. "
         "Diagnose the cause and propose a fix via cross-domain analogy.")
N=int(sys.argv[1]) if len(sys.argv)>1 else 8
def be(port): return LlamaServerBackend(f"http://127.0.0.1:{port}",timeout=300,
    extra_body={"chat_template_kwargs":{"enable_thinking":False}})

async def main():
    ide=be(8080); sim=be(8081); harsh=be(8082)   # Granite, 9B, 4B
    dbg=DebuggerPool(harsh, ide)                 # harsh=4B, lenient=Granite
    mm=MindMap()
    for i in range(N): mm.add(f"drone hover vibration — angle {i}")
    pool=ActivePool({"ideation":8,"simulation":4})
    sched=FleetScheduler(mm,RoleFleet(ide,sim),pool,PROBLEM,arousal=1.0,
                         max_reframes=1,seed=100,temperature=0.85,debugger=dbg)
    t0=time.monotonic()
    while sched.ticks<200:
        n=await sched.tick()
        if n==0: break
        print(f"  tick {sched.ticks}: {n} concurrent | resolved={len(mm.by_status('resolved'))} pruned={len(mm.by_status('pruned'))}")
    # auto-bundle conflicting resolved concepts (judge = 9B)
    bundler=ConflictBundler(sim)
    bids=await bundler.bundle_conflicts(mm,PROBLEM)
    wall=time.monotonic()-t0
    s=sched.summary()
    print(f"FINAL ticks={s['ticks']} resolved={len(s['resolved'])} pruned={len(s['pruned'])} bundled={len(s['bundled'])} conflict-bundles={len(bids)} wall={wall:.1f}s")
    os.makedirs(os.path.join(ROOT,"results"),exist_ok=True)
    mm.export_json(os.path.join(ROOT,"results/mindmap.json"))
    tmpl=open(os.path.join(ROOT,"display/mindmap.html")).read()
    html=tmpl.replace("__MINDMAP_JSON__",json.dumps(mm.to_dict()).replace("</","<\\/"))
    open(os.path.join(ROOT,"results/mindmap.html"),"w").write(html)
    print("Rendered: results/mindmap.html (open in browser) + results/mindmap.json")
asyncio.run(main())
