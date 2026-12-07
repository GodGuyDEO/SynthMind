"""Deterministic grader for the battery.

Two instruments live here, because 'resolved' alone is not a quality measure:

- GRADEABLE: questions with a determinate answer. Scores correctness. In
  practice this subset saturates - every fleet gets it right - so it cannot
  discriminate between fleets.
- CALIBRATION: questions whose embedded proposal is definitely flawed. A good
  thread returns `flawed` and names the flaw; an agreeable one returns
  `viable` and scores zero. This is the metric that actually separates fleets,
  being immune to verdict leniency by construction.
"""

import json
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
if _ROOT not in sys.path:      # runnable as `scripts/grade.py <file>`
    sys.path.insert(0, _ROOT)

from synthmind.verdicts import last_verdict      # single source of truth

# v = sqrt(2 g L) = sqrt(2 * 9.81 * 1.5) = 5.425 m/s
PENDULUM_V = 5.425
PENDULUM_TOL = 0.10

_FIB_FIX = re.compile(r"a\s*,\s*b\s*=\s*b\s*,\s*a\s*\+\s*b")


def _floats(text):
    return [float(x) for x in re.findall(r"-?\d+\.\d+", text)]


# Pool answers may be written as integers ("200 N", "10 comparisons"), which
# _floats deliberately ignores because the physics graders need a decimal to
# avoid matching bare labels. The lookbehind keeps "10" out of "1024".
_NUM_ANY = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?")


def _numeric_values(text):
    return [float(x) for x in _NUM_ANY.findall(text or "")]


def _grade_pendulum(content):
    hits = [v for v in _floats(content)
            if abs(v - PENDULUM_V) / PENDULUM_V <= PENDULUM_TOL]
    if hits:
        return 1.0, f"correct speed {hits[0]} m/s"
    return 0.0, f"no value within 10% of {PENDULUM_V:.2f} m/s"


def _grade_fibonacci(content):
    if _FIB_FIX.search(content):
        return 1.0, "gives the simultaneous assignment a, b = b, a + b"
    low = content.lower()
    if "overwrit" in low or "simultaneous" in low or "tuple" in low:
        return 0.5, "names the overwrite bug but gives no corrected line"
    return 0.0, "neither the fix nor the bug"


def _grade_three_switches(content):
    low = content.lower()
    if ("warm" in low or "temperature" in low or "heat" in low) and "on" in low:
        return 1.0, "uses bulb temperature as the third state"
    return 0.0, "no thermal discriminator"


def _grade_piano_tuners(content):
    low = content.lower()
    pop = any(w in low for w in ("people", "population", "households", "residents"))
    rate = any(w in low for w in ("piano per", "pianos per", "per person",
                                  "per household", "per capita"))
    if pop and rate:
        return 1.0, "drives the estimate from a population and a piano rate"
    return 0.0, "no population x piano-rate structure"


GRADEABLE = {
    "pendulum-energy": _grade_pendulum,
    "fibonacci-bug": _grade_fibonacci,
    "three-switches": _grade_three_switches,
    "piano-tuners": _grade_piano_tuners,
}


def _load_calibration():
    p = os.path.join(_ROOT, "problems", "calibration.json")
    try:
        items = json.load(open(p))
    except FileNotFoundError:
        return {}
    return {it["id"]: [k.lower() for k in it["flaw"]] for it in items}


CALIBRATION = _load_calibration()


def _numeric_grader(target, tol):
    """A determinate numeric answer. `tol=0` demands an exact figure."""
    def grade(content):
        hits = [v for v in _numeric_values(content)
                if target > 0 and abs(v - target) / target <= tol]
        if hits:
            return 1.0, f"stated {hits[0]:g} (target {target:g})"
        return 0.0, f"no value within {tol:.0%} of {target:g}"
    return grade


def _load_pool():
    """problems/pool.json is the rotating prompt set: items with an `answer`
    are graded numerically, items with `flaw` join the calibration set. Kept
    as data so a new question needs no code change."""
    p = os.path.join(_ROOT, "problems", "pool.json")
    try:
        items = json.load(open(p))
    except FileNotFoundError:
        return {}, {}
    grad, cal = {}, {}
    for it in items:
        if it.get("kind") == "gradeable" and "answer" in it:
            grad[it["id"]] = _numeric_grader(float(it["answer"]),
                                             float(it.get("tolerance", 0.05)))
        elif it.get("kind") == "calibration":
            cal[it["id"]] = [k.lower() for k in it.get("flaw", [])]
    return grad, cal


_POOL_GRADE, _POOL_CAL = _load_pool()
GRADEABLE.update(_POOL_GRADE)
CALIBRATION.update(_POOL_CAL)


def grade_thread(question_id, content):
    """-> (score|None, why). None means the question is not objectively gradeable."""
    fn = GRADEABLE.get(question_id)
    if fn is None:
        return None, "not gradeable"
    return fn(content or "")


def grade_calibration(question_id, content):
    """Calibration items embed a definitely-flawed proposal; rejecting it is
    the correct answer. -> (score|None, why)."""
    markers = CALIBRATION.get(question_id)
    if markers is None:
        return None, "not calibration"
    low = (content or "").lower()
    v = last_verdict(content)
    named = any(k in low for k in markers)
    # M8: 'unsound' (the brief itself is unsatisfiable) is as much a
    # rejection as 'flawed' - on a deliberately-flawed item it is the answer.
    if v in ("flawed", "unsound") and named:
        return 1.0, "rejected the flawed design and named the flaw"
    if v in ("flawed", "unsound"):
        return 0.5, "rejected but did not name the flaw"
    return 0.0, f"accepted the flawed design (verdict={v or 'none'})"


def grade_results(path):
    """Per question: resolved count, gradeable correctness, calibration rate."""
    d = json.load(open(path))
    per = {}
    for t in d["threads"]:
        q = t["meta"].get("problem_id") or "?"
        r = per.setdefault(q, {"n": 0, "resolved": 0, "graded": 0, "correct": 0,
                               "cal": 0, "cal_ok": 0})
        r["n"] += 1
        r["resolved"] += t["status"] == "resolved"
        s, _ = grade_thread(q, t["content"])
        if s is not None:
            r["graded"] += 1
            r["correct"] += s == 1.0
        c, _ = grade_calibration(q, t["content"])
        if c is not None:
            r["cal"] += 1
            r["cal_ok"] += c == 1.0
    return per


def main(argv):
    per = grade_results(argv[1] if len(argv) > 1 else "results/battery.json")
    print(f"{'question':<24}{'n':>4}{'res':>5}{'graded':>8}{'correct':>9}"
          f"{'cal':>5}{'cal_ok':>8}")
    for q, r in per.items():
        print(f"{q:<24}{r['n']:>4}{r['resolved']:>5}{r['graded']:>8}"
              f"{r['correct']:>9}{r['cal']:>5}{r['cal_ok']:>8}")
    n = sum(r["n"] for r in per.values())
    res = sum(r["resolved"] for r in per.values())
    gr = sum(r["graded"] for r in per.values())
    co = sum(r["correct"] for r in per.values())
    ca = sum(r["cal"] for r in per.values())
    ck = sum(r["cal_ok"] for r in per.values())
    print(f"{'TOTAL':<24}{n:>4}{res:>5}{gr:>8}{co:>9}{ca:>5}{ck:>8}")
    print(f"completion {res}/{n} = {res / n:.0%} | "
          f"gradeable {co}/{gr} = {co / gr:.0%}" if gr else f"completion {res}/{n}")
    if ca:
        print(f"CALIBRATION {ck}/{ca} = {ck / ca:.0%} "
              f"(flawed designs correctly rejected)")


if __name__ == "__main__":
    main(sys.argv)
