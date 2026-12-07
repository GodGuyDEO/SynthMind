#!/usr/bin/env python3
"""Offline conflict-bundling, CONCURRENT: rebuild the MindMap from
results/native-map.json, judge all resolved pairs in parallel (semaphore-bounded),
apply bundles, re-export + re-render ~/mindmap.html WITH edges. No fleet re-run."""
import asyncio, os, sys, json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT); sys.path.insert(0,os.path.expanduser("~/NeuroWeaver"))
from neuroweaver.backend import LlamaServerBackend
from synthmind.mindmap import MindMap
from synthmind.bundler import ConflictBundler
PROBLEM=("A multirotor drone vibrates at hover throttle, blurring the camera feed. "
         "Diagnose the cause and propose a fix via cross-domain analogy.")
def be(p): return LlamaServerBackend(f"http://127.0.0.1:{p}",timeout=600,
    extra_body={"chat_template_kwargs":{"enable_thinking":False}})
async def main():
    d=json.load(open(os.path.join(ROOT,"results/native-map.json")))
    mm=MindMap()
    for t in d["threads"]:
        tid=mm.add(t["seed"]); th=mm.get(tid)
        th.phase=t["phase"]; th.status=t["status"]; th.content=t.get("content") or ""
        th.meta=t.get("meta") or {}; th.tokens_spent=t.get("tokens",0); th.stall_count=t.get("stall",0)
    res=mm.by_status("resolved")
    print(f"rebuilt {len(mm._threads)} threads, {len(res)} resolved",flush=True)
    bundler=ConflictBundler(be(8081))
    sem=asyncio.Semaphore(4); errors=0
    async def check(a,b):
        nonlocal errors
        async with sem:
            try: return a,b,await bundler.conflicts(a,b,PROBLEM)
            except Exception as e:
                errors+=1; return a,b,None
    pairs=[(res[i],res[j]) for i in range(len(res)) for j in range(i+1,len(res))]
    results=await asyncio.gather(*[check(a,b) for a,b in pairs])
    bids=[]
    for a,b,conf in results:
        if conf and a.status=="resolved" and b.status=="resolved":
            bids.append(mm.bundle(a.tid,b.tid,reason="conflicting resolved concepts"))
    d2=mm.to_dict()
    print(f"pairs={len(pairs)} conflict-bundles={len(bids)} errors={errors} edges={len(d2['edges'])}",flush=True)
    mm.export_json(os.path.join(ROOT,"results/native-map.json"))
    tmpl=open(os.path.join(ROOT,"display/mindmap.html")).read()
    open(os.path.expanduser("~/mindmap.html"),"w").write(tmpl.replace("__MINDMAP_JSON__",json.dumps(d2).replace("</","<\\/")))
    print("Rendered ~/mindmap.html with edges",flush=True)
asyncio.run(main())
