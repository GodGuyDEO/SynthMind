# SynthMind — agent project prompt

Synthetic emulation of GodGuy's divergent/threaded/simulative mind on the
NeuroWeaver fleet infrastructure (Recommendation C realized). Sibling project
to NeuroWeaver (~/NeuroWeaver, intact evidence record) and NeuroWare.

> END-OF-CYCLE RULE: update Current state here, append dated PROGRESS-LOG.md
> entry (what changed, what failed, evidence), record pitfalls.

## Current state (2026-11-20)
- Spec v0 written: OUTLINE.md (pending GodGuy approval gate before M2).
- M1a plan: docs/plans/2026-11-20-m1a-resident-mind.md (TDD, complete code).
- Model evidence landed (NeuroWeaver harness, 5 models x bare/mini):
  Qwen3.5-9B math 3/3 (SIMULATE role), LFM3 cheapest ideation (56 MiB/seq),
  Qwen3.5-4B harsh debugger arm, Granite/9B lenient arm, qwen2.5-1.5b
  baseline CLOSED (weak generator, prototype's own model).
- Core principle preserved: models make intellectual decisions;
  deterministic code makes resource decisions.
- Two-tier threads: hundreds RESIDENT (MindMap), dozens ACTIVE (KV slots, M2).
- Phase budgets from M3 falsification: SEED 400 / WIREFRAME 800 /
  SIMULATE 4000 / RESOLVE 2000.

## What this is NOT
Not a math-accuracy swarm (falsified). Not autonomous model-driven
decomposition (falsified). The claim: faithful inspectable threaded-mind
emulation with phase-correct token economics.
