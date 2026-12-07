#!/usr/bin/env python3
"""Per-question scoreboard for a battery run.

A battery run assigns each neuron its own question (round-robin), so the map
holds every domain at once and this groups the result by question. One number
per question — resolve rate — is what makes an architectural claim testable
across a spread instead of on a single prompt.
"""
import collections
import json
import sys


def scoreboard(path):
    d = json.load(open(path))
    by = collections.OrderedDict()
    for t in d["threads"]:
        pid = t.get("meta", {}).get("problem_id") or "?"
        b = by.setdefault(pid, {"n": 0, "resolved": 0, "pruned": 0,
                                "tok": 0, "gate": 0, "audit": 0})
        b["n"] += 1
        if t["status"] in ("resolved", "pruned"):
            b[t["status"]] += 1
        b["tok"] += t["tokens"]
        b["gate"] += 1 if t.get("meta", {}).get("gate") else 0
        b["audit"] += 1 if t.get("meta", {}).get("audit") else 0
    return by


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "results/battery.json"
    by = scoreboard(path)
    print(f"{'question':26} {'n':>3} {'res':>4} {'pru':>4} {'rate':>6} "
          f"{'tok':>8} {'gate':>5} {'audit':>6}")
    tn = tr = tp = tt = tg = ta = 0
    for pid, b in by.items():
        rate = b["resolved"] / b["n"] * 100 if b["n"] else 0.0
        print(f"{pid:26} {b['n']:>3} {b['resolved']:>4} {b['pruned']:>4} "
              f"{rate:>5.0f}% {b['tok']:>8} {b['gate']:>5} {b['audit']:>6}")
        tn += b["n"]; tr += b["resolved"]; tp += b["pruned"]
        tt += b["tok"]; tg += b["gate"]; ta += b["audit"]
    rate = tr / tn * 100 if tn else 0.0
    print(f"{'TOTAL':26} {tn:>3} {tr:>4} {tp:>4} {rate:>5.0f}% "
          f"{tt:>8} {tg:>5} {ta:>6}")


if __name__ == "__main__":
    main()
