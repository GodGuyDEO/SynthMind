"""Adaptive scaling: probe the host once (components, thermals, power, load,
backend speed), then plan a fleet for the requested mode.

Modes (GodGuy, 2026-11-21):
  ECO     — low neuron / model count, capped power, quiet.
  DYNAMIC — adjusts neuron count and thread split to live load + thermals.
  LEGION  — every core, every GPU, max neurons; the whole system for the run.

The probe is best-effort: a missing sensor or GPU never raises, it degrades
the profile. Backend benchmarking is optional (bench_backends=[...]) so the
probe stays cheap; pass candidate (model, device) pairs to rank them.
"""
from dataclasses import dataclass, field, asdict
from enum import Enum
import json, os, subprocess


class Mode(str, Enum):
    ECO = "eco"
    DYNAMIC = "dynamic"
    LEGION = "legion"


@dataclass
class GPU:
    index: int
    name: str = ""
    mem_mib: int = 0
    util: int = 0
    power_w: float = 0.0
    temp_c: float = 0.0


@dataclass
class BackendScore:
    model: str
    device: str          # "cpu" | "cuda:0" | ...
    tok_s: float = 0.0
    prompt_ms: float = 0.0


@dataclass
class SystemProfile:
    host: str = ""
    cpu_model: str = ""
    cpu_threads: int = 1
    ram_gb: float = 0.0
    gpus: list = field(default_factory=list)
    package_temp_c: float = 0.0
    load1: float = 0.0
    backends: list = field(default_factory=list)
    notes: list = field(default_factory=list)

    def to_dict(self):
        d = asdict(self)
        d["gpus"] = [asdict(g) for g in self.gpus]
        d["backends"] = [asdict(b) for b in self.backends]
        return d

    def save(self, path):
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)


@dataclass
class FleetPlan:
    mode: str
    n_threads: int
    ideation_slots: int
    simulation_slots: int
    ideation_threads: int
    simulation_threads: int
    device: str
    model_pref: str
    power_cap_w: object = None
    notes: list = field(default_factory=list)

    def to_dict(self):
        return asdict(self)


def _run(cmd, timeout=10):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True,
                              timeout=timeout).stdout
    except Exception:
        return ""


def _num(x, cast=float, default=0.0):
    try:
        return cast(float(x))
    except (TypeError, ValueError):
        return default


def _gpus():
    out = _run("nvidia-smi --query-gpu=index,name,memory.used,utilization.gpu,"
               "power.draw,temperature.gpu --format=csv,noheader,nounits")
    gpus = []
    for line in out.splitlines():
        parts = [x.strip() for x in line.split(",")]
        if len(parts) < 6:
            continue
        try:
            gpus.append(GPU(index=int(parts[0]), name=parts[1],
                            mem_mib=_num(parts[2], int, 0),
                            util=_num(parts[3], int, 0),
                            power_w=_num(parts[4]), temp_c=_num(parts[5])))
        except ValueError:
            continue
    return gpus


def _package_temp():
    # Prefer sensors(1), fall back to /sys thermal zones (_package_ / k10temp).
    out = _run("sensors 2>/dev/null | grep -m1 'Package id 0'")
    if out:
        try:
            return float(out.split("+")[1].split("°")[0])
        except (IndexError, ValueError):
            pass
    for zone in ("/sys/class/thermal/thermal_zone0/temp",):
        try:
            return int(open(zone).read().strip()) / 1000.0
        except Exception:
            pass
    return 0.0


def probe_system(bench_backends=None, bench_port=9080):
    """Best-effort host fingerprint. bench_backends: list of
    (model_label, device) to time a short generation on; requires a running
    backend per device (the probe only measures, it does not launch servers)."""
    p = SystemProfile()
    p.host = _run("hostname").strip() or os.uname().nodename
    for line in _run("lscpu").splitlines():
        if line.startswith("Model name:"):
            p.cpu_model = line.split(":", 1)[1].strip()
        elif line.startswith("CPU(s):") and p.cpu_threads == 1:
            try:
                p.cpu_threads = int(line.split(":")[1])
            except ValueError:
                pass
    mem = _run("free -m | awk '/^Mem:/{print $2}'").strip()
    if mem.isdigit():
        p.ram_gb = round(int(mem) / 1024.0, 1)
    p.gpus = _gpus()
    p.package_temp_c = _package_temp()
    try:
        p.load1 = float(open("/proc/loadavg").read().split()[0])
    except Exception:
        pass
    for label, device in (bench_backends or []):
        p.backends.append(_bench(label, device, port=bench_port))
    if not p.gpus:
        p.notes.append("no NVIDIA GPU detected — CPU-only backends")
    return p


def _bench(label, device, prompt="Explain resonance in one sentence.",
           max_tokens=64, port=9080):
    """Time one short generation against a running llama-server; returns a
    BackendScore (0.0 tok/s if the backend is unreachable)."""
    import urllib.request
    payload = {"messages": [{"role": "user", "content": prompt}],
               "max_tokens": max_tokens, "temperature": 0.0, "stream": False}
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    import time
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            body = json.loads(r.read())
        dt = time.monotonic() - t0
        n = body.get("usage", {}).get("completion_tokens", 0)
        return BackendScore(model=label, device=device,
                            tok_s=round(n / dt, 2) if dt else 0.0,
                            prompt_ms=round(dt * 1000, 1))
    except Exception:
        return BackendScore(model=label, device=device, tok_s=0.0)


def dynamic_factor(load1, cpu_threads, temp_c):
    """1.0 when idle and cool; shrinks under external load and heat.
    This is the DYNAMIC mode's throttle — the same thermals data Legion
    ignores and Eco never reaches."""
    f = 1.0
    if cpu_threads:
        f *= max(0.25, 1.0 - (load1 / cpu_threads) * 0.9)
    if temp_c:
        if temp_c >= 85:
            f *= 0.2
        elif temp_c >= 75:
            f *= 0.5
        elif temp_c >= 65:
            f *= 0.75
    return round(max(0.2, min(1.0, f)), 3)


def plan(profile, mode):
    """Map a SystemProfile + Mode to a concrete FleetPlan."""
    cpu = max(1, profile.cpu_threads)
    gpu = bool(profile.gpus)
    mode = Mode(mode)
    notes = []
    if mode is Mode.ECO:
        n = min(8, cpu)
        ide = min(8, cpu)
        sim = min(4, cpu)
        it = max(2, cpu // 8)
        st = max(2, cpu // 8)
        device = "cuda:0" if gpu else "cpu"
        cap = 100 if gpu else None
        pref = "smallest"
        notes.append("eco: minimal neurons, capped power, quiet")
    elif mode is Mode.LEGION:
        n = max(32, cpu)
        ide = max(64, cpu)
        sim = max(16, cpu // 4)
        it = max(2, cpu // 2)
        st = max(2, cpu - it)
        device = "cuda:all" if gpu else "cpu"
        cap = None
        pref = "best"
        notes.append("legion: every core, every GPU, max neurons")
    else:  # DYNAMIC
        f = dynamic_factor(profile.load1, cpu, profile.package_temp_c)
        base = min(32, cpu)
        n = max(8, int(base * f))
        ide = max(8, int(min(64, cpu) * f))
        sim = max(4, int(min(16, cpu // 4) * f))
        it = max(2, int((cpu // 2) * f))
        st = max(2, cpu - it)
        device = "cuda:0" if gpu else "cpu"
        cap = None if f > 0.7 else (150 if gpu else None)
        pref = "best"
        notes.append(f"dynamic: factor={f} load1={profile.load1} "
                     f"temp={profile.package_temp_c}°C")
    return FleetPlan(mode=mode.value, n_threads=n, ideation_slots=ide,
                     simulation_slots=sim, ideation_threads=it,
                     simulation_threads=st, device=device, model_pref=pref,
                     power_cap_w=cap, notes=notes)
