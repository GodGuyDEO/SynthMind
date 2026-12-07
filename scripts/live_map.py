#!/usr/bin/env python3
"""LIVE mode: run the fleet while a monitor thread re-renders ~/mindmap.html
every 4s (atomic tmp+replace). Open the display as
file://~/mindmap.html?live and it auto-refreshes — you watch
threads spawn -> simulate -> resolve in real time. Safe 2-GPU (GPU0 ideation,
GPU1 simulation)."""
import asyncio, os, sys, json, time, threading
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT); sys.path.insert(0,os.path.expanduser("~/NeuroWeaver"))
from neuroweaver.backend import LlamaServerBackend
from synthmind.mindmap import MindMap
from synthmind.fleet import RoleFleet
from synthmind.fleet_scheduler import ActivePool, FleetScheduler
PROBLEM=("A multirotor drone vibrates at hover throttle, blurring the camera feed. "
         "Diagnose the cause and propose a fix via cross-domain analogy.")
N=int(sys.argv[1]) if len(sys.argv)>1 else 24
def be(p): return LlamaServerBackend(f"http://127.0.0.1:{p}",timeout=600,
    extra_body={"chat_template_kwargs":{"enable_thinking":False}})
stop=False
def renderer(mm, tmpl_path, out):
    while not stop:
        try:
            d=mm.to_dict()
            html=open(tmpl_path).read().replace("__MINDMAP_JSON__",
                  json.dumps(d).replace("</","<\\/"))
            tmp=out+".tmp"; open(tmp,"w").write(html); os.replace(tmp,out)
        except Exception as e:
            print("render err:",e,flush=True)
        time.sleep(4)
async def main():
    global stop
    ide=be(8080); sim=be(8081)
    mm=MindMap()
    for i in range(N): mm.add(f"drone hover vibration — angle {i}")
    pool=ActivePool({"ideation":16,"simulation":8})
    sched=FleetScheduler(mm,RoleFleet(ide,sim),pool,PROBLEM,arousal=1.0,
                         max_reframes=1,seed=100,temperature=0.85)
    tmpl=os.path.join(ROOT,"display/mindmap.html"); out=os.path.expanduser("~/mindmap.html")
    th=threading.Thread(target=renderer,args=(mm,tmpl,out),daemon=True); th.start()
    print(f"LIVE: {N} threads | budget={sched.budget} | ideation=16 GPU0 simulation=8 GPU1 | rendering every 4s -> {out}?live",flush=True)
    while sched.ticks<300:
        n=await sched.tick()
        if n==0: break
        print(f"  tick {sched.ticks}: {n} concurrent | resolved={len(mm.by_status('resolved'))} pruned={len(mm.by_status('pruned'))}",flush=True)
    stop=True; th.join(timeout=6)
    s=sched.summary(); tok=sum(t.tokens_spent for t in mm._threads.values())
    d=mm.to_dict()
    print(f"FINAL ticks={s['ticks']} resolved={len(s['resolved'])} pruned={len(s['pruned'])} edges={len(d['edges'])} tok={tok}",flush=True)
    mm.export_json(os.path.join(ROOT,"results/live-map.json"))
    print("LIVE_COMPLETE — final map at ~/mindmap.html",flush=True)
asyncio.run(main())
