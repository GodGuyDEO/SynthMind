#!/usr/bin/env python3
"""Run a Mental Map at a scaling mode: eco | dynamic | legion.

First run probes the host (components, thermals, power, load, backend speed)
and plans the fleet; the runner then executes that plan. In DYNAMIC mode a
governor thread re-probes load/thermals and rescales the live slot pool.

Usage: scaled_map.py [eco|dynamic|legion] [n_neurons_override]
Backends are expected on :8080/:8081 (cuda) or :9080/:9081 (cpu).
"""
import asyncio, os, sys, json, time, threading
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.expanduser("~/NeuroWeaver"))
from neuroweaver.backend import LlamaServerBackend
from synthmind.mindmap import MindMap
from synthmind.fleet import RoleFleet, BackendPool
from synthmind.fleet_scheduler import ActivePool, FleetScheduler
from synthmind.scaling import Mode, plan, probe_system
from synthmind.manifest import build as build_manifest, probe_backend
from synthmind.prompts import prompt_arm, stated_objective
from synthmind.refusals import counts as refusal_counts

PROBLEM = ("A multirotor drone vibrates at hover throttle, blurring the camera feed. "
           "Diagnose the cause and propose a fix via cross-domain analogy.")
_raw = sys.argv[1:]
_pi = None
for _i, _a in enumerate(_raw):
    if _a == "--problem":
        _pi = _i
    elif _a.startswith("--problem="):
        PROBLEM = _a.split("=", 1)[1]
if _pi is not None and _pi + 1 < len(_raw):
    PROBLEM = _raw[_pi + 1]
_skip = {_pi, _pi + 1} if _pi is not None else set()
_mode_arg = [a for i, a in enumerate(_raw)
             if not a.startswith("--") and i not in _skip]
MODE = Mode(_mode_arg[0]) if _mode_arg else Mode.DYNAMIC
N_OVERRIDE = int(_mode_arg[1]) if len(_mode_arg) > 1 else None
HETERO = "--hetero" in sys.argv
AUDIT = None
for _a in sys.argv[1:]:
    if _a == "--audit":
        AUDIT = [8082, 8080]          # harsh 4B, lenient Granite
    elif _a.startswith("--audit="):
        AUDIT = [int(x) for x in _a.split("=", 1)[1].split(",")]
GATE = "--gate" in sys.argv
MAX_REFRAMES = 1
DEBUG = None
for _a in sys.argv[1:]:
    if _a.startswith("--max-reframes="):
        MAX_REFRAMES = int(_a.split("=", 1)[1])
    elif _a.startswith("--debug="):
        DEBUG = [int(x) for x in _a.split("=", 1)[1].split(",")]
    elif _a == "--debug":
        DEBUG = [8082, 8080]
BATTERY = None
ONLY = None
for _a in sys.argv[1:]:
    if _a.startswith("--battery="):
        BATTERY = _a.split("=", 1)[1]
    elif _a == "--battery":
        BATTERY = "problems/battery.json"
    elif _a.startswith("--only="):
        ONLY = _a.split("=", 1)[1]
INCUBATE = 0
for _a in sys.argv[1:]:
    if _a.startswith("--incubate="):
        INCUBATE = int(_a.split("=", 1)[1])


def endpoints(device):
    if OLLAMA:
        return (OLLAMA["port"], OLLAMA["port"])
    if device.startswith("cuda"):
        # SM_IDE_PORT / SM_SIM_PORT let a host A/B one role without touching
        # the fleet: same code path, a different model behind the port.
        return (int(os.environ.get("SM_IDE_PORT", "8080")),
                int(os.environ.get("SM_SIM_PORT", "8081")))
    return (9080, 9081)


def _m(role):
    return OLLAMA[role] if OLLAMA else None


def _probe_backends():
    """What each role's server is actually serving, as (by_role, by_port).

    In llama.cpp mode the fleet is addressed by PORT only, so before this a
    result file could not say which weights produced it - and model choice is
    the axis that moved 22 of 34 measured points. The servers report their
    loaded GGUF through /v1/models; when that path is local we hash it.
    """
    ports = {"ideation": int(os.environ.get("SM_IDE_PORT", "8080")),
             "simulation": int(os.environ.get("SM_SIM_PORT", "8081")),
             "harsh": AUDIT[0] if AUDIT else None,
             "lenient": AUDIT[1] if AUDIT else None}
    by_port, by_role = {}, {}
    for role, p in ports.items():
        if p is None:
            continue
        if str(p) not in by_port:
            by_port[str(p)] = probe_backend(p)
        by_role[role] = by_port[str(p)]
    return by_role, by_port


# --ollama: a host with no llama.cpp build serves everything through ollama's
# OpenAI-compatible /v1. Same code path, one extra payload field ("model").
# Role -> model is per host via SM_OLLAMA_*: a host's models differ, and the
# wrong ones either never terminate (runaway thinking models) or cannot be
# served at all (an ollama too old for the architecture).
_OLLAMA_DEFAULTS = {"port": "11434", "ideation": "sm-ideation:latest",
                    "simulation": "sm-simulation:latest",
                    "harsh": "sm-debugger-harsh:latest",
                    "lenient": "sm-ideation:latest"}
OLLAMA = None
for _a in sys.argv[1:]:
    if _a == "--ollama":
        OLLAMA = {k: os.environ.get(f"SM_OLLAMA_{k.upper()}", v)
                  for k, v in _OLLAMA_DEFAULTS.items()}
        OLLAMA["port"] = int(OLLAMA["port"])


def be(p, model=None):
    if OLLAMA:
        return LlamaServerBackend(f"http://127.0.0.1:{OLLAMA['port']}",
                                  timeout=1800, logprobs=False,
                                  extra_body={"model": model or OLLAMA["ideation"]})
    return LlamaServerBackend(f"http://127.0.0.1:{p}", timeout=1800,
                              extra_body={"chat_template_kwargs": {"enable_thinking": False}})


def _make_gate():
    from types import SimpleNamespace
    from synthmind.gate import verdict
    return SimpleNamespace(verdict=verdict)


def _speed(port, n=64, budget_s=45):
    """Coarse generation-rate weight for a backend (1..~15). Unreachable or
    slow -> 1 (never stalls the run: bounded by budget_s)."""
    import urllib.request
    try:
        body = json.dumps({"messages": [{"role": "user", "content":
                                         "Explain resonance in one sentence."}],
                           "max_tokens": n, "temperature": 0.0}).encode()
        req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",
                                     data=body, headers={"Content-Type": "application/json"})
        t0 = time.monotonic()
        with urllib.request.urlopen(req, timeout=budget_s) as r:
            d = json.load(r)
        dt = time.monotonic() - t0
        tok = d.get("usage", {}).get("completion_tokens", n)
        return max(1, int(round(tok / dt))) if dt > 0 else 1
    except Exception:
        return 1


async def main():
    prof = probe_system()
    p = plan(prof, MODE)
    gp, sp = endpoints(p.device)
    print(f"[{p.mode}] host={prof.host} {prof.cpu_threads}t {prof.ram_gb}GB "
          f"gpus={len(prof.gpus)} temp={prof.package_temp_c}C load={prof.load1}", flush=True)
    print(f"[{p.mode}] neurons={p.n_threads} ideation={p.ideation_slots}/{p.ideation_threads}t "
          f"simulation={p.simulation_slots}/{p.simulation_threads}t device={p.device} "
          f"cap={p.power_cap_w} model={p.model_pref}", flush=True)
    for n in p.notes:
        print("   -", n, flush=True)
    if p.power_cap_w:
        os.system(f"for i in 0 1 2 3; do sudo nvidia-smi -i $i -pl {p.power_cap_w} >/dev/null 2>&1; done")
        print(f"   applied power cap {p.power_cap_w}W", flush=True)

    n = N_OVERRIDE or p.n_threads
    if HETERO and not OLLAMA:
        # one fleet sharded across every backend, weighted by measured speed so
        # a slow CPU leg gets a small share instead of gating the fast GPUs
        ide_ports, sim_ports = [8080, 8082, 9080], [8081, 9081]
        ide_w = [_speed(p) for p in ide_ports]
        sim_w = [_speed(p) for p in sim_ports]
        ide = BackendPool([be(p) for p in ide_ports], ide_w)
        sim = BackendPool([be(p) for p in sim_ports], sim_w)
        print(f"[hetero] ideation {list(zip(ide_ports, ide_w))} | "
              f"simulation {list(zip(sim_ports, sim_w))}", flush=True)
    else:
        ide, sim = be(gp, _m("ideation")), be(sp, _m("simulation"))
    mm = MindMap()
    battery = []
    if BATTERY:
        with open(os.path.join(ROOT, BATTERY)) as f:
            battery = json.load(f)
        if ONLY:
            battery = [q for q in battery if q["id"] == ONLY]
            if not battery:
                raise SystemExit(f"--only={ONLY}: no such question in {BATTERY}")
        print(f"[battery] {len(battery)} questions, round-robin over {n} neurons",
              flush=True)
    for i in range(n):
        if battery:
            q = battery[i % len(battery)]
            tid = mm.add(q["problem"], problem=q["problem"])
            mm.get(tid).meta["problem_id"] = q["id"]
            mm.get(tid).meta["domain"] = q.get("domain", "?")
            mm.get(tid).meta["quantitative"] = bool(q.get("quantitative"))
        else:
            # label the thread with what it was actually asked, not a hardcoded
            # example: a results file that says 'drone hover vibration' while the
            # prompt was something else misleads whoever reads it next
            mm.add(PROBLEM, problem=PROBLEM)
    auditor = None
    if AUDIT:
        # M6: bias-paired prune-gate auditor (harsh, lenient) on fast devices
        from synthmind.auditor import AuditPool
        auditor = AuditPool(be(AUDIT[0], _m("harsh")), be(AUDIT[1], _m("lenient")),
                            max_concurrent=2)
        print(f"[audit] prune-gate auditor harsh={AUDIT[0]} lenient={AUDIT[1]}",
              flush=True)
    debugger = None
    if DEBUG:
        from synthmind.debugger import DebuggerPool
        debugger = DebuggerPool(be(DEBUG[0], _m("harsh")), be(DEBUG[1], _m("lenient")))
        print(f"[debug] meta-debugger harsh={DEBUG[0]} lenient={DEBUG[1]}", flush=True)
    pool = ActivePool({"ideation": p.ideation_slots, "simulation": p.simulation_slots})
    sched = FleetScheduler(mm, RoleFleet(ide, sim), pool, PROBLEM, arousal=0.6,
                           max_reframes=MAX_REFRAMES, seed=100, temperature=0.85,
                           auditor=auditor, debugger=debugger, incubate=INCUBATE,
                           gate=_make_gate() if GATE else None)

    stop = False

    def governor():
        while not stop:
            time.sleep(20)
            if MODE is not Mode.DYNAMIC:
                return
            pr = probe_system()
            p2 = plan(pr, MODE)
            pool.caps["ideation"] = max(1, p2.ideation_slots)
            pool.caps["simulation"] = max(1, p2.simulation_slots)
            print(f"  [governor] temp={pr.package_temp_c}C load={pr.load1} "
                  f"-> ide={p2.ideation_slots} sim={p2.simulation_slots}", flush=True)

    if MODE is Mode.DYNAMIC:
        threading.Thread(target=governor, daemon=True).start()

    T0 = time.monotonic()
    while sched.ticks < 300:
        tt = time.monotonic(); k = await sched.tick(); dt = time.monotonic() - tt
        if k == 0:
            if not mm.by_status("suspended"):
                break
            sched.ticks += 1
            print(f"  tick {sched.ticks}: incubation "
                  f"(suspended={len(mm.by_status('suspended'))})", flush=True)
            continue
        print(f"  tick {sched.ticks}: {k} concurrent, {dt:.1f}s | "
              f"resolved={len(mm.by_status('resolved'))} pruned={len(mm.by_status('pruned'))}",
              flush=True)
    stop = True
    wall = time.monotonic() - T0
    s = sched.summary(); tok = sum(t.tokens_spent for t in mm._threads.values())
    print(f"SCALED FINAL mode={p.mode} ticks={s['ticks']} resolved={len(s['resolved'])} "
          f"pruned={len(s['pruned'])} tok={tok} wall={wall:.1f}s", flush=True)
    if auditor is not None:
        audits = [t for t in mm._threads.values() if t.meta.get("audit")]
        rescued = [t for t in audits if t.meta["audit"].get("decision") == "rescue"]
        print(f"AUDIT audits={len(audits)} rescued={len(rescued)} "
              f"confirmed_prune={len(audits) - len(rescued)}", flush=True)
        rc = refusal_counts(mm._threads.values())
        print(f"REFUSALS gate={rc['audited']} overturned={rc['overturned']} "
              f"(final: flawed={rc['flawed']} unsound={rc['unsound']}) "
              f"rate={'n/a' if rc['rate'] is None else format(rc['rate'], '.0%')}",
              flush=True)
    _tag = f"{p.mode}-audit" if auditor is not None else p.mode
    if _pi is not None or any(a.startswith("--problem=") for a in sys.argv[1:]):
        _tag = "selfopt"
    if BATTERY:
        # tag by SET NAME, not a constant: two different prompt sets must not
        # overwrite each other's results file
        _tag = os.path.splitext(os.path.basename(BATTERY))[0] or "battery"
    _bk_role, _bk_port = ({}, {}) if OLLAMA else _probe_backends()

    def _mn(role):
        if OLLAMA:
            return OLLAMA[role]
        return (_bk_role.get(role) or {}).get("name")

    mm.manifest = build_manifest(
        sys.argv[1:], {
            "fleet_mode": p.mode,
            "ideation": _mn("ideation"),
            "simulation": _mn("simulation"),
            "harsh": _mn("harsh"),
            "lenient": _mn("lenient"),
        }, {
            "audit": AUDIT is not None, "debug": DEBUG is not None,
            "gate": GATE, "incubate": INCUBATE, "max_reframes": MAX_REFRAMES,
            "battery": BATTERY, "ollama": bool(OLLAMA),
            "fleet_identity": bool(os.environ.get("SM_FLEET_IDENTITY")),
            "prompt_arm": prompt_arm(),
            "objective": stated_objective(),
            "budget_overrides": {k: os.environ.get(f"SM_BUDGET_{k}")
                                 for k in ("SEED", "WIREFRAME", "SIMULATE",
                                           "RESOLVE")},
        }, root=ROOT, backends=_bk_port)
    print(f"MANIFEST commit={mm.manifest['git_commit']} "
          f"gpus={len(mm.manifest['gpus'])} argv={' '.join(sys.argv[1:])}",
          flush=True)
    mm.export_json(os.path.join(ROOT, f"results/{_tag}.json"))
    print(f"wrote results/{_tag}.json", flush=True)


asyncio.run(main())
