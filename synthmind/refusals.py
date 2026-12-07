"""Unjustified-refusal accounting.

A raw refusal count selects AGAINST critical evaluation: on the calibration
battery most refusals are correct, because the designs really are flawed. What
identifies a lazy worker is a refusal the auditor OVERTURNED - the model
declined, and a second opinion said the work was doable.

The denominator is the refusals that REACHED THE PRUNE GATE, i.e. the ones that
were audited. `unsound` is terminal under M8 and never reaches an auditor, so
it cannot be overturned and must not sit in the denominator. Note a rescued
thread may later finish as `unsound` or `viable`; what matters is that it
declined at the gate and was told the decline was wrong.

Use this BETWEEN runs as a selection signal. Never mid-run: punishing a worker
for refusing would penalise exactly the judgement the battery exists to measure.
"""
from synthmind.verdicts import last_verdict


def counts(threads):
    """Refusal accounting for a set of threads."""
    c = {"threads": 0, "skipped": 0, "audited": 0, "overturned": 0,
         "unsound": 0, "flawed": 0}
    for t in threads:
        if not isinstance(t, dict):
            # older/experimental exports have held non-thread arrays; a report
            # must say so rather than crash or silently drop them
            c["skipped"] += 1
            continue
        c["threads"] += 1
        v = last_verdict(t.get("content"))
        if v == "unsound":
            c["unsound"] += 1
        elif v == "flawed":
            c["flawed"] += 1
        a = (t.get("meta") or {}).get("audit")
        if not a:
            continue
        c["audited"] += 1
        if a.get("decision") == "rescue":
            c["overturned"] += 1
    c["rate"] = (round(c["overturned"] / c["audited"], 4)
                 if c["audited"] else None)
    return c
