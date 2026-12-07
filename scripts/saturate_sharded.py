#!/usr/bin/env python3
"""SHARDED saturation — simulation spread across GPU1/2/3 via BackendPool.
Fixes the single-GPU bottleneck: Granite ideation GPU0 (32 slots), 9B
simulation round-robin GPU1+GPU2+GPU3 (12 each = 36 slots). All 4 cards work.
64 resident threads, budget 68. Instruments GPU util to confirm saturation."""
import asyncio, os, sys, json, time, threading, subprocess
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT); sys.path.insert(0,os.path.expanduser("~/NeuroWeaver"))
from neuroweaver.backend import LlamaServerBackend
from synthmind.mindmap import MindMap
from synthmind.fleet import RoleFleet, BackendPool
from synthmind.fleet_scheduler import ActivePool, FleetScheduler

PROBLEM=("A multirotor drone vibrates at hover throttle, blurring the camera feed. "
         "Diagnose the cause and propose a fix via cross-domain analogy.")
N=int(sys.argv[1]) if len(sys.argv)>1 else 64
def be(p): return LlamaServerBackend(f"http://127.0.0.1:{p}",timeout=600,
    extra_body={"chat_template_kwargs":{"enable_thinking":False}})
samples=[]; stop=False; T0=0
def monitor():
    while not stop:
        try:
            g=subprocess.run(["nvidia-smi","--query-gpu=index,utilization.gpu,memory.used",
                              "--format=csv,noheader,nounits"],capture_output=True,text=True,timeout=5).stdout.strip()
            samples.append({"t":round(time.monotonic()-T0,1),"gpu":g,"load":open("/proc/loadavg").read().split()[0]})
        except Exception: pass
        time.sleep(4)
async def main():
    global T0,stop
    ide=be(8080)
    sim=BackendPool([be(8081),be(8082),be(8083)])   # 9B sharded across 3 GPUs
    mm=MindMap()
    for i in range(N): mm.add(f"drone hover vibration — angle {i}")
    pool=ActivePool({"ideation":32,"simulation":36})
    sched=FleetScheduler(mm,RoleFleet(ide,sim),pool,PROBLEM,arousal=1.0,
                         max_reframes=1,seed=100,temperature=0.85)
    print(f"SHARDED SATURATION: {N} threads | budget={sched.budget} | ideation=32 (GPU0) simulation=36 (GPU1/2/3 round-robin)",flush=True)
    T0=time.monotonic(); mon=threading.Thread(target=monitor,daemon=True); mon.start()
    ticks=[]
    while sched.ticks<400:
        tt=time.monotonic(); n=await sched.tick(); dt=time.monotonic()-tt
        if n==0: break
        ticks.append({"tick":sched.ticks,"promoted":n,"wall":round(dt,1)})
        print(f"  tick {sched.ticks}: {n} concurrent, {dt:.1f}s | resolved={len(mm.by_status('resolved'))} pruned={len(mm.by_status('pruned'))}",flush=True)
    wall=time.monotonic()-T0; stop=True; mon.join(timeout=6)
    s=sched.summary(); tok=sum(t.tokens_spent for t in mm._threads.values())
    print(f"\nFINAL ticks={s['ticks']} resolved={len(s['resolved'])} pruned={len(s['pruned'])} total_tokens={tok} wall={wall:.1f}s aggregate={tok/wall:.1f} tok/s",flush=True)
    peak={i:0 for i in range(4)}; avg={i:[] for i in range(4)}
    for smp in samples:
        for line in smp["gpu"].splitlines():
            p=[x.strip() for x in line.split(",")]
            if len(p)==3:
                i=int(p[0]); peak[i]=max(peak[i],int(p[1])); avg[i].append(int(p[1]))
    print("GPU peak util %:",peak,flush=True)
    print("GPU avg util %:",{i:round(sum(avg[i])/len(avg[i]),1) if avg[i] else 0 for i in avg},flush=True)
    print("CPU load peak:",max(float(x["load"]) for x in samples) if samples else "n/a",flush=True)
    mm.export_json(os.path.join(ROOT,"results/saturate-sharded-mindmap.json"))
    json.dump({"n_threads":N,"wall":wall,"total_tokens":tok,"aggregate_toks":tok/wall,"summary":s,
               "ticks":ticks,"gpu_peak":peak,"gpu_avg":{i:round(sum(avg[i])/len(avg[i]),1) if avg[i] else 0 for i in avg},
               "cpu_peak":max(float(x["load"]) for x in samples) if samples else None,"samples":samples},
              open(os.path.join(ROOT,"results/saturate-sharded.json"),"w"),indent=2)
    print("Evidence: results/saturate-sharded.json",flush=True)
asyncio.run(main())
