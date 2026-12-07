#!/usr/bin/env python3
"""E2 — the FIRST REAL THOUGHT through SynthMind's logic chain.

A real model (Qwen3.5-9B) makes the intellectual content decisions at each
phase; deterministic code makes the resource decisions (budget, transition).
This is the moment the skeleton thinks. Evidence -> results/e2-first-thought.*
"""
import asyncio, json, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.expanduser("~/NeuroWeaver"))
from neuroweaver.backend import LlamaServerBackend
from synthmind.mindmap import MindMap
from synthmind.lifecycle import run_lifecycle

PROBLEM = ("A single-cylinder lawnmower engine vibrates heavily at idle. "
           "Diagnose the cause and propose a fix using cross-domain analogy "
           "(e.g. lawnmower engine <-> car engine).")
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080

async def main():
    be = LlamaServerBackend(f"http://127.0.0.1:{PORT}", timeout=300,
                            extra_body={"chat_template_kwargs": {"enable_thinking": False}})
    mm = MindMap()
    tid = mm.add("lawnmower idle vibration — diagnose via analogy")
    t0 = time.monotonic()
    r = await run_lifecycle(mm, tid, be, PROBLEM, max_reframes=1, seed=42, temperature=0.7)
    wall = time.monotonic() - t0

    print("=" * 70)
    print("E2 — FIRST REAL THOUGHT (Qwen3.5-9B, GPU0)")
    print("=" * 70)
    print(f"PROBLEM: {PROBLEM}\n")
    for step in r["trace"]:
        print(f"--- PHASE {step['phase']} | tokens={step['tokens']} | tag={step['tag']!r}")
        print(step["text"])
        print()
    print("=" * 70)
    print(f"FINAL: phase={r['final_phase']} status={r['status']} "
          f"reframes={r['reframes']} stall={r['stall_count']} "
          f"total_tokens={r['tokens']} wall={wall:.1f}s")
    print(f"MENTAL MAP: resolved={[t.tid for t in mm.by_status('resolved')]} "
          f"pruned={[t.tid for t in mm.by_status('pruned')]}")

    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results/e2-first-thought.jsonl"), "w") as f:
        f.write(json.dumps({"problem": PROBLEM, "model": "Qwen3.5-9B-Q4_K_M",
                            "wall": wall, **{k: v for k, v in r.items() if k != "trace"}}) + "\n")
        for step in r["trace"]:
            f.write(json.dumps(step) + "\n")
    with open(os.path.join(ROOT, "results/e2-first-thought.md"), "w") as f:
        f.write(f"# E2 — First Real Thought (Qwen3.5-9B, GPU0)\n\n")
        f.write(f"**Problem:** {PROBLEM}\n\n")
        f.write(f"**Result:** {r['final_phase']} / {r['status']} | "
                f"reframes={r['reframes']} | tokens={r['tokens']} | wall={wall:.1f}s\n\n")
        for step in r["trace"]:
            f.write(f"## {step['phase']} (tokens={step['tokens']}, tag={step['tag']!r})\n\n")
            f.write(step["text"] + "\n\n")
    print("\nEvidence saved: results/e2-first-thought.{jsonl,md}")

asyncio.run(main())
