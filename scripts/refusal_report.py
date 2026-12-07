#!/usr/bin/env python3
"""Refusal accounting across result files.

    scripts/refusal_report.py results/*.json

Per run and per simulation model: how often the worker declined, and how often
the auditor overturned that decline. Read it BETWEEN runs when choosing a
model; a high overturn rate means the model declines work it could have done.

Only `flawed` refusals enter the denominator - `unsound` is terminal under M8
and never reaches an auditor. Older result files predate model recording in the
manifest, so they are attributed '(unrecorded)' rather than guessed at.
"""
import glob
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, _ROOT)

from synthmind.refusals import counts


def _model(d):
    m = (d.get("manifest") or {}).get("models") or {}
    return m.get("simulation") or "(unrecorded)"


def main(argv):
    paths = argv[1:] or sorted(glob.glob(os.path.join(_ROOT, "results/*.json")))
    if not paths:
        print("no result files")
        return 1
    agg = {}
    print(f"{'run':<26}{'sim model':<34}{'n':>4}{'gate':>7}"
          f"{'overturn':>9}{'rate':>7}")
    for p in paths:
        try:
            d = json.load(open(p))
        except (OSError, json.JSONDecodeError) as e:
            print(f"{os.path.basename(p):<26} unreadable ({e})")
            continue
        if "threads" not in d:
            print(f"{os.path.basename(p):<26} skipped (no threads array)")
            continue
        c = counts(d["threads"])
        model = _model(d)
        a = agg.setdefault(model, {"runs": 0, "gate": 0, "flawed": 0,
                                   "unsound": 0, "overturned": 0})
        a["runs"] += 1
        a["gate"] += c["audited"]
        a["flawed"] += c["flawed"]
        a["unsound"] += c["unsound"]
        a["overturned"] += c["overturned"]
        rate = f"{c['rate']:.0%}" if c["rate"] is not None else "-"
        print(f"{os.path.basename(p)[:-5]:<26}{model:<34}{c['threads']:>4}"
              f"{c['audited']:>7}{c['overturned']:>9}{rate:>7}")
    print()
    print(f"{'sim model':<34}{'runs':>5}{'gate':>7}{'overturn':>9}{'rate':>7}")
    for model, a in sorted(agg.items()):
        rate = (f"{a['overturned'] / a['gate']:.0%}" if a["gate"] else "-")
        print(f"{model:<34}{a['runs']:>5}{a['gate']:>7}"
              f"{a['overturned']:>9}{rate:>7}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
