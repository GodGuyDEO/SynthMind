"""M7 (a) — deterministic gate: ground a thread's claims in code, not in
another model's opinion. The self-optimization pass's dominant proposal
(6 of 15 threads) was to replace subjective LLM auditing with external,
deterministic verification.

These checks execute. They do not ask a model whether the reasoning sounds
plausible — they extract stated quantities and test them against known
constants, stated relations, and themselves.

First live run fired 11 times and most hits were FALSE POSITIVES: the same
diameter stated in mm and m read as a contradiction, air density (1.225)
captured by a nearby 'thrust' keyword, 500 g read as 500 kg. So quantity
extraction now REQUIRES a unit and normalizes it — a bare number next to a
keyword is not evidence.
"""
import re

# name -> (expected value, tolerance, unit)
CONSTANTS = {
    "gravity": (9.81, 0.5, "m/s^2"),
    "speed of sound": (343.0, 25.0, "m/s"),
    "water density": (1000.0, 100.0, "kg/m^3"),
    "pi": (3.14159, 0.01, ""),
}

# quantity keyword -> (plausible envelope in canonical unit, unit factors)
QUANTITIES = {
    "drone mass": ((0.1, 100.0), {"mg": 1e-6, "g": 1e-3, "kg": 1.0}),
    "rotor diameter": ((0.02, 2.0),
                       {"mm": 1e-3, "cm": 1e-2, "m": 1.0,
                        "in": 0.0254, "inch": 0.0254, "inches": 0.0254}),
    "battery voltage": ((3.0, 50.0), {"v": 1.0, "kv": 1e3}),
    "propeller rpm": ((1000.0, 50000.0), {"rpm": 1.0}),
    "thrust": ((0.5, 2000.0), {"n": 1.0, "kn": 1e3}),
}

_NUM = r"([0-9]+(?:\.[0-9]+)?)"


def _stated(text, pattern):
    return [(float(m.group(1)), m.group(0))
            for m in re.finditer(pattern, text, re.IGNORECASE)]


def _quantities(text, key):
    """(value in canonical unit, matched text) for `key` stated WITH a unit.
    Requiring the unit is what keeps a neighbouring number from being
    misattributed to this quantity."""
    factors = QUANTITIES[key][1]
    pat = rf"\b{key}\b\s*(?:is|of|=|:|about|approximately|~)?\s*{_NUM}\s*([A-Za-z]+)"
    out = []
    for m in re.finditer(pat, text, re.IGNORECASE):
        unit = m.group(2).lower()
        if unit in factors:
            out.append((float(m.group(1)) * factors[unit], m.group(0)))
    return out


def check_constants(text):
    """A named constant stated with a value far from the known one."""
    out = []
    pats = {
        "gravity": rf"\b(?:gravity|\bg)\b\s*(?:=|:|is|of)?\s*{_NUM}",
        "speed of sound": rf"(?:speed of sound)\s*(?:=|:|is|of)?\s*{_NUM}",
        "water density": rf"(?:water density)\s*(?:=|:|is|of)?\s*{_NUM}",
        "pi": rf"\bpi\b\s*(?:=|:|is|of)?\s*{_NUM}",
    }
    for name, pat in pats.items():
        exp, tol, unit = CONSTANTS[name]
        for val, raw in _stated(text, pat):
            if abs(val - exp) > tol:
                out.append({"check": "constant", "quantity": name,
                            "stated": val, "expected": exp,
                            "unit": unit, "excerpt": raw})
    return out


def check_frequency_period(text):
    """f and T stated together must satisfy f*T ~= 1."""
    f = _stated(text, rf"\b(?:f|frequency)\b\s*(?:=|:|is)?\s*{_NUM}\s*Hz")
    t = _stated(text, rf"\b(?:T|period)\b\s*(?:=|:|is)?\s*{_NUM}\s*s\b")
    out = []
    if f and t:
        prod = f[0][0] * t[0][0]
        if abs(prod - 1.0) > 0.05:
            out.append({"check": "relation", "quantity": "f*T",
                        "stated": prod, "expected": 1.0,
                        "excerpt": f"{f[0][1]} ; {t[0][1]}"})
    return out


def check_contradiction(text):
    """The same quantity stated twice with materially different values
    (after unit normalization)."""
    out = []
    for key in QUANTITIES:
        vals = _quantities(text, key)
        if len(vals) >= 2:
            v0 = vals[0][0]
            for v, raw in vals[1:]:
                if v0 > 0 and (max(v, v0) / min(v, v0)) >= 5:
                    out.append({"check": "contradiction", "quantity": key,
                                "stated": [round(v0, 4), round(v, 4)],
                                "excerpt": f"{vals[0][1]} vs {raw}"})
                    break
    return out


def check_magnitudes(text):
    """A stated quantity outside its plausible engineering envelope."""
    out = []
    for key, ((lo, hi), _f) in QUANTITIES.items():
        for val, raw in _quantities(text, key):
            if not (lo <= val <= hi):
                out.append({"check": "magnitude", "quantity": key,
                            "stated": round(val, 4), "envelope": [lo, hi],
                            "excerpt": raw})
    return out


CHECKS = (check_constants, check_frequency_period,
          check_contradiction, check_magnitudes)


def findings(text):
    """Every deterministic violation found in a thread's text."""
    out = []
    for fn in CHECKS:
        out.extend(fn(text))
    return out


def verdict(texts):
    """Deterministic pass/fail over a thread's accumulated text."""
    joined = "\n".join(t for t in texts if t)
    f = findings(joined)
    return {"ok": not f, "findings": f}
