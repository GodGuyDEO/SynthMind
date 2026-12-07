#!/usr/bin/env python3
"""SATURATION experiment — SynthMind fleet across all 4 TITAN X Pascal cards.
64 resident threads braided through 44 active KV slots (Granite ideation 32 +
9B simulation 12), bias-paired debugger live (4B harsh GPU2 + Granite lenient
GPU3), auto-conflict-bundling. Instruments GPU util/mem + CPU load + per-tick
throughput to find where the weak Ivy Bridge CPU / FP32 Pascal path bends."""
import asyncio, os, sys, json, time, threading, subprocess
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
N=int(sys.argv[1]) if len(sys.argv)>1 else 64
def be(p): return LlamaServerBackend(f"http://127.0.0.1:{p}",timeout=600,
    extra_body={"chat_template_kwargs":{"enable_thinking":False}})

# GPU/CPU monitor thread
samples=[]; stop=False
def monitor():
    while not stop:
        try:
            g=subprocess.run(["nvidia-smi","--query-gpu=index,utilization.gpu,memory.used",
                              "--format=csv,noheader,nounits"],capture_output=True,text=True,timeout=5).stdout.strip()
            la=open("/proc/loadavg").read().split()[0]
            samples.append({"t":round(time.monotonic()-T0,1),"gpu":g,"load":la})
        except Exception: pass
        time.sleep(4)

async def main():
    global T0,stop
    ide=be(8080); sim=be(8081); harsh=be(8082); lenient=be(8083)
    dbg=DebuggerPool(harsh,lenient)
    mm=MindMap()
    for i in range(N): mm.add(f"drone hover vibration — angle {i}")
    pool=ActivePool({"ideation":32,"simulation":12})
    sched=FleetScheduler(mm,RoleFleet(ide,sim),pool,PROBLEM,arousal=1.0,
                         max_reframes=1,seed=100,temperature=0.85,debugger=dbg)
    print(f"SATURATION: {N} resident threads | budget={sched.budget} | caps ideation=32 simulation=12 | 4 GPUs | debugger live",flush=True)
    T0=time.monotonic()
    mon=threading.Thread(target=monitor,daemon=True); mon.start()
    ticks=[]
    while sched.ticks<400:
        tt=time.monotonic(); n=await sched.tick(); dt=time.monotonic()-tt
        if n==0: break
        tok=sum(t.tokens_spent for t in mm._threads.values())
        ticks.append({"tick":sched.ticks,"promoted":n,"wall":round(dt,1),
                      "resolved":len(mm.by_status("resolved")),"pruned":len(mm.by_status("pruned"))})
        print(f"  tick {sched.ticks}: {n} concurrent, {dt:.1f}s | resolved={len(mm.by_status('resolved'))} pruned={len(mm.by_status('pruned'))}",flush=True)
    bids=await ConflictBundler(sim).bundle_conflicts(mm,PROBLEM)
    wall=time.monotonic()-T0; stop=True; mon.join(timeout=6)
    s=sched.summary(); tok=sum(t.tokens_spent for t in mm._threads.values())
    reframed=sum(1 for t in mm._threads.values() if t.meta.get("reframe"))
    print(f"\nFINAL ticks={s['ticks']} resolved={len(s['resolved'])} pruned={len(s['pruned'])} bundled={len(s['bundled'])} conflict-bundles={len(bids)} debugger-reframes={reframed}",flush=True)
    print(f"total_tokens={tok} wall={wall:.1f}s aggregate={tok/wall:.1f} tok/s",flush=True)
    # GPU utilization summary
    peak={i:0 for i in range(4)}; avg={i:[] for i in range(4)}
    for smp in samples:
        for line in smp["gpu"].splitlines():
            p=[x.strip() for x in line.split(",")]
            if len(p)==3:
                i=int(p[0]); peak[i]=max(peak[i],int(p[1])); avg[i].append(int(p[1]))
    print("GPU peak util %:",{i:peak[i] for i in peak},flush=True)
    print("GPU avg util %:",{i:round(sum(avg[i])/len(avg[i]),1) if avg[i] else 0 for i in avg},flush=True)
    print("CPU load peak:",max(float(x["load"]) for x in samples) if samples else "n/a",flush=True)
    mm.export_json(os.path.join(ROOT,"results/saturate-mindmap.json"))
    json.dump({"n_threads":N,"wall":wall,"total_tokens":tok,"aggregate_toks":tok/wall,
               "summary":s,"ticks":ticks,"conflict_bundles":len(bids),"debugger_reframes":reframed,
               "gpu_peak":peak,"gpu_avg":{i:round(sum(avg[i])/len(avg[i]),1) if avg[i] else 0 for i in avg},
               "samples":samples},
              open(os.path.join(ROOT,"results/saturate-chassis-pascal.json"),"w"),indent=2)
    print("Evidence: results/saturate-chassis-pascal.json + saturate-mindmap.json",flush=True)
asyncio.run(main())
