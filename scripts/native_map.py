#!/usr/bin/env python3
"""chassis-pascal-native Mental Map — SAFE 2-GPU fleet (Granite ideation GPU0 +
9B simulation GPU1, the config proven stable for 900s). 24 threads, conflict-
bundling ON (creates bundle edges), power/thermal logged to disk every 2s
(persists across any crash). Renders ~/mindmap.html for the live display."""
import asyncio, os, sys, json, time, threading, subprocess
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT); sys.path.insert(0,os.path.expanduser("~/NeuroWeaver"))
from neuroweaver.backend import LlamaServerBackend
from synthmind.mindmap import MindMap
from synthmind.fleet import RoleFleet
from synthmind.fleet_scheduler import ActivePool, FleetScheduler
from synthmind.bundler import ConflictBundler

PROBLEM=("A multirotor drone vibrates at hover throttle, blurring the camera feed. "
         "Diagnose the cause and propose a fix via cross-domain analogy.")
N=int(sys.argv[1]) if len(sys.argv)>1 else 24
def be(p): return LlamaServerBackend(f"http://127.0.0.1:{p}",timeout=600,
    extra_body={"chat_template_kwargs":{"enable_thinking":False}})
PLOG=os.path.expanduser("~/power-monitor.log")
stop=False; T0=0
def monitor():
    f=open(PLOG,"a",buffering=1)
    f.write(f"# native-map run start {time.strftime('%H:%M:%S')} N={N}\n")
    while not stop:
        try:
            g=subprocess.run(["nvidia-smi","--query-gpu=index,utilization.gpu,power.draw,temperature.gpu",
                              "--format=csv,noheader,nounits"],capture_output=True,text=True,timeout=5).stdout.strip().replace("\n"," | ")
            f.write(f"{time.strftime('%H:%M:%S')} load={open('/proc/loadavg').read().split()[0]} {g}\n"); f.flush()
        except Exception: pass
        time.sleep(2)
    f.write(f"# run end {time.strftime('%H:%M:%S')}\n"); f.close()
async def main():
    global T0,stop
    ide=be(8080); sim=be(8081)
    mm=MindMap()
    for i in range(N): mm.add(f"drone hover vibration — angle {i}")
    pool=ActivePool({"ideation":16,"simulation":8})
    sched=FleetScheduler(mm,RoleFleet(ide,sim),pool,PROBLEM,arousal=1.0,
                         max_reframes=1,seed=100,temperature=0.85)
    print(f"NATIVE MAP (safe 2-GPU): {N} threads | budget={sched.budget} | ideation=16 GPU0 simulation=8 GPU1 | bundling ON",flush=True)
    T0=time.monotonic(); mon=threading.Thread(target=monitor,daemon=True); mon.start()
    while sched.ticks<300:
        tt=time.monotonic(); n=await sched.tick(); dt=time.monotonic()-tt
        if n==0: break
        print(f"  tick {sched.ticks}: {n} concurrent, {dt:.1f}s | resolved={len(mm.by_status('resolved'))} pruned={len(mm.by_status('pruned'))}",flush=True)
    # settle: let the sim server drain any slot from the last tick before the judge calls
    await asyncio.sleep(3)
    bids = []
    try:
        bids = await ConflictBundler(sim).bundle_conflicts(mm, PROBLEM)
    except Exception as e:
        print(f"WARN bundling failed ({type(e).__name__}: {e}) — map saved without conflict edges", flush=True)
    wall=time.monotonic()-T0; stop=True; mon.join(timeout=5)
    s=sched.summary(); tok=sum(t.tokens_spent for t in mm._threads.values())
    d=mm.to_dict()
    print(f"FINAL ticks={s['ticks']} resolved={len(s['resolved'])} pruned={len(s['pruned'])} bundled={len(s['bundled'])} conflict-bundles={len(bids)} edges={len(d['edges'])} tok={tok} wall={wall:.1f}s",flush=True)
    # EXPORT + RENDER FIRST — never let a bundling failure lose the fleet result
    mm.export_json(os.path.join(ROOT,"results/native-map.json"))
    tmpl=open(os.path.join(ROOT,"display/mindmap.html")).read()
    open(os.path.expanduser("~/mindmap.html"),"w").write(tmpl.replace("__MINDMAP_JSON__",json.dumps(d).replace("</","<\\/")))
    json.dump({"n":N,"wall":wall,"tok":tok,"summary":s,"edges":len(d['edges']),"conflict_bundles":len(bids)},
              open(os.path.join(ROOT,"results/native-map-summary.json"),"w"),indent=2)
    print("Rendered ~/mindmap.html (refresh the display)",flush=True)
asyncio.run(main())
