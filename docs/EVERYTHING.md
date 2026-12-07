# EVERYTHING — SynthMind / NeuroWeaver Complete Record

**Compiled 2026-11-20, chassis-main chassis (debian-host, 192.0.2.10).**
This document is the complete, self-contained record of the NeuroWeaver →
SynthMind work: the thesis, its honest falsification, the pivot, the synthetic
cognitive architecture built from GodGuy's mind profile, every measurement,
every decision, the current live state, and how to reproduce all of it.
An agent or human picking this up needs no conversation history.

Companion trees on this stick: `SynthMind/` (the living project),
`NeuroWeaver/` (the intact evidence record), `NeuroWare-dev/` (the inference
engine sibling). Read `README-USB.md` for the stick layout.

---

## 1. Executive summary — the arc

1. **NeuroWeaver** was a local asynchronous model swarm: one model, many
   concurrent KV-slot agents, a deterministic manager, promise-triggered
   "latch-and-split" forking, idle agents proofreading + proposing ideas.
   Core principle: *models make intellectual decisions; deterministic code
   makes resource decisions.*
2. **The thesis was FALSIFIED** on two honest domains (2026-11-19):
   - Continuous reasoning (GSM8K-hard, 14 genuine failures): single 8/14 vs
     swarm 3–4/14, **zero recoveries**.
   - Decomposable aggregation (K=14 independent records, 7 genuine failures):
     single 4/7 vs swarm 0/7, **all 21 swarm runs answered None**.
   - Mechanism: 400-token per-thread caps fragment the 800–3900 tokens of
     continuous reasoning hard problems need; model-driven split/assembly
     never realizes clean decomposition even when subtasks ARE independent.
3. **Source-project re-analysis** (2026-11-20) showed no prior work validates
   training-free autonomous swarms below 9B: AsyncLLM floor 9B, GitSwarm
   frontier API, s³ small-scale but RL-trained. The prototype's own model
   (qwen2.5:1.5b) was mock-validated only and is a weak generator.
4. **GodGuy's pivot** (2026-11-20): build a **synthetic version of his own
   cognitive profile** — a divergent/threaded/simulative mind — on the sound
   NeuroWeaver fleet infrastructure. This is **Recommendation C realized**.
   The trajectory insight: the mind is a HYBRID of cheap parallel divergence
   (ideation) and expensive serial convergence (simulation). M3's
   falsification is the evidence FOR phase-correct token economics.
5. **SynthMind** was born and M2 completed + validated live the same day:
   a concurrent fleet braiding dozens of resident threads through active KV
   slots, role-routed across two GPUs, diverging cheap and converging
   rigorous, pruning the non-viable and resolving the viable. 49 TDD tests
   green. The logic chain of GodGuy's brain, running on silicon.

---

## 2. Source of truth — the cognitive profile

Document: `USER_COGNITIVE_PROFILE_Divergent_Threaded_Simulative_Mind.pdf`
(processed copy: `~/.hermes/config/user_profiles/godguy_cognitive_profile.md`;
skill: `divergent-threaded-mind-model`). Subtitle: *"For interpreting Emotiv
EPOC signals OR emulating thought processes."* SynthMind is the emulation.

Key elements mapped to architecture:
- **Extremely adaptive, autonomous, self-authoring**; seeks problems for the
  stimulation of mental simulation; dozens–hundreds of parallel threads.
- **3D mental map**: floating dynamic projection of ideas/memories/contexts;
  threads = visible connections; wireframe early, photo-realistic only after
  simulation confirms viability.
- **Idea flow**: broad contextual analogies (lawnmower engine ↔ car engine) →
  rudimentary 3D model → apply physics/scientific laws → test via simulation
  → resolve into full concept when viable. Dozens per day.
- **Pruning**: daughter ideas generated, most pruned to focus on the primary
  viable thread unless strong separation justifies an independent thread.
- **Thread management**: braid/bundle into larger structures, individually
  accessible; conflicting threads bundled for later analysis (resolved via
  simulation/daydreaming); urgent threads incorporated without dropping
  others unless fatigued.
- **Music**: preferred music raises thread count from dozens to hundreds;
  auditory input excites/organizes the visual-threaded map (sensory crossover).
- **Flow**: entered easily, persists until realization; time distortion;
  outside stimuli (esp. audio) incorporated not disruptive; breaks only under
  fatigue on simple tasks.
- **Meta-debugger**: intermittent targeted thread on stuck — "you're not
  phrasing this right," "you're looking at this wrong"; triggers on repeated
  failures / trapped complexity; simulates alternative logic processes.
- **Emotion**: standalone threads, does not color core logic unless externally
  charged.
- **Mind OS one-liner**: "Extremely adaptive, generally self-resolving,
  autonomous and self-authoring; constantly seeks simulation opportunities
  from problems and runs rich, music-enhanced, threaded mental maps that
  evolve from wireframe to realistic only after viability is confirmed."

---

## 3. NeuroWeaver — the falsification (intact evidence record)

Repo: `~/NeuroWeaver` (USB: `NeuroWeaver/`). 117 tests green. HEAD `76e3656`.
Full records: `docs/experiments/m3-hostile-2026-11-19.md`,
`m3-decomp-2026-11-19.md`, `m3-e3e4-2026-11-19.md`, `PROGRESS-LOG.md`.

### 3.1 E3/E4 (solvable-by-single sets)
- Single 15/15; swarm-nolatch 15/15 at 8–13× tokens; swarm-latch 13/15 at
  7.7–11.2×. **E3 criterion NOT met** — on problems the base model solves,
  the swarm is overhead, not uplift.
- **E4 latch net-negative** (−2 accuracy, +30% tokens when it fires): latch
  cancels a healthy parent; fork children make arithmetic slips; lenient
  verify waves them through; ranking prefers the wrong child.
- **The mini-prompt was the real win**: role-scoped generator system prompt
  ("pick the standard reading, compute directly, do not debate ambiguity,
  numbered steps, end with the answer line") cured LFM3 rambling 0/3 → 15/15.
  Prompting, not architecture, fixed that failure mode.

### 3.2 M3 hostile (genuine GSM8K-hard)
- Ground: GSM8K test, 60 hardest by calc-steps; single pilot 46/60 → 14
  genuine failures = thesis set (`scripts/eval_problems_thesis.json`).
- Battery (4 conditions × 14 = 56 runs, mini-ON, threshold 0.3, gen 400 /
  check 120, 6 agents, single ceiling 4000):
  single 8/14 · nolatch 3/14 · latch 3/14 · agreement 4/14.
  **Swarm recovered ZERO of 14.** Overhead 1.5–1.7×. None-rate 8–11/14 vs 2/14.
- Mechanism: hard problems need 800–3900 continuous tokens; 400-cap threads
  fragment → no thread finishes. Raising caps to ~2000 collapses the "many
  cheap short agents" economics; long-budget best-of-N + agreement is
  self-consistency (prior art), not the latch/fork novelty.
- Positive: agreement-only ranking (4) > verify-dominant (3).

### 3.3 M3-D (genuinely decomposable)
- Ground: K=14 independent shipments (3-factor products summed); K=8 pilot
  11/12 too easy → K=14 pilot 5/12 → 7 genuine failures.
- Battery (4 × 7 = 28, fork_budget 8, ceiling 5000, mini-ON):
  single 4/7 · nolatch 0/7 · latch 0/7 · agreement 0/7. **All 21 swarm None.**
- Mechanism (deeper than caps): model-driven split proposes methods not
  partitions; every child gets the FULL problem + hint and rambles across
  records to cap; assembly can't reconstruct. Deterministic map-reduce would
  work but is prior art. Concrete failure trace e03 committed (`4ed0ef6`).

### 3.4 What survived
Engineering: 117 TDD tests, real 12-agent fleet on silicon, LlamaServerBackend
(SSE streaming, logprob capture, cancel-by-disconnect, stdlib only), full
configurable eval harness, measured fork/cache economics (~57% prefix reuse
on hybrids), generator mini-prompt, agreement-dominated ranking, norm_num
fraction fix. **Recommendation C: repurpose this infra.** → SynthMind.

---

## 4. Source projects — model scales (the capability-floor insight)

Verified against primary sources (`NeuroWeaver/docs/prior_work_research.md`):
- **AsyncLLM** (arXiv:2609.35427, dvmazur/async_llm): Qwen3.5-9B / Qwen3.8-27B
  / Qwen3.6-35B-A3B (attention+GDN hybrids). Training-free, smallest demo 9B.
  CUDA-13-only (excludes Pascal); LFM2 short-conv NOT covered. Thinker/writer
  = static roles, no latching.
- **GitSwarm** (arXiv:2610.04862, Meta Superintelligence Labs): GPT-5.5-class
  Codex frontier API workers. IMOProofBench-Advanced 30/30, ~1M output tokens,
  100–500 episodes. Own caveat: best-of-N + oracle verifier saturates at lower
  cost; "votes ≠ correctness."
- **s³** (arXiv:2611.08615, UW/AI2): Qwen3-0.6B (aggregation) + Qwen3-1.7B
  (exploration) — only small-scale success, but **GRPO cooperative-RL trained**
  (4 agents, 200 updates, shared team reward; individual rewards kill
  cooperation). Tasks: info-aggregation/exploration with message-passing, not
  split/assembly, not hard math.
- **Prototype neuroweave** (`prototype_reference.zip`): default qwen2.5:1.5b
  (Ollama), optional 7b. Full-loop "validation" was **mock-mode only** (mock
  hardcodes even-seed-correct/odd-seed-flawed). Real-model smoke was only Iris
  Xe Vulkan loading. Never ran latch/split on a real model.

**Insight:** no source validates training-free autonomous swarms below 9B.
NeuroWeaver v1 attempted it at 1.7–4B — a regime the evidence base never
supported. The falsification is consistent with prior work. s³ says small-scale
coordination must be LEARNED (RL), not scheduled. AsyncLLM's 9B floor became
SynthMind's simulation-model choice.

---

## 5. The pivot decision

GodGuy chose (2026-11-20, via clarify): **"Threaded mind emulator on the
NeuroWeaver fleet infra — a running system: agents as threads, blackboard as
mental map, wireframe→simulate→resolve loop, mixed-bias meta-debugger (this is
Recommendation C realized)."** Then "Proceed with M2", "GO!!" for the
concurrent fleet.

**Trajectory thesis:** NeuroWeaver v1 ran ONE token economy (cheap 400-tok
threads) on tasks needing another (continuous reasoning). M3 didn't prove
"swarms fail" — it proved **one economy doesn't fit all phases**. GodGuy's mind
runs two: cheap parallel divergence + expensive serial convergence. SynthMind
gives each phase the economy the brain actually uses. The claim shifts from
"autonomous decomposition beats single" (dead, honestly buried) to "faithful
threaded-mind emulation with phase-correct economics" (testable, on sound infra).

---

## 6. SynthMind architecture (complete)

Repo: `~/SynthMind` (USB: `SynthMind/`). Spec: `OUTLINE.md` (v0). 49 TDD tests.
Imports `neuroweaver` as a library (M2+); NeuroWeaver stays intact.

### 6.1 Two-tier thread model (`synthmind/mindmap.py`)
- **Resident threads** (dozens–hundreds): persistent MindMap state, cheap,
  individually accessible, braid/bundle. `ResidentThread` dataclass: tid, seed,
  phase, status (resident/active/bundled/pruned/resolved), parent, content,
  tokens_spent, stall_count, meta.
- **Active threads** (12–24/GPU): KV slots. Attention scarce, residence cheap.
- Typed edges: analogy, conflict, bundle, parent, daughter, sim_result.
- **Bundle**: conflicting threads → bundle node (phase BUNDLE), members marked
  bundled but individually accessible, conflict edge recorded. Never excluded.
- **Prune**: status pruned + audit reason in meta. Never deleted.

### 6.2 Phase machine + M3-derived budgets (`synthmind/phases.py`)
SEED → WIREFRAME → SIMULATE → RESOLVE | PRUNE | BUNDLE.
| Phase | Budget | Rationale |
|---|---|---|
| SEED | 400 | ideation genuinely short, divergence cheap |
| WIREFRAME | 800 | rudimentary model construction |
| SIMULATE | 4000 | continuous reasoning needs 800–3900 tok (M3) |
| RESOLVE | 2000 | elaboration only after viability confirmed |
LEGAL transitions: SEED→{WIREFRAME,PRUNE}; WIREFRAME→{SIMULATE,PRUNE};
SIMULATE→{RESOLVE,PRUNE,WIREFRAME(reframe)}; RESOLVE/PRUNE terminal;
BUNDLE→{SIMULATE,PRUNE}. Transitions = code; content = model.

### 6.3 Role-scoped prompts (`synthmind/prompts.py`)
Mini-prompt discipline (the 0/3→15/15 cure). Each phase system prompt ends
"THE VERY LAST line must be exactly: TAG: <one line>". Tags: SEED→IDEA,
WIREFRAME→MODEL, SIMULATE→VERDICT, RESOLVE→CONCEPT. SEED guided to "prefer the
simplest STANDARD fix a technician would actually apply" (so resolve path is
reachable; exotic seeds were correctly pruned). `extract_tag` hardened: strips
markdown `*`, searches anywhere, last occurrence wins, case-insensitive.
`parse_verdict` strips punctuation (model emitted literal "then"/periods).

### 6.4 Worker + lifecycle (`synthmind/worker.py`, `lifecycle.py`, `step.py`)
- `run_phase`: builds phase messages, calls backend with budget(phase),
  captures text/tag/tokens, appends to thread.content.
- `run_lifecycle`: single-thread synchronous SEED→WIREFRAME→SIMULATE→
  RESOLVE(viable)/PRUNE(flawed)/reframe(uncertain, max_reframes).
- `step_thread`: ONE phase + deterministic transition (the concurrent unit).
- Backend surface reused from neuroweaver: `chat(messages, seed, temperature,
  max_tokens, on_token, cancel) -> {text, eval_count, cancelled}`.

### 6.5 Role-routed fleet (`synthmind/fleet.py`)
`RoleFleet(ideation, simulation)`: SEED/WIREFRAME → ideation model;
SIMULATE/RESOLVE → simulation model. Deterministic routing = resource decision.

### 6.6 Concurrent scheduler (`synthmind/fleet_scheduler.py`)
- `ActivePool(caps)`: per-role slot accounting (ideation/simulation),
  try_acquire bounded by capacity, release_role, active_count.
- `FleetScheduler`: arousal→active budget (`active_budget`); eligible resident
  threads sorted by (phase_rank, −stall_count, tid); tick promotes up to
  budget+capacity, runs ONE phase each concurrently (asyncio.gather), demotes
  on completion, advances deterministically; per-thread sampling seed
  (base+tid index) for genuine divergence; bundled threads parked. run() loops
  ticks until none eligible. summary() reports resolved/pruned/bundled/resident.

### 6.7 Arousal (`synthmind/arousal.py`)
`active_budget(arousal, slots) = max(1, round(slots*(0.25+0.75*clamp(arousal))))`.
quiet 0.0 → 25% slots; music 1.0 → 100%. v1 manual; BCI input is M6 (EPOC
dongle absent — do not assume hardware).

### 6.8 Planned (M3+, not yet built)
- **Meta-debugger pool**: bias-paired (Qwen3.5-4B harsh: verdict 3/3 no-FP 0/3;
  Granite/9B lenient: verdict 0/3 no-FP 3/3). No single calibrated checker
  exists (probe battery). Trigger on STALL EVIDENCE not mere promise (M4
  lesson). Action: reframe → alternative logic → re-simulate.
- **Auto-conflict-bundling**: detect conflicting resolved claims, bundle for
  later simulation. (Pre-bundled parking tested; live detection not built.)
- **Emotion channel**: standalone namespace, no logic coloring unless charged.
- **Visualization**: adapt NeuroWare-dev `display/neurotop.html` to render the
  braided mind map.
- **Flow persistence / stimuli incorporation** (M5); **BCI/synthetic-EEG
  arousal** (M6).

---

## 7. Model evidence (full comparison, both arms)

Harness: `NeuroWeaver/scripts/model_harness.py`, chassis-main 2080 Ti, Q4_K_M.
Probe cells = passes/repeats (n=3). `results/model-comparison{,-mini}.md`.

| Model | GiB | pp512 t/s | tg128 t/s | MiB/seq | math | verdict | no-FP | format |
|---|---|---|---|---|---|---|---|---|
| LFM3-1.7B | 1.02 | 10007 | 270 | 56 | 0/3 | 0/3 | 3/3 | 3/3 |
| Qwen3.5-4B | 2.82 | 4127 | 115 | 178 | 1/3→3/3mini | 3/3mini | 0/3 | 3/3 |
| Qwen3.5-9B | 5.29 | 2617 | 81 | 178 | 3/3 | 0/3 | 3/3 | 3/3 |
| Granite-4.0-h-tiny | 3.94 | 6084 | 182 | 87 | 3/3 | 0/3 | 3/3 | 3/3 |
| qwen2.5-1.5b | 1.04 | 10984 | 279 | 112 | 0/3 | 1/3→3/3mini | 0/3 | 3/3 |

Role assignments (evidence-based):
- **Ideation (SEED/WIREFRAME)**: LFM3-1.7B (cheapest 56 MiB/seq, 270 tok/s,
  24+ slots) — BUT weak generator (math 0/3), live yield 9/12 pruned for
  physical error. **Granite-4.0-h-tiny is the upgrade candidate** (math 3/3,
  182 tok/s, 87 MiB/seq, ~12–16 slots, cross-architecture diversity). A/B below.
- **Simulation (SIMULATE/RESOLVE)**: Qwen3.5-9B (math 3/3 both arms, AsyncLLM
  floor confirmed on our silicon, 81 tok/s, 178 MiB/seq, 12 slots ≈ 7.4 GiB).
- **Debugger HARSH arm**: Qwen3.5-4B mini (verdict 3/3, no-FP 0/3).
- **Debugger LENIENT arm**: Granite or 9B (verdict 0/3, no-FP 3/3).
- **Format/extract duty (T400 4GB)**: qwen2.5-1.5b (279 tok/s, 1.04 GiB).
- **Baseline CLOSED**: qwen2.5-1.5b (prototype's own model) math 0/3 both arms
  — current candidates dominate it.

### Model provenance + SHA256 (re-fetchable; blobs on host, not this stick)
| File | Source repo | SHA256 |
|---|---|---|
| LFM3-1.7B-Q4_K_M.gguf | LiquidAI/LFM3-1.7B-GGUF (official) | 3793e1e6e2266919d6e015287221b41100175a98eddaba92e111aed3b05c93c4 |
| granite-4.0-h-tiny-Q4_K_M.gguf | ibm-granite/granite-4.0-h-tiny-GGUF (official) | 5a38b08c441ae1adbafb1d2b8a7167e0d48734d83af68b268cefea1eec553dcd |
| Qwen3.5-4B-Q4_K_M.gguf | ggml-org/Qwen3.5-4B-GGUF | 217002fa8008ef4fc6d548353a3aebef055a96e6ff8e0e2c0953ef8254a89c14 |
| mtp-Qwen3.5-4B-Q4_0.gguf | ggml-org (MTP draft head) | ed8be990c89a87df4bfa09201707802fb0a59308ce10cda664a820ee352e71df |
| Qwen3.5-9B-Q4_K_M.gguf | unsloth/Qwen3.5-9B-GGUF | 03b74727a860a56338e042c4420bb3f04b2fec5734175f4cb9fa853daf52b7e8 |
| qwen2.5-1.5b-instruct-q4_k_m.gguf | Qwen/Qwen2.5-1.5B-Instruct-GGUF (official) | 6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e |

Host path: `~/NeuroWeaver/models/`. ggml-org/Qwen3.5-9B-GGUF is gated; unsloth
used. llama-server: `~/llama.cpp-master/build75b/bin` (CUDA sm_75, rpath
~/cuda-12.9/lib64). Toolkit CUDA 12.9.1 home-only (never apt nvidia-cuda-toolkit
— it would upgrade the working 550 driver).

---

## 8. Live experiments (all on real silicon)

### E2 — first real thoughts (Qwen3.5-9B single-model, GPU0)
- **Thought 1** (lawnmower idle vibration, seed42): SEED washing-machine-drum
  analogy (177 tok) → WIREFRAME physics model F=mrω², vector superposition,
  resonance (454 tok) → SIMULATE 1116 CONTINUOUS tok caught the flaw
  (counterweighting obstructs cooling fins → overheating; washing-machine
  disanalogy at implementation) → VERDICT flawed → PRUNE. 1747 tok, 27.2s.
- **Thought 2** (seed7): bent-crankshaft/swing-frame analogy → SIMULATE rejected
  straightening (fracture/micro-cracks) → PRUNE. 1350 tok, 21.2s.
- **Thought 3** (drone hover, seed42): motorcycle oil-can analogy, active
  counter-rotating cancellation → SIMULATE flawed (over-engineered) → PRUNE.
  1420 tok, 22.3s. FORMAT BUG found: bare "IDEA" tag → None (fixed).
- **RESOLVE** (drone, seed42, hardened prompts): SEED standard fix (motor
  bearing/mounts, car-engine-mount analogy) → WIREFRAME 308 tok → SIMULATE 781
  tok tested 1P/2P/3P harmonics → viable → RESOLVE 807 tok (impedance mismatch,
  viscoelastic damping). RESOLVE/resolved, 2078 tok, 32.9s. All tags clean.
- Evidence: `results/e2-first-thought-seed42.{md,jsonl}`,
  `e2-second-thought-seed7.json`, `e2-drone-thought.json`, `e2-resolve-drone.json`.

### E2b — role-routed dual-GPU (LFM3 ideation GPU0:8080, 9B simulation GPU1:8081)
- drone seed42: SEED[LFM3] 357 tok (ESC/prop/PID) → WIREFRAME[LFM3] 663 →
  SIMULATE[9B] 1546 tok caught CONTROL-THEORY error (increase integral gain
  contradicts high-freq oscillation suppression) → flawed → PRUNE. 2566 tok, 31.2s.
- drone seed7: SEED[LFM3] torsion-pendulum/active-damping → WIREFRAME[LFM3] 780 →
  SIMULATE[9B] 1277 viable → RESOLVE[9B] 1384 (Active Torsional Damping System,
  real-time MEMS sensors). RESOLVE/resolved, 3841 tok, 50.5s.
- lawnmower seed42: SEED[LFM3] crankshaft rebalance → SIMULATE[9B] flawed →
  PRUNE. 2070 tok, 23.4s.
- Evidence: `results/e2b-role-routed.json`, `e2b-drone-seed7.json`,
  `e2b-lawnmower-seed42.json`.

### E2c — CONCURRENT FLEET (the mind map)
12 resident threads, arousal 1.0 (budget 12), caps ideation=8 / simulation=4.
- tick1: 8 concurrent SEED; tick2: 8 (4 SEED+4 WIREFRAME); tick3: **12 concurrent
  (8 ideation-phase GPU0 + 4 simulation-phase GPU1) — braided mixed-phase**;
  ticks4–6: simulation/resolve batches, slots freed.
- **LFM3 ideation arm**: 6 ticks, 3 RESOLVED / 9 PRUNED, 28913 tok, 195.7s.
  Resolved concepts: m001 viscoelastic path decoupling + source neutralization;
  m006 three-phasic (rotor balance + ESC torque-spike clearing + PID viscous
  damper); m010 prop dynamic balancing + derivative tuning + notch filtering.
- **Granite ideation A/B**: see §9 (run pending at compile time; result appended).
- Evidence: `results/e2c-lfm3-ideation.json`, `e2c-granite-ideation.json`,
  `e2c-concurrent-fleet.json`.

---

## 9. Ideation-model A/B — LFM3 vs Granite (the open decision)

Question (GodGuy, 2026-11-20): switch from LFM-based models to a different test
base? Answer: yes for ideation, LFM3 is the measured weak link (math 0/3, 9/12
pruned for PHYSICAL ERROR not healthy separation). Granite-4.0-h-tiny is the
strongest cheap generator on disk (math 3/3, 182 tok/s, 87 MiB/seq,
cross-architecture diversity). Controlled A/B: same drone problem, same
scheduler/seed/temp, 9B gate fixed, swap GPU0 ideation LFM3→Granite.

| Metric | LFM3 ideation | Granite ideation |
|---|---|---|
| resolved / pruned | 3 / 9 | **9 / 3** |
| viable yield | 25% | **75%** |
| total tokens | 28913 | **16671** |
| wall | 195.7s | **135.2s** |
| ticks | 6 | 8 |

**RESULT (2026-11-20, completed): Granite WINS decisively.** Tripled viable
yield (25%→75%), FEWER tokens (16671 vs 28913 — fewer flawed seeds wasted on
simulation), FASTER wall (135s vs 196s despite slower per-token generation —
less wasted work). Granite resolved concepts are sound drone engineering:
prop dynamic balancing, motor-mount stiffening to shift natural frequencies,
ESC commutation calibration, worn-bearing replacement, rotor alignment.
LFM3's weak generation was wasting the 9B gate's capacity rejecting broken
physics; Granite proposes sounder seeds so more resolve and less waste.

**DECISION: SWITCH ideation base LFM3 → Granite-4.0-h-tiny.** Trade-off
accepted: Granite 87 MiB/seq → ~12–16 slots vs LFM3 56 → 24+ (breadth), but
quality dominates at the tested cap=8. Cross-architecture diversity
(granitehybrid MoE ideation + qwen35 GDN simulation) reduces correlated
failure. LFM3 retained as optional cheap-breadth arm / format duty.
Evidence: `results/e2c-lfm3-ideation.json`, `results/e2c-granite-ideation.json`.

---

## 10. Current live state (at compile time)

- Host: debian-host / chassis-main, 192.0.2.10, Parrot OS 7.0.13+parrot7-amd64.
- GPUs: 2× RTX 2080 Ti (22528 MiB each, sm_75) + T400 4GB. Driver 550.163.01,
  CUDA 12.4 runtime / 12.9.1 toolkit.
- Servers running: Granite-4.0-h-tiny GPU0:8080 (ideation, ~5255 MiB); Qwen3.5-9B
  GPU1:8081 (simulation, ~5892 MiB); Qwen3.5-4B T400:8082 (debugger harsh arm, ~3366 MiB).
  llama-server binary `~/llama.cpp-master/build75b/bin/llama-server`.
- SynthMind HEAD `88a58c7`, 62 tests green (M3 debugger added). NeuroWeaver HEAD `76e3656`, 117 tests.
- USB: `/dev/sdb1` 58.6G exFAT at `/mnt/usb-drive`, root-owned (sudo writes),
  ~47G free. Existing trees: NeuroWare, NeuroWare-dev, NeuroWare-findings,
  NeuroWeaver. SynthMind added by this documentation pass.
- Pending: Granite A/B fleet run (background); M3 debugger pool / auto-bundling
  / visualization not built.

---

## 11. Reproduction guide (exact commands)

```bash
# Tests (SynthMind uses NeuroWeaver's venv — it has pytest; system python lacks it)
cd ~/SynthMind && ~/NeuroWeaver/.venv/bin/python3 -m pytest tests/ -q   # 49 passed

# Deterministic lifecycle demo (mock content, real logic, no GPU)
~/NeuroWeaver/.venv/bin/python3 scripts/demo_lifecycle.py

# Launch role-routed fleet (ideation GPU0:8080, simulation GPU1:8081)
CUDA_VISIBLE_DEVICES=0 ~/llama.cpp-master/build75b/bin/llama-server \
  -m ~/NeuroWeaver/models/granite-4.0-h-tiny-Q4_K_M.gguf -ngl 99 \
  --parallel 8 -c 32768 --port 8080 --cache-reuse 256 --no-warmup &
CUDA_VISIBLE_DEVICES=1 ~/llama.cpp-master/build75b/bin/llama-server \
  -m ~/NeuroWeaver/models/Qwen3.5-9B-Q4_K_M.gguf -ngl 99 \
  --parallel 4 -c 16384 --port 8081 --cache-reuse 256 --no-warmup &
# wait for "listening on http" in each log

# First real thought (single model)
~/NeuroWeaver/.venv/bin/python3 scripts/e2_first_thought.py 8080

# Concurrent fleet (N threads, arousal)
~/NeuroWeaver/.venv/bin/python3 scripts/e2c_concurrent_fleet.py 12 1.0

# Model comparison harness (NeuroWeaver)
cd ~/NeuroWeaver && .venv/bin/python3 scripts/model_harness.py \
  --models <file.gguf> [...] [--mini] [--repeats 3]
```
Git identity (repo-local): `GodGuy <GodGuyDEO@users.noreply.github.com>`. SynthMind imports neuroweaver
via `sys.path.insert(0, ~/NeuroWeaver)` in scripts.

---

## 12. Test suite (49 tests, what they cover)

- test_mindmap (4): add/get, parent/daughter typed edges, link validation, edge kinds
- test_bundle_prune (3): bundle node + members accessible, prune audit, self/unknown reject
- test_phases (4): legal chain, illegal skips rejected, debugger reframe, M3 budgets
- test_arousal (2): quiet/music scaling, clamping, never-zero
- test_prompts (4): tag extraction, phase messages structure
- test_extract_hardened (7): inline/bold/last-wins/bare-none/case-insensitive, final-line enforcement, SEED standard guidance
- test_worker (2): run_phase tag/content/tokens, phase budget respected
- test_lifecycle (4): viable→resolve, flawed→prune, uncertain→reframe→resolve, exhaust→prune
- test_verdict (2): punctuation stripping, none/empty→uncertain
- test_fleet (3): role routing, lifecycle ideation/sim split, single-backend compat
- test_active_pool (4): role mapping, capacity bounds, release, used counts
- test_step (5): seed→wireframe, viable→resolve, flawed→prune, resolve→resolved, uncertain reframe/prune
- test_scheduler (5): ideation cap respected, full run resolves+frees slots, flawed all pruned, bundled parked, routing call counts

---

## 13. Findings & pitfalls (the honest lessons)

1. **One token economy doesn't fit all phases** — the core M3 lesson, now the
   SynthMind design principle.
2. **No single calibrated proofreader exists** among candidates (probe battery):
   LFM3/Granite lenient (miss flaws), Qwen3.5-4B harsh (hallucinates errors).
   Biases are temperature-invariant argmax attractors (except Granite@0.3
   marginal 1/3 detection, no FP cost). → debugger must be a bias-spanning pool.
3. **Format discipline**: 9B emits bare/inline/bold tags, literal "then" from
   prompt wording → hardened extract_tag (strip markdown, anywhere, last-wins)
   + parse_verdict (strip punctuation) + explicit final-line enforcement.
4. **WIREFRAME 800-cap truncates** mid-model on complex problems, losing the
   end tag → consider tag-first or budget bump.
5. **Ideation yield is diverger-limited**: LFM3 9/12 pruned for physical error.
   Healthy divergence prunes for SEPARATION, not broken physics. Granite A/B tests
   the upgrade.
6. **Vacuous RED caught**: first TDD RED failed on missing pytest (wrong
   interpreter), not missing feature → impl reverted, real RED witnessed
   (ModuleNotFoundError), re-applied. Iron law held.
7. **Hermes execute_code kernel python lacks pytest** → use
   `~/NeuroWeaver/.venv/bin/python3`. Intermittent full-suite collection glitch
   from cross-test import → fixed with `tests/__init__.py` (stable package).
8. **Git identity unset** in fresh repos / kernel subprocess → set repo-local
   `GodGuy <GodGuyDEO@users.noreply.github.com>`.
9. **USB exFAT root-owned**: sudo cp (no -p), no symlinks, ~10 MB/s writes,
   ownership/perms don't survive round trip. MANIFEST.md5 verifies transfers.
10. **Mock validation ≠ real validation**: the prototype's full loop was
    mock-only; real silicon exposes prompt/format/economics gaps mock cannot.

---

## 14. Decisions log

| Date | Decision | Rationale |
|---|---|---|
| 2026-11-19 | Model test set OPEN-ended | GodGuy: LFM3/Granite/Qwen3.5-4B kept for comparison; recommendation deferred until evidence sufficient; LFM2.5-2.6B optional baseline |
| 2026-11-19 | chassis-main = build/test host | GodGuy designated |
| 2026-11-19 | Thesis retired (both domains falsified) | honest negative result, zero recoveries |
| 2026-11-20 | Recommendation C ACCEPTED → SynthMind | GodGuy chose threaded-mind emulator form |
| 2026-11-20 | Phase budgets 400/800/4000/2000 | M3 evidence: caps fragment continuous reasoning |
| 2026-11-20 | 9B = simulation model | math 3/3, AsyncLLM floor confirmed on silicon |
| 2026-11-20 | qwen2.5-1.5b baseline CLOSED | math 0/3, prototype's model dominated |
| 2026-11-20 | SEED guided to standard viable fix | exotic seeds correctly pruned; resolve path must be reachable |
| 2026-11-20 | Granite ideation A/B | LFM3 weak link; measure don't speculate |
| 2026-11-20 | **SWITCH ideation LFM3→Granite** | A/B: 75% vs 25% yield, fewer tokens, faster; sounder seeds |

---

## 15. Roadmap / open items

- **M3**: bias-paired meta-debugger pool (4B harsh + Granite/9B lenient),
  stall-evidence detection, live reframe; auto-conflict-bundling; neurotop
  visualization of the braided map.
- **M4**: real-model eval E2–E5 (E3 style fidelity scored by GodGuy — the
  ultimate acceptance test); arousal economics.
- **M5**: flow persistence, stimuli incorporation, emotion channel.
- **M6**: optional BCI / synthetic-EEG arousal input (EPOC dongle absent;
  synthetic signal generator is an option, do not assume hardware).
- **Ideation model decision**: conclude LFM3-vs-Granite A/B (§9); consider
  stronger ideation model if yield still limited.
- **OUTLINE v0 approval**: GodGuy approved the form + M2 + concurrent fleet;
  formal spec sign-off recorded via the pivot decision.

---

## 16. File inventory

SynthMind (`~/SynthMind`, USB `SynthMind/`):
- OUTLINE.md (spec v0), AGENT-PROJECT-PROMPT.md (current state),
  PROGRESS-LOG.md (dated history + evidence), docs/EVERYTHING.md (this file),
  docs/plans/2026-11-20-m1a-resident-mind.md
- synthmind/: mindmap, phases, prompts, worker, lifecycle, step, fleet,
  fleet_scheduler, arousal (stdlib only)
- tests/: 13 test modules, 49 tests
- scripts/: demo_lifecycle.py, e2_first_thought.py, e2c_concurrent_fleet.py
- results/: all E2/E2b/E2c evidence (json/jsonl/md)

NeuroWeaver (`~/NeuroWeaver`, USB `NeuroWeaver/`): intact evidence record —
OUTLINE.md, PROGRESS-LOG.md, docs/prior_work_research.md, docs/experiments/m3-*,
neuroweaver/ package, tests/ (117), scripts/ (harness, eval, pilots),
results/ (comparisons, evals), models/ (blobs on host only), prototype_reference.zip.

---

*End of complete record. The swarm was always a mind map pretending to be a
math team. Now it is what it structurally was — GodGuy's logic chain, running
on silicon, saying "no" for correct physical reasons and "yes" when the model
holds.*


---

## 17. M3 — bias-paired meta-debugger (2026-11-20, COMPLETE core)

The profile's debugger thread: activates when STUCK ("you're not phrasing this
right", "you're looking at this wrong"), triggers on repeated failures / trapped
complexity, simulates alternative logic processes and tests them.

### Built (62 TDD tests green)
- `synthmind/debugger.py`: `detect_stall` (stall_count >= STALL_THRESHOLD=2),
  `DebuggerPool(harsh, lenient)` with `review` (both arms verdict the stuck
  thread) and `reframe` (generates an alternative logic process, REFRAME tag).
- `pool_decision`: **agreement-dominated** — consensus flaw (both arms flawed)
  -> prune; disagreement or both-ok stall -> informed reframe.
- `step_thread` integration: on SIMULATE uncertain, stall_count++; if debugger
  present and stalled, review -> prune (consensus) or INFORMED reframe (the
  alternative logic is injected into thread.content as "DEBUGGER REFRAME: ...",
  then SIMULATE->WIREFRAME). Backward-compatible (debugger=None -> blind reframe).
- `FleetScheduler` integration: debugger runs across the concurrent fleet.

### E3 live finding (honest, important)
The harsh/lenient bias labels from the probe battery DO NOT TRANSFER to the
review prompt. Live, Qwen3.5-4B returned 'ok' and Granite 'flawed' on BOTH test
cases — INVERTED vs the battery (4B harsh, Granite lenient). **Bias roles are
PROMPT-DEPENDENT.** The first rule ("lenient flawed = trustworthy prune")
over-pruned the ambiguous case. FIX: agreement-dominated consensus rule (the
principle the battery actually validated, fact #88), robust to miscalibration;
reframe is recoverable, prune is terminal, so bias toward reframing.

### E3 live result (consensus rule, real silicon)
Both cases disagreement -> informed reframe. The 4B generated genuine
alternative logic processes (the profile's debugger):
- genuine_flaw ("heavy flywheel absorbs all vibration") -> "analyze the
  vibration's frequency spectrum (motor PWM noise / prop imbalance / frame
  resonance), apply targeted damping/counter-balance/isolation instead of
  blind mass addition."
- ambiguous -> "vectorize the vibration to distinguish rotational imbalance
  from structural resonance."
Evidence: `results/e3-debugger-live.json`. Servers: 4B-harsh T400:8082,
Granite-lenient GPU0:8080.

### M3 remaining
Auto-conflict-bundling (detect conflicting resolved claims, bundle for later
simulation) + neurotop visualization (render the braided mind map).

---

## 18. chassis-pascal cross-chassis deployment (2026-11-20)

Chassis: `ssh chassis-pascal@192.0.2.20` (port 22, key `~/.ssh/id_ed25519`).
**4× NVIDIA TITAN X Pascal (GP102, sm_61, 12288 MiB each, 48 GB total)**,
i7-4820K 8-thread, 62 GiB RAM, Parrot 7.4, driver 550.163.01, glibc 2.41,
gcc 14.2, Python 3.13.5, ollama 0.34.0 (cuda_v12 + cuda_v13 runners), no CUDA
toolkit, no cmake.

**Constraint:** local llama.cpp build is sm_75 (Turing) — will NOT run on
Pascal sm_61. **Solution (empirically verified):** ollama's cuda_v12 runner
JITs to sm_61 — lfm2.5:8b ran at **100% GPU** on a Pascal card. ollama's
`/v1/chat/completions` is OpenAI-shape-compatible with LlamaServerBackend
(model name via extra_body, logprobs disabled). No sm_61 build needed.

**Deployed + VALIDATED LIVE:** SynthMind + NeuroWeaver code rsync'd, venv built,
**166 tests green on the chassis** (SynthMind 49, NeuroWeaver 116+1 skip). Models
transferred (sizes verified). The ollama fast path CLOSED (create-from-GGUF fails
validation on qwen35/granitehybrid archs). **Solution: sm_61 llama-server
cross-built** on chassis-main (CMAKE_CUDA_ARCHITECTURES=61, GGML_NATIVE=OFF +
AVX/F16C only for Ivy Bridge CPU — -march=native caused SIGILL), shipped with
dereferenced CUDA runtime libs (rsync -aL), launched with LD_LIBRARY_PATH.
**Pascal fleet RESULT: 8 threads, 6 ticks, 5 resolved / 3 pruned, 13930 tok,
322.8s** (9B ~20 t/s on Pascal vs 81 Turing). sm_61 kernels execute on driver
550, Granite GPU0 5152MiB / 9B GPU1 6136MiB, zero arch errors. Evidence:
`results/e2c-pascal-chassis-pascal.json`. SynthMind validated on BOTH chassis.

**Reproduce on chassis-pascal:**
```bash
ssh -i ~/.ssh/id_ed25519 chassis-pascal@192.0.2.20
bash ~/SynthMind/scripts/chassis-pascal_import.sh        # import GGUFs into ollama
cd ~/SynthMind && ~/NeuroWeaver/.venv/bin/python3 scripts/e2_chassis-pascal.py 8
```
