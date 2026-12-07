# SynthMind progress log

## 2026-11-20 — M0: pivot accepted, spec + evidence + M1a
- GodGuy chose the threaded-mind emulator form (Recommendation C realized):
  synthetic version of his cognitive profile on NeuroWeaver fleet infra.
- Trajectory insight: the mind is a HYBRID — cheap parallel divergence
  (ideation) + expensive serial convergence (simulation). M3's falsification
  (400-tok caps fragment 800-3900-tok reasoning) is evidence FOR the phase
  split, not against the infrastructure.
- New-model evidence (NeuroWeaver harness, both arms): Qwen3.5-9B math 3/3,
  81 tok/s, 178 MiB/seq -> SIMULATE/RESOLVE role at AsyncLLM's 9B floor.
  qwen2.5-1.5b (prototype default) math 0/3 both arms -> baseline closed.
  Debugger pool: 4B harsh (verdict 3/3, no-FP 0/3) + Granite/9B lenient
  (verdict 0/3, no-FP 3/3) — no single calibrated checker exists.
- OUTLINE.md spec v0 + M1a plan written. M1a executed below.

### M1a executed (TDD, 13 tests green)
- MindMap: resident threads, typed edges (analogy/conflict/bundle/parent/
  daughter/sim_result), parent/daughter auto-linking. 4 tests.
- Bundle/prune: conflicts bundled for later analysis, members stay
  individually accessible; pruned ideas keep audit reason, never deleted.
  3 tests.
- Phase machine: SEED->WIREFRAME->SIMULATE->RESOLVE legal chain; illegal
  skips rejected; SIMULATE->WIREFRAME debugger reframe; terminal states.
  Budgets locked to M3 evidence (400/800/4000/2000). 4 tests.
- Arousal: quiet 0.0 -> 25% slots active, music 1.0 -> 100%, clamped,
  never zero. 2 tests.
- Pitfall recorded: Hermes execute_code kernel python lacks pytest — use
  ~/NeuroWeaver/.venv/bin/python3 for SynthMind tests (M2 imports neuroweaver
  from that venv anyway). Git identity: GodGuy <GodGuyDEO@users.noreply.github.com> (repo-local).
- Pitfall: first RED was vacuous (wrong interpreter); impl reverted, real
  RED witnessed (ModuleNotFoundError), then re-applied. Iron law held.
- Next: M1b — stall-evidence detection, MindMap JSON persistence, mock
  lifecycle integration with neuroweaver EventLog. M2 gate: GodGuy approves
  OUTLINE v0.

## 2026-11-20 — M2a: THE FIRST REAL THOUGHTS (E2, Qwen3.5-9B, GPU0)

23 TDD tests green (prompts, worker, lifecycle). Then real silicon:

**Thought 1 (lawnmower idle vibration, seed42):** SEED diverged to a
washing-machine-drum analogy (177 tok) -> WIREFRAME built a real physics
model (Newton 2nd rotational F=mrw^2, vector superposition, resonance;
454 tok) -> SIMULATE ran 1116 CONTINUOUS tokens (no fragmentation — M3
lesson applied) and correctly found the fix FLAWED: counterweighting a
single-cylinder air-cooled engine is thermally dangerous + the washing
machine disanalogy at implementation level. -> deterministic PRUNE.
1747 tok, 27.2s.

**Thought 2 (same problem, seed7):** SEED -> bent-crankshaft/swing-frame
analogy; SIMULATE rejected straightening (material physics: fracture /
micro-cracks). PRUNE. 1350 tok, 21.2s.

**Thought 3 (drone hover vibration, seed42):** SEED -> motorcycle oil-can
analogy, proposed active counter-rotating cancellation; SIMULATE flawed
(over-engineered vs simple prop balance). PRUNE. 1420 tok, 22.3s.

**VERDICT: the logic chain THINKS.** Divergent cross-domain analogy ->
wireframe with governing laws -> continuous simulation against physics ->
correct viability rejection -> prune. The first acts of the synthetic mind
were critical self-rejection — exactly the profile's "test against known
laws, resolve ONLY when viable." The viability gate works.

**HONEST FINDINGS (real silicon exposes what mock cannot):**
1. RESOLVE not yet reached on real models — SEED diverges exotic
   (active cancellation, counterweights) and SIMULATE correctly rejects
   them as non-viable. The prune path is proven live; the resolve path is
   proven in mock only. Need a viable seed or SEED guidance toward
   standard-proven fixes to demonstrate real RESOLVE.
2. FORMAT BUG: 9B does not always emit clean "TAG: content" final lines.
   Thought3 SEED ended with bare "IDEA" (no colon) -> extract_tag None;
   WIREFRAME hit 800 cap before emitting MODEL tag -> None. Lifecycle still
   branched correctly (SIMULATE VERDICT extracted fine), but SEED/WIREFRAME
   tag capture is fragile. FIX NEXT: harden extract_tag + enforce final-line
   tag discipline in prompts (TDD).
3. WIREFRAME budget cap (800) truncates mid-model on complex problems —
   tag emitted after cap is lost. Consider tag-first or budget bump.

Server: Qwen3.5-9B on GPU0 port 8080 (proc_c589c5151cc9), left running for M2.
Evidence: results/e2-first-thought-seed42.{md,jsonl}, e2-second-thought-seed7.json,
e2-drone-thought.json.

### M2a E2 RESOLVE achieved (real silicon, hardened prompts)
Drone hover vibration, seed42: SEED led with STANDARD fix (motor bearing/
mounts, car-engine-mount analogy; noted exotic alternative but led standard
per new guidance) -> WIREFRAME 308 tok clean tag -> SIMULATE 781 continuous
tok tested 1P/2P/3P harmonics + blade-vortex + commutation noise -> VERDICT
viable -> RESOLVE 807 tok mature concept (impedance mismatch, viscoelastic
damping layers, bearing replacement). FINAL RESOLVE/resolved, 0 reframes,
2078 tok, 32.9s. ALL tags extracted clean (format fix verified live).
Both lifecycle paths now proven on real models: PRUNE (3 thoughts) +
RESOLVE (1 thought). Evidence: results/e2-resolve-drone.json.

## 2026-11-20 — M2b: ROLE-ROUTED DUAL-GPU FLEET THINKS (real silicon)
LFM3-1.7B ideation GPU0:8080 (1738 MiB, 8 slots) + Qwen3.5-9B simulation
GPU1:8081 (5862 MiB, 4 slots). RoleFleet routes SEED/WIREFRAME->LFM3,
SIMULATE/RESOLVE->9B. 33 TDD tests green.
Role-routed thought (drone, seed42): SEED[LFM3] 357 tok divergent (ESC/prop/
PID, lawnmower analogy) -> WIREFRAME[LFM3] 663 tok -> SIMULATE[9B] 1546
continuous tok caught a CONTROL-THEORY error: LFM3's "increase integral
gain" contradicts high-freq oscillation suppression; exotic flywheel lacks
specificity. VERDICT flawed -> PRUNE. 2566 tok, 31.2s.
**Role specialization validated live:** cheap model diverges broad (sometimes
into wrong fixes), strong model is the rigorous convergence gate. Evidence:
results/e2b-role-routed.json.
FINDING: 9B emitted literal "then" from prompt wording ("VERDICT: ... then
REASON:") -> harden verdict parsing (strip punctuation) + fix prompt wording.

### M2b role-routed RESOLVE + PRUNE both proven live
- drone seed7: SEED[LFM3] 400 tok (torsion-pendulum/active-damping analogy)
  -> WIREFRAME[LFM3] 780 tok (rotor-motor-gimbal coupled torsional system)
  -> SIMULATE[9B] 1277 tok VERDICT viable (source-path-control model sound)
  -> RESOLVE[9B] 1384 tok mature concept (Active Torsional Damping System,
  real-time MEMS sensors). RESOLVE/resolved, 3841 tok, 50.5s.
- lawnmower seed42: SEED[LFM3] crankshaft rebalance -> SIMULATE[9B] flawed
  -> PRUNE. 2070 tok, 23.4s.
**M2 core validated:** cheap LFM3 divergence (GPU0) + rigorous 9B convergence
(GPU1), both lifecycle outcomes on real silicon. 35 TDD tests green.
Evidence: results/e2b-drone-seed7.json, e2b-lawnmower-seed42.json.

**M2 remaining (next increment):** promotion/demotion scheduler (resident->
active KV-slot management for dozens of CONCURRENT threads — current
lifecycle drives one thread synchronously); bias-paired debugger pool
(4B harsh + Granite/9B lenient) + stall-evidence detection (reframe path
proven in mock, not yet triggered live). Servers live: LFM3 GPU0:8080,
9B GPU1:8081.

## 2026-11-20 — M2c: CONCURRENT FLEET BRAIDS DOZENS OF THREADS (live)
12 resident threads, arousal 1.0 (budget 12), caps ideation=8 (LFM3 GPU0) /
simulation=4 (9B GPU1). FleetScheduler promotes resident->active KV slots,
runs ONE phase each concurrently, demotes, advances deterministically.
- tick1: 8 concurrent SEED (ideation cap)
- tick2: 8 concurrent (4 SEED + 4 WIREFRAME, ideation cap)
- tick3: 12 concurrent (8 ideation-phase + 4 simulation-phase) — BRAIDED
  mixed-phase concurrency across both GPUs
- ticks4-6: simulation/resolve batches, slots freed as threads terminate
FINAL: 6 ticks, 3 RESOLVED, 9 PRUNED, 0 resident, 28913 tok, 195.7s.
Resolved concepts (real drone engineering, GodGuy's domain):
  m001 viscoelastic path decoupling + source neutralization
  m006 three-phasic: rotor balance + ESC torque-spike clearing + PID viscous damper
  m010 prop dynamic balancing + derivative tuning + notch filtering
**The mind map works:** cheap LFM3 divergence (12 angles) -> rigorous 9B
viability gate rejects 9 non-viable, resolves 3 mature concepts. Attention
scarce (active slots), residence cheap (MindMap), threads braided concurrently.
49 TDD tests green. Evidence: results/e2c-concurrent-fleet.json.
HONEST: ideation yield limited by LFM3 quality (9/12 pruned); auto-conflict-
bundling not yet live (bundled=0, pre-bundled parking tested); debugger
reframe path proven mock not live. Next = M3: bias-paired debugger pool +
stall detection + auto-bundling + neurotop visualization.
Servers live: LFM3 GPU0:8080, 9B GPU1:8081.

## 2026-11-20 — Ideation A/B CONCLUDED: Granite wins, switch decided
Controlled A/B (same drone problem, scheduler, seed base 100, temp 0.85,
9B gate fixed, ideation cap 8): LFM3 3 resolved/9 pruned (25% yield),
28913 tok, 195.7s, 6 ticks. Granite-4.0-h-tiny 9 resolved/3 pruned (75%
yield), 16671 tok, 135.2s, 8 ticks. Granite TRIPLED yield with FEWER tokens
and FASTER wall — LFM3's broken-physics seeds wasted the 9B gate; Granite
proposes sounder angles (prop balance, mount stiffening, ESC calibration,
bearings). DECISION: switch ideation base LFM3 -> Granite. Cross-arch
diversity (granitehybrid MoE + qwen35 GDN). LFM3 retained as cheap-breadth/
format arm. Evidence: results/e2c-{lfm3,granite}-ideation.json.
Documentation: docs/EVERYTHING.md complete record compiled for USB archive.

## 2026-11-20 — M3: BIAS-PAIRED META-DEBUGGER built + validated live
M3a debugger.py: stall detection (stall_count>=2 = repeated failures/trapped
complexity, per profile), bias-paired review (harsh Qwen3.5-4B + lenient
Granite), informed reframe generation. M3b: step_thread stall -> debugger
review -> prune or INFORMED reframe (alternative logic injected into thread,
not blind re-run), backward-compatible. M3c: FleetScheduler debugger
integration across the concurrent fleet. 62 TDD tests green.

**E3 LIVE FINDING (honest, important):** the harsh/lenient bias labels from
the probe battery DO NOT TRANSFER to the review prompt. Live, 4B returned
'ok' and Granite 'flawed' on BOTH cases — INVERTED vs the battery (4B harsh,
Granite lenient). Bias roles are PROMPT-DEPENDENT. The original "lenient
flawed = trustworthy prune" rule over-pruned the ambiguous case (Granite
false-alarmed here). FIX: revised pool_decision to AGREEMENT-DOMINATED
(consensus flaw -> prune; disagreement/both-ok -> reframe) — the principle
the probe battery actually validated (fact #88), robust to bias
miscalibration, and reframe is recoverable while prune is terminal.

**E3 live re-run (consensus rule):** both cases disagreement -> informed
reframe. The 4B generated genuine alternative logic processes:
- genuine_flaw -> "analyze the vibration's frequency spectrum (motor PWM
  noise / prop imbalance / frame resonance), apply targeted damping/
  counter-balance/isolation instead of blind mass addition"
- ambiguous -> "vectorize the vibration to distinguish rotational imbalance
  from structural resonance"
These ARE the profile's meta-debugger: "you're looking at this wrong" ->
simulate an alternative logic process. Evidence: results/e3-debugger-live.json.

M3 core DONE (debugger pool + stall detection + informed reframe + scheduler
integration). Remaining M3: auto-conflict-bundling + neurotop visualization.
Servers: Granite GPU0:8080, 9B GPU1:8081, 4B-harsh T400:8082.
chassis-pascal model transfer 60% (~8 min); code+tests already green on chassis.

## 2026-11-20 — M3 COMPLETE: auto-bundling + visualization; chassis-pascal blocker
M3 finished: MindMap.to_dict/export_json, ConflictBundler (LLM judge detects
contradictory resolved concepts -> mm.bundle, never-exclude), display/mindmap.html
(self-contained force-directed SVG viewer: nodes colored by status, typed edges,
hover tooltips), scripts/visualize.py (live fleet + debugger + auto-bundle +
render). 65 TDD tests green.
LIVE RENDER (Granite ideation + 9B sim + 4B/Granite debugger, drone, N=8):
6 ticks, 7 resolved / 1 pruned / 0 conflict-bundles (the 7 concepts complementary,
not contradictory), 197.2s. Output: results/mindmap.html (64KB) + mindmap.json.
M3 core + bundling + visualization DONE. Roadmap M3 complete.

**chassis-pascal BLOCKER (honest):** ollama import (ollama create FROM gguf) FAILED:
"failed to validate GGUF with llama-quantize without compatibility patches:
llama-quantize failed exit status 1". ollama 0.34.0's bundled llama.cpp cannot
validate the newer-arch GGUFs (qwen35 GDN, granitehybrid MoE) on import. ollama
RUNS its existing older-arch models (lfm2.5:8b 100% GPU verified) but cannot
IMPORT these. Models transferred fine; the import path is blocked.
PATH FORWARD: build llama-server for sm_61 (faithful LlamaServerBackend) —
cross-build locally (toolkit+cmake present) targeting CMAKE_CUDA_ARCHITECTURES=61,
ship binaries + CUDA runtime libs to chassis-pascal; OR install cmake+toolkit on
chassis-pascal and build natively (cuda-home-toolkit-builds recipe). The ollama fast
path is closed for these models; sm_61 llama-server is the rigorous route.

## 2026-11-20 — chassis-pascal PASCAL FLEET SUCCESS (cross-chassis validated)
sm_61 llama-server cross-built on chassis-main, shipped to chassis-pascal, fleet runs on
4x TITAN X Pascal. RESULT: 8 threads, 6 ticks, 5 resolved / 3 pruned, 13930
tok, 322.8s (vs 195.7s chassis-main — Pascal ~20 t/s 9B vs 81 Turing, FP32 path).
Concurrent braiding confirmed (8 ideation -> 4 simulation). Resolved concepts
sound drone engineering (dynamic balancing + damping + electrical filtering;
prop balance via automotive crankshaft analogy). Evidence:
results/e2c-pascal-chassis-pascal.json. SynthMind now validated on BOTH chassis.

**Deployment lessons (the honest debugging chain):**
1. ollama fast path CLOSED: ollama 0.34.0 create-from-GGUF fails validation on
   newer archs (qwen35 GDN, granitehybrid MoE) — "llama-quantize failed".
   ollama runs its older models but can't import these. -> sm_61 llama-server.
2. Cross-build sm_61: cmake -DCMAKE_CUDA_COMPILER=~/cuda-12.9/bin/nvcc (nvcc
   not auto-detected), -DCMAKE_CUDA_ARCHITECTURES=61, GGML_CUDA=ON, toolkit
   rpath/link flags per cuda-home-toolkit-builds. Build OK, sm_61 in binary.
3. **SIGILL on chassis-pascal (CPU, not GPU):** -march=native built on local i9
   (AVX2/FMA/BMI2); chassis-pascal i7-4820K Ivy Bridge has AVX/F16C only -> illegal
   instruction at startup. FIX: -DGGML_NATIVE=OFF -DGGML_AVX=ON -DGGML_F16C=ON
   -DGGML_AVX2=OFF -DGGML_FMA=OFF -DGGML_BMI2=OFF -DGGML_AVX512=OFF. Rebuild
   CPU backend (-mf16c -mavx), re-ship. Cross-host builds MUST target the
   destination CPU ISA, not the build host's.
4. CUDA runtime libs are SYMLINKS: rsync -az copies links not targets ->
   dangling. Ship with rsync -aL (dereference): libcudart.so.12 (741KB),
   libcublas.so.12 (105MB), libcublasLt.so.12 (749MB). libcuda.so.1 is the
   driver (already on dest, don't ship). Launch with LD_LIBRARY_PATH (the
   absolute build-host rpath doesn't resolve on dest).
5. sm_61 kernels EXECUTE on Pascal driver 550: Granite GPU0 5152MiB, 9B GPU1
   6136MiB loaded, GPU1 70% util generating, zero "no kernel image" errors.

## 2026-11-21 — Native chassis-pascal mental map on the display + bundler 400 root cause
Mental Map viewer launched on chassis-pascal's desktop (firefox-esr, DISPLAY :0,
file://~/mindmap.html) — verified by screenshot. NATIVE map from a
safe 2-GPU fleet (Granite ideation GPU0 16 slots + 9B simulation GPU1 8 slots,
GPU2/3 idle): 24 threads, 17 resolved / 7 pruned, 41020 tok, 594s. Power logged
to disk throughout (peak GPU0 ~181W, GPU1 ~247W; ~430W combined, well within
the 1500W PSU). Header: "24 threads · 0 edges · resolved 17 · pruned 7".

**Bundler 400 ROOT CAUSE (fixed):** conflict-detection prompt shipped the FULL
resolved concepts (10381 + 5528 chars ~ 4322 tokens) which exceeded the 9B
server's PER-SLOT context (4096 tok = -c 32768 / --parallel 8) -> llama-server
send_error "request exceeds available context size" -> HTTP 400. FIX:
CONCEPT_MAX_CHARS=800 bound in ConflictBundler.conflicts (TDD). Re-ran bundling
offline (no fleet re-run): 136 pairs, 0 errors, 0 conflicts -> the 17 resolved
drone-fix concepts are COMPLEMENTARY, not contradictory, so 0 edges is the
genuine result. Bundling is O(n^2) judge calls; parallelized (semaphore 4) for
the offline pass. Scripts: native_map.py, offline_bundle.py.

## 2026-11-21 — #1 Render the braid: DONE (bug found + fixed)
Added per-thread phase-history tracking (ResidentThread.history, seeded on add,
appended in phases.advance; exported in to_dict; TDD tests/test_history.py).
Rewrote display/mindmap.html as a BRAID viewer: one horizontal lane per thread,
phase nodes left-to-right (SEED/WIREFRAME/SIMULATE/RESOLVE/PRUNE), phase-edge
connectors, status ring on the terminal node, cross-thread edges as arcs,
phases+status legend, ?live auto-reload hook.
BUG (found via in-browser error trap): `const top=64` collided with the
non-configurable window.top global -> SyntaxError killed the whole script block
(blank canvas; Node shim masked it, no window.top). FIX: renamed to yTop.
Verified headless: 24 lanes, 74 phase transitions, header "24 threads · 0 cross
edges · resolved 14 · pruned 10 · bundled 0 · 74 phase transitions".

## 2026-11-21 — #2 live mode + #3 M4 eval sheet
#2 LIVE: scripts/live_map.py runs the fleet while a monitor thread re-renders
~/mindmap.html every 4s (atomic tmp+replace); the viewer's ?live hook
auto-reloads. VERIFIED on the chassis-pascal desktop (firefox kiosk + xdotool raise;
the FF window kept coming up 1x1 — fixed by installing xdotool and forcing
activate/raise/move/size). Live run FINAL: 24 threads, 19 resolved / 5 pruned,
38781 tok. The display shows the braided map evolving in real time.
#3 M4: scripts/eval_sheet.py renders the run's per-thread reasoning
(SEED idea -> WIREFRAME model -> SIMULATE verdict/reason -> RESOLVE concept)
into results/eval-sheet.html with a 1-5 rubric on GodGuy's profile dimensions
(divergent breadth, cross-domain analogy, simulative rigor, convergence
discipline, overall voice). Awaiting GodGuy's scores.

## 2026-11-21 — M5: align the prune path with GodGuy's logic chain
M4 finding (GodGuy): RESOLVED runs match his chain (premise>logic>simple sim>
fine tune>higher-res sim>knowledge/experience test>output); PRUNED runs do NOT —
the code pruned on the FIRST flawed simple-simulation, skipping fine-tune ->
higher-res re-sim -> test. FIX (M5): step_thread + run_lifecycle now route
"flawed" through the SAME fine-tune loop as "uncertain" (stall_count++, debugger
knowledge/experience test on stall, reframe -> WIREFRAME -> higher-res SIMULATE);
prune only after max_reframes exhausted or debugger consensus flaw. TDD: 73 green
(new tests: flawed->fine-tune->resolve, flawed->exhaust->prune; pruned history now
SEED>WIREFRAME>SIMULATE>WIREFRAME>SIMULATE>PRUNE). Fact #98 records the chain.

## 2026-11-21 — Adaptive scaling wired + validated (Eco/Dynamic/Legion)
GodGuy's spec: first run benchmarks thermals/power/components/backend speed,
then three modes. The probe/plan module already existed; added the missing
runner + fixes:
- scripts/scaled_map.py <eco|dynamic|legion> executes the plan against the
  cuda (:8080/:8081) or cpu (:9080/:9081) backends, applies the ECO power cap,
  and in DYNAMIC runs a governor thread that re-probes load/thermals every 20s
  and rescales the live ActivePool slot caps.
- tests: bench port injectable (deterministic dead-backend test).
- scaling._gpus handles "[N/A]" power/temp (the T400 was being dropped) -> now
  sees all 3 cards.
Live on chassis-main (88t, 2x 2080Ti + T400): ECO neurons=8 ide=8/11t sim=4/11t
cuda:0 cap=100 -> 5 resolved/3 pruned, 13097 tok, 439.6s, cap applied.
DYNAMIC neurons=29 (factor 0.933) / LEGION neurons=88 ide=88 sim=22 cuda:all.
85 tests green. Commit 645beb6.
