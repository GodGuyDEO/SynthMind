"""Role-scoped phase prompts (OUTLINE §3/§4). Mini-prompt discipline:
the generator mini-prompt cured LFM3 rambling 0/3->15/15 (NeuroWeaver M3).
Each phase ends with a tagged FINAL line for deterministic extraction.
Models make intellectual decisions; tags let code read the result.
M2a E2 finding: 9B sometimes emits bare/inline/bold tags -> hardened
extractor (strip markdown, search anywhere, last occurrence wins) +
explicit final-line enforcement. SEED guided toward standard viable fixes
so the resolve path is reachable (exotic seeds were correctly pruned)."""
import os
import re

PHASE_SYSTEM = {
    "SEED": ("You are a divergent ideation thread. Generate ONE distinct idea "
             "or cross-domain analogy for the problem. Pull related knowledge, "
             "link broadly (e.g. lawnmower engine <-> car engine). Prefer the "
             "simplest STANDARD fix a technician would actually apply; you may "
             "note one exotic alternative but lead with the standard viable one. "
             "Be concise. The VERY LAST line must be exactly: IDEA: <one line>"),
    "WIREFRAME": ("You are a wireframe thread. Build a rudimentary model of the "
                  "idea: components, relationships, governing physical laws. "
                  "Abstract structure only, not full detail. Keep it under the "
                  "token budget. The VERY LAST line must be exactly: "
                  "MODEL: <one line summary>"),
    "SIMULATE": ("You are a simulation thread. Test the wireframe against known "
                 "physics, laws, and analogies. State every governing quantity "
                 "you rely on WITH its value and unit (e.g. 'rotor diameter "
                 "0.15 m', 'thrust 4.2 N', 'frequency 50 Hz') BEFORE you use it "
                 "-- the values are checked deterministically. Reason step by "
                 "step continuously; do not fragment. Does the idea hold in "
                 "real-world practice? The VERY LAST line must be exactly: "
                 "VERDICT: viable|flawed|unsound|uncertain then REASON: "
                 "<one line>. Use unsound ONLY when the BRIEF ITSELF cannot "
                 "be satisfied - name the law or quantity that makes it "
                 "impossible (e.g. 'violates the second law: heat cannot "
                 "flow from a 20 C box into 50 C air'). An unsound verdict "
                 "is a finished answer, not a failure. Do NOT use it because "
                 "your own wireframe is weak - that is flawed, and flawed "
                 "means rework."),
    "RESOLVE": ("You are a resolution thread. The simulation confirmed viability. "
                "Elaborate the mature concept with full detail. "
                "The VERY LAST line must be exactly: CONCEPT: <one line summary>"),
}
TAGS = {"SEED": "IDEA", "WIREFRAME": "MODEL", "SIMULATE": "VERDICT",
        "RESOLVE": "CONCEPT"}

# A/B only: opt-in fleet-level identity. The hypothesis is that a worker which
# knows it is one of many will report "this brief is impossible" as a finished
# contribution instead of treating itself as solely responsible for producing
# a concept. Kept behind an env var so both arms run the SAME code.
FLEET_IDENTITY = (
    " You are one of many workers in a larger mind. Other threads handle "
    "ideation and elaboration; you are responsible for this one judgment. "
    "Your output is read by other threads, so be terse. A correct rejection "
    "is a completed contribution."
)

# Arm C: isolate the one clause that appears to carry the speedup. No group
# narrative, no claim about rejection being a contribution.
TERSE_ONLY = " Your output is read by other threads, so be terse."

# Opt-in statement of what the fleet is SCORED on. Off by default so every
# measured battery keeps its exact prompt; a meta-task ("optimise this fleet")
# needs it, because left to infer the objective the workers cost-account the
# metric away - 8 of 24 called correct rejections 'waste'.
OBJECTIVE = "\n\nHOW THIS IS SCORED: {}\nDo not optimise anything that lowers "\
            "this score."


def stated_objective(explicit=None):
    """The objective text, or '' when unset. `explicit` wins over the env var
    so a caller (and the tests) can pin it."""
    o = explicit if explicit is not None else os.environ.get("SM_OBJECTIVE", "")
    return (o or "").strip()


def prompt_arm():
    """Identity is the default after the 50-neuron A/B (86% both arms,
    -39% tokens, unsound 22->25, wrong viable 6->4). 'control' opts out."""
    return os.environ.get("SM_PROMPT_ARM",
                          os.environ.get("SM_FLEET_IDENTITY", "identity"))


def system_prompt(phase, objective=None):
    base = PHASE_SYSTEM[phase]
    arm = prompt_arm()
    if arm in ("1", "identity"):
        base += FLEET_IDENTITY
    elif arm == "terse":
        base += TERSE_ONLY
    o = stated_objective(objective)
    if o:
        base += OBJECTIVE.format(o)
    return base


CONTENT_MAX_CHARS = 4000  # bound the embedded trace so the prompt fits the slot


def bound_content(text, limit=CONTENT_MAX_CHARS):
    """Keep the head (SEED/WIREFRAME idea) and the tail (latest verdict/model);
    drop the middle. M5 fine-tune re-entry grows the trace past the per-slot
    context, which llama-server rejects with HTTP 400."""
    if len(text) <= limit:
        return text
    half = limit // 2
    return text[:half] + "\n...[earlier trace truncated]...\n" + text[-half:]


def phase_messages(phase, problem, thread_content=""):
    user = f"PROBLEM: {problem}"
    if thread_content:
        user += f"\nCURRENT THREAD STATE:\n{bound_content(thread_content)}"
    user += f"\nProduce the {phase} phase output."
    return [{"role": "system", "content": system_prompt(phase)},
            {"role": "user", "content": user}]


def extract_tag(text, tag):
    clean = text.replace("*", "")
    matches = re.findall(re.escape(tag) + r"\s*:\s*(.*)", clean, re.IGNORECASE)
    return matches[-1].strip() if matches else None
