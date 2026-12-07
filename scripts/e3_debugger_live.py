#!/usr/bin/env python3
"""E3 — bias-paired meta-debugger on real silicon (chassis-main).
Harsh arm: Qwen3.5-4B (T400:8082, catches flaws + hallucinates errors).
Lenient arm: Granite-4.0-h-tiny (GPU0:8080, misses flaws + never false-alarms).
Decision rule: lenient 'flawed' -> trustworthy prune; harsh-only -> reframe."""
import asyncio, os, sys, json, time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT); sys.path.insert(0,os.path.expanduser("~/NeuroWeaver"))
from neuroweaver.backend import LlamaServerBackend
from synthmind.mindmap import MindMap
from synthmind.debugger import DebuggerPool, detect_stall, STALL_THRESHOLD

def be(port): return LlamaServerBackend(f"http://127.0.0.1:{port}",timeout=180,
    extra_body={"chat_template_kwargs":{"enable_thinking":False}})

CASES = [
  ("genuine_flaw", "The drone vibration is fixed by adding a heavy flywheel to the camera "
   "mount; the extra mass absorbs all vibration regardless of source frequency."),
  ("ambiguous", "The vibration might be propeller imbalance or maybe ESC timing or possibly "
   "frame resonance; hard to say which without more info, could be any of them."),
]
async def main():
    pool=DebuggerPool(be(8082), be(8080))  # harsh=4B, lenient=Granite
    out=[]
    for name,content in CASES:
        mm=MindMap(); tid=mm.add(name); t=mm.get(tid); t.content=content
        t.stall_count=STALL_THRESHOLD
        t0=time.monotonic()
        rev=await pool.review(t,"drone hover vibration diagnosis")
        rf=await pool.reframe(t,"drone hover vibration diagnosis") if rev["decision"]=="reframe" else ""
        wall=time.monotonic()-t0
        print(f"\n=== {name} (stall={detect_stall(t)}) ===")
        print(f"  harsh(4B)={rev['harsh']} lenient(Granite)={rev['lenient']} -> DECISION={rev['decision']}")
        if rf: print(f"  REFRAME: {rf}")
        print(f"  wall={wall:.1f}s")
        out.append({"case":name,"content":content,**rev,"reframe":rf,"wall":wall})
    json.dump(out,open(os.path.join(ROOT,"results/e3-debugger-live.json"),"w"),indent=2)
    print("\nEvidence: results/e3-debugger-live.json")
asyncio.run(main())
