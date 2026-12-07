#!/usr/bin/env python3
"""Probe this host and print the three scaling plans.
Usage: probe_system.py [save-path] [--bench model:device ...]
'--bench granite:cpu 9b:cpu' times a short generation against a running
llama-server on :9080/:9081 (it never launches servers itself)."""
import argparse, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from synthmind.scaling import Mode, plan, probe_system

ap = argparse.ArgumentParser()
ap.add_argument("save", nargs="?", default=os.path.join(ROOT, "results/system-profile.json"))
ap.add_argument("--bench", nargs="*", default=[],
                help="model:device pairs to time (device cpu->:9080, else :9081)")
a = ap.parse_args()

bench = []
for spec in a.bench:
    label, _, dev = spec.partition(":")
    bench.append((label, dev or "cpu"))

p = probe_system(bench_backends=bench)
p.save(a.save)
d = p.to_dict()
print(f"HOST {d['host']} | {d['cpu_model']} | {d['cpu_threads']} threads | "
      f"{d['ram_gb']} GB | load {d['load1']} | pkg {d['package_temp_c']}°C")
for g in d["gpus"]:
    print(f"  GPU{g['index']} {g['name']} | {g['mem_mib']} MiB | util {g['util']}% "
          f"| {g['power_w']} W | {g['temp_c']}°C")
for b in d["backends"]:
    print(f"  BENCH {b['model']}@{b['device']}: {b['tok_s']} tok/s ({b['prompt_ms']} ms)")
for n in d["notes"]:
    print(f"  note: {n}")
print(f"profile saved -> {a.save}")
for m in (Mode.ECO, Mode.DYNAMIC, Mode.LEGION):
    pl = plan(p, m)
    print(f"\n[{m.value.upper()}] neurons={pl.n_threads} "
          f"ideation={pl.ideation_slots}/{pl.ideation_threads}t "
          f"simulation={pl.simulation_slots}/{pl.simulation_threads}t "
          f"device={pl.device} cap={pl.power_cap_w} model={pl.model_pref}")
    for n in pl.notes:
        print(f"    {n}")
