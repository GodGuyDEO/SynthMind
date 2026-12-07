# SynthMind — OUTLINE (spec v0, 2026-11-20, pending GodGuy approval)

Synthetic emulation of GodGuy's divergent/threaded/simulative mind, built on
the NeuroWeaver fleet infrastructure. **Recommendation C realized.**
Provisional name: SynthMind.

## 0. Sources of truth
- Cognitive profile: `USER_COGNITIVE_PROFILE_Divergent_Threaded_Simulative_Mind.pdf`
  (processed: `~/.hermes/config/user_profiles/godguy_cognitive_profile.md`).
- NeuroWeaver M3 falsification records (`~/NeuroWeaver/docs/experiments/m3-*.md`)
  = design CONSTRAINTS, not failures to hide.
- Model comparison evidence 2026-11-20 (5 models × bare/mini arms,
  `~/NeuroWeaver/results/model-comparison*.md`).

## 1. What this is / is not
IS: a faithful, inspectable threaded-mind emulation; a phase-specialized
cognitive architecture; deterministic resource management + model-made
intellectual decisions (NeuroWeaver core principle, preserved).
IS NOT: a math-accuracy swarm (falsified), autonomous model-driven
decomposition (falsified), a superiority claim over single agents on
continuous reasoning.

**The trajectory change:** NeuroWeaver v1 forced cheap-short-thread economics
onto tasks needing continuous reasoning. The profile reveals the mind is a
HYBRID: cheap parallel divergence (ideation, dozens of short threads) +
expensive serial convergence (simulation, long continuous budget). M3's
falsification is the evidence FOR this phase split: 400-token caps fragment
800–3900-token reasoning, but ideation genuinely is short. Phase-correct token
economics is the fix the negative result pointed to.

## 2. Two-tier thread architecture
- **Resident threads** (dozens–hundreds): persistent MindMap state,
  disk-backed, individually accessible, braid/bundle. Cheap.
- **Active threads** (12–24 per GPU): KV slots in the llama-server fleet.
  Attention is scarce; residence is cheap.
- Scheduler promotes resident→active (arousal, urgency, promise) and demotes
  active→resident (complete / stall / prune / bundle).
- Hardware honesty: hundreds RESIDENT, dozens ACTIVE. Matches the profile —
  bundled threads remain individually accessible.

## 3. Phase machine + token economics (M3-derived)
SEED (analogy-breadth ideation) → WIREFRAME (rudimentary model) →
SIMULATE (test against laws/physics) → RESOLVE (mature concept, ONLY after
simulation confirms viability) | PRUNE (daughter ideas, deterministic
admission) | BUNDLE (conflicts held for later analysis, never excluded).

| Phase | Budget (tokens) | Rationale |
|---|---|---|
| SEED | 400 | ideation is genuinely short; divergence cheap |
| WIREFRAME | 800 | rudimentary model construction |
| SIMULATE | 4000 | continuous reasoning needs 800–3900 tok (M3) |
| RESOLVE | 2000 | elaboration only after viability confirmed |

Transitions = deterministic code. Phase CONTENT = model decision.
Debugger reframe: SIMULATE → WIREFRAME (alternative logic process).

## 4. Role-model fleet (evidence 2026-11-20, chassis-main 2×2080 Ti + T400)
| Role | Model | Evidence |
|---|---|---|
| SEED/WIREFRAME (GPU0, many slots) | LFM3-1.7B Q4_K_M | 270 tok/s, 56 MiB/seq → 24+ slots |
| SIMULATE/RESOLVE (GPU1, 12 slots) | Qwen3.5-9B Q4_K_M | math 3/3 both arms, 81 tok/s, 178 MiB/seq; 5.29 GiB + 12×178 MiB ≈ 7.4 GiB |
| Debugger HARSH arm | Qwen3.5-4B (mini) | verdict 3/3, no-FP 0/3 — catches flaws, hallucinates errors |
| Debugger LENIENT arm | Granite-4.0-h-tiny or 9B | verdict 0/3, no-FP 3/3 — misses flaws, never false-alarms |
| Format/extract duty (T400) | qwen2.5-1.5b Q4_K_M | 279 tok/s, 1.04 GiB |

Baseline arm CLOSED: qwen2.5-1.5b (the prototype's own default) is a weak
generator (math 0/3 both arms); current candidates dominate it.
9B = AsyncLLM's demonstrated capability floor, now confirmed on our silicon
as a strong generator. Debugger pool spans bias profiles because NO single
calibrated checker exists (probe battery, fact #88).

## 5. Meta-debugger
Trigger: STALL EVIDENCE (repeated failures, trapped complexity) — not mere
promise (M4 lesson). Action: "you're phrasing this wrong / looking at this
wrong" → propose alternative logic process → re-simulate. Verdicts from the
mixed-bias pool; disagreement = escalation signal, agreement = confidence.

## 6. Arousal modulation
quiet (0.0) → fewer active threads, dozens resident; music (1.0) → max active
slots, higher promotion rate, hundreds resident. v1: manual parameter.
Future: synthetic EPOC generator or real BCI (dongle absent — do not assume).

## 7. Emotion channel
Standalone thread namespace; NO influence on logic scoring unless externally
charged (explicit flag). Structurally present in v1, minimal behavior.

## 8. Mental map
Nodes = resident threads. Typed edges: analogy, conflict, bundle, parent,
daughter, sim_result. JSON export. Visualization adapts NeuroWare-dev
`display/neurotop.html` (M4).

## 9. Eval plan
- E1 lifecycle integrity (mock, deterministic): phases fire, prune/bundle
  correct, map consistent across replay.
- E2 real-model smoke: seed→wireframe→simulate→resolve on silicon.
- E3 style fidelity: analogy breadth, thread diversity, bundling behavior vs
  profile rubric — GodGuy scores (the ultimate acceptance test).
- E4 debugger efficacy: controlled stall injection; does intervention unstick?
- E5 arousal economics: active/resident counts, promotion latency, tokens per
  resolved concept.

## 10. Milestones
M0 skeleton + spec approval (this document)
M1 resident mind: MindMap + phase machine + arousal budget (mock, TDD)
M2 fleet integration: promotion/demotion, role routing, long-budget simulation
M3 meta-debugger pool + stall detection
M4 real-model eval E2–E5 + visualization
M5 flow persistence + stimuli incorporation + emotion channel
M6 optional BCI / synthetic-EEG arousal input

## 11. Discipline
Same end-of-cycle rule as NeuroWeaver: update AGENT-PROJECT-PROMPT.md, append
dated PROGRESS-LOG.md entry (what changed, what failed, evidence), record
pitfalls. Strict TDD. NeuroWeaver repo stays INTACT as the evidence record;
SynthMind imports it as a library (M2+).
