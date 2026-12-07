

---

## SynthMind — the synthetic mind (added 2026-11-20)

```
/mnt/usb-drive/
└── SynthMind/            the living project — GodGuy's cognitive profile emulated
    ├── docs/EVERYTHING.md   **READ THIS FIRST** — complete self-contained record
    ├── AGENT-PROJECT-PROMPT.md  current state for an agent
    ├── OUTLINE.md           spec v0 (two-tier threads, phase machine, role fleet)
    ├── PROGRESS-LOG.md      dated history + evidence + pitfalls
    ├── synthmind/           the package (stdlib only): mindmap, phases, prompts,
    │                        worker, lifecycle, step, fleet, fleet_scheduler, arousal
    ├── tests/               49 TDD tests
    ├── scripts/             demo_lifecycle.py, e2_first_thought.py, e2c_concurrent_fleet.py
    ├── results/             all live evidence (E2/E2b/E2c json/jsonl/md)
    ├── docs/plans/          M1a implementation plan
    └── SynthMind.bundle     full git history (git clone SynthMind.bundle to restore)
```

**What it is:** the pivot from NeuroWeaver. NeuroWeaver's autonomous swarm
thesis was honestly FALSIFIED (both domains, zero recoveries — see
`NeuroWeaver/docs/experiments/m3-*`). GodGuy chose to repurpose the sound fleet
infrastructure (Recommendation C) into a synthetic emulation of his own
divergent/threaded/simulative mind. The trajectory insight: the mind is a HYBRID
of cheap parallel divergence (ideation) + expensive serial convergence
(simulation); M3's falsification is the evidence FOR phase-correct token
economics (SEED 400 / WIREFRAME 800 / SIMULATE 4000 / RESOLVE 2000).

**Status (2026-11-20):** M2 COMPLETE + validated live. Concurrent FleetScheduler
braids dozens of resident threads through active KV slots, role-routed dual-GPU
(Granite-4.0-h-tiny ideation GPU0, Qwen3.5-9B simulation GPU1). Live E2c: 12
threads, 3 resolved / 9 pruned (LFM3 arm) → ideation A/B switched to Granite:
9 resolved / 3 pruned (75% vs 25% yield, fewer tokens, faster). 49 tests green.
The logic chain thinks: diverge → wireframe → simulate against physics →
prune non-viable → resolve viable.

**Ideation model DECISION:** Granite-4.0-h-tiny replaces LFM3 (A/B evidence in
EVERYTHING.md §9). Simulation gate: Qwen3.5-9B. Debugger pool (M3, pending):
Qwen3.5-4B harsh + Granite/9B lenient.

**Start here:** `SynthMind/docs/EVERYTHING.md` — the complete record (arc,
architecture, every measurement, decisions, live state, reproduction, findings).
Then `SynthMind/AGENT-PROJECT-PROMPT.md` for current state.

**Reproduce:** SynthMind uses NeuroWeaver's venv (has pytest):
`cd ~/SynthMind && ~/NeuroWeaver/.venv/bin/python3 -m pytest tests/ -q` (49).
Restore history: `git clone SynthMind.bundle SynthMind-restored`.
Models are NOT on this stick (portability) — provenance + SHA256 in
EVERYTHING.md §7; blobs at `~/NeuroWeaver/models/` on the chassis-main host.

**NeuroWeaver/** is the intact evidence record (117 tests, falsification docs,
harness, model comparisons). Its PROGRESS-LOG.md now carries the pivot + the
9B/qwen2.5 evidence + the Granite A/B decision. NeuroWeaver.bundle = full history.

**The end-of-cycle rule applies here too:** update AGENT-PROJECT-PROMPT.md and
append to PROGRESS-LOG.md (what changed, what failed, evidence) before finishing
any dev cycle. An out-of-date prompt reads as authoritative — keep it true.
