"""The VERDICT vocabulary, in exactly one place.

Three separate defects came from this string living in more than one file: the
grader, the probe readers and the refusal counter each parsed `VERDICT:` their
own way, so changing one silently changed what another one measured. Keep the
regex here and import it.
"""
import re

# The worker's vocabulary. The auditor's is separate on purpose - see
# synthmind/auditor.py - and must never be matched by this pattern.
WORKER = ("viable", "flawed", "unsound", "uncertain")

# Verdicts that decline to accept the design.
REFUSING = ("flawed", "unsound")

_RE = re.compile(r"VERDICT:\s*(%s)" % "|".join(WORKER), re.I)


def last_verdict(content):
    """The LAST verdict tag. Models routinely restate an earlier one."""
    m = _RE.findall(content or "")
    return m[-1].lower() if m else None
