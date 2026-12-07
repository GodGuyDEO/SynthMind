# SynthMind — portable project archive (fresh USB, 2026-11-20)

Dedicated stick for the SynthMind project: the synthetic emulation of GodGuy's
divergent/threaded/simulative cognitive profile, built on NeuroWeaver's fleet
infrastructure (Recommendation C realized).

## START HERE
**`SynthMind/docs/EVERYTHING.md`** — the complete self-contained record: the arc
(NeuroWeaver thesis -> honest falsification -> pivot), the cognitive profile as
source of truth, full architecture, every measurement, M3 bias-paired debugger,
chassis-pascal cross-chassis deployment, decisions, live state, reproduction, findings.
No conversation history needed.

Then `SynthMind/AGENT-PROJECT-PROMPT.md` (current state) and
`SynthMind/PROGRESS-LOG.md` (dated history + evidence).

## Layout
```
/mnt/usb-synthmind/
├── START-HERE.md          this file
├── SynthMind/             the living project (M3 complete, 62 tests)
│   ├── docs/EVERYTHING.md  **read first**
│   ├── synthmind/  tests/  scripts/  results/  docs/plans/
│   ├── OUTLINE.md  AGENT-PROJECT-PROMPT.md  PROGRESS-LOG.md
│   ├── SynthMind.bundle    full git history (git clone to restore)
│   └── MANIFEST.md5        checksums (md5sum -c to verify)
└── NeuroWeaver/           intact evidence record + library dependency (117 tests)
    ├── docs/prior_work_research.md  docs/experiments/m3-*  (falsification)
    ├── neuroweaver/  tests/  scripts/  results/
    ├── NeuroWeaver.bundle  MANIFEST.md5
    └── (models NOT carried — provenance + SHA256 in EVERYTHING.md §7)
```

## Status (2026-11-20)
- M2 complete: concurrent fleet braids dozens of threads, role-routed dual-GPU.
- Ideation switched LFM3 -> Granite-4.0-h-tiny (A/B: 75% vs 25% yield).
- M3 core complete: bias-paired meta-debugger, agreement-dominated decision,
  informed reframes validated live (62 tests green).
- chassis-pascal (4x TITAN X Pascal sm_61) deployed: code + 166 tests green, ollama
  cuda_v12 fast path, models transferred, fleet runner staged.

## Reproduce
SynthMind uses NeuroWeaver's venv (pytest): 
`cd ~/SynthMind && ~/NeuroWeaver/.venv/bin/python3 -m pytest tests/ -q` (62).
Restore history: `git clone SynthMind.bundle SynthMind-restored`.
Models re-fetchable via EVERYTHING.md §7 (source repos + SHA256).

## End-of-cycle rule
Update AGENT-PROJECT-PROMPT.md + append PROGRESS-LOG.md (what changed, what
failed, evidence) before finishing any dev cycle. Keep the record true.

## Writing to this stick
exFAT, root-owned -> sudo cp/tar (no -p), no symlinks, ~10 MB/s. Verify:
`cd SynthMind && md5sum -c MANIFEST.md5`. Unmount before unplugging:
`sudo umount /mnt/usb-synthmind`.
