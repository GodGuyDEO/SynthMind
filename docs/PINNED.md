# Pinned decisions

Ideas deliberately **not** built, with the evidence that deferred them and the
trigger that would reopen them. A pin is not a rejection — it is a decision with
its reasoning attached, so it never has to be re-derived from scratch.

---

## PIN-001 — a llama.cpp fork for per-thread KV / context placement

**Pinned:** 2026-11-22
**Status:** not built. Revisit only if the trigger below fires.

### Proposal
Fork llama.cpp so the serving layer understands SynthMind *threads*: a named
neuron whose KV cache persists across phases, is shareable with its bundled
siblings, and can be pinned to a chosen device/slot.

### Why it is deferred (measured, 2026-11-22)
Prefill is not the bottleneck. From the server's own perf log on `:8081`:

- prompt eval: **1,831 tok/s** (559 ms / 1,023 tokens)
- generation:  **64 tok/s** (24.0 s / 1,544 tokens)

A 28× gap. Thread traces run ~1,000 tokens while SIMULATE generates up to
4,000, so re-prefilling a trace costs ~0.56 s against ~24 s of generation —
**~2 % of the work**. `--cache-reuse 256` already absorbs most of it: a
1,210-token prompt re-evaluated in 0.06 s.

### Everything the question asked for already exists in the build

| Need | Flag |
|---|---|
| KV cache to system RAM | `-nkvo, --kv-offload` (default enabled) |
| Cheaper KV (q8_0 / q4_0) | `-ctk, --cache-type-k` / `-ctv, --cache-type-v` |
| Per-slot context sizing | `--kv-unified-per-slot N` |
| One KV buffer shared by all sequences | `--kv-unified` |
| Weights **and** KV split across GPUs | `--split-mode layer\|row\|tensor` |
| Prefix reuse across requests | `--cache-reuse`, `--cache-idle-slots` |

### The only real gap
**Thread identity.** This build has no `--save-session` / KV-persistence API,
so a thread's KV cannot survive across phases or be shared with its siblings.
That is the minimal fork worth considering — not a rewrite.

### Trigger to reopen
Any one of:
- a phase whose prefill exceeds ~20 % of its wall time (long traces, short
  generations), or
- a cross-thread KV-sharing design that needs a stable session handle, or
- a hetero fleet where per-thread device affinity measurably beats the Python
  scheduler (`FleetScheduler` / `ActivePool` / `BackendPool`).

### Maintenance cost already paid once
The sm_75 build needed a `crt/math_functions.h` patch for glibc 2.41
(cospi/sinpi noexcept conflict). A fork carries that forward indefinitely, so
the bar is correspondingly higher.

### Note on granularity
A SynthMind *neuron* is a Python-level reasoning thread, not a hardware slot.
The serving layer already multiplexes hundreds of concurrent sequences over the
GPUs; the control we want lives in the scheduler we own. Moving scheduler
policy into C++ buys control we already have.
