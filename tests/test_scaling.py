"""TDD for the adaptive scaling layer (probe -> plan -> Eco/Dynamic/Legion)."""
from synthmind.scaling import (Mode, SystemProfile, GPU, dynamic_factor, plan,
                               probe_system)


def _prof(cpu=16, gpus=0, load=0.0, temp=0.0):
    return SystemProfile(cpu_threads=cpu, ram_gb=64.0,
                         gpus=[GPU(index=i) for i in range(gpus)],
                         package_temp_c=temp, load1=load)


def test_eco_is_minimal_and_capped():
    p = plan(_prof(cpu=16, gpus=1), Mode.ECO)
    assert p.n_threads <= 8
    assert p.ideation_slots <= 8 and p.simulation_slots <= 4
    assert p.power_cap_w == 100
    assert p.ideation_threads == 2   # 16 // 8


def test_eco_has_no_gpu_cap_on_cpu():
    p = plan(_prof(cpu=16, gpus=0), Mode.ECO)
    assert p.device == "cpu"
    assert p.power_cap_w is None


def test_legion_takes_everything():
    p = plan(_prof(cpu=16, gpus=4), Mode.LEGION)
    assert p.n_threads >= 32
    assert p.ideation_slots >= 64
    assert p.ideation_threads + p.simulation_threads == 16
    assert p.device == "cuda:all"
    assert p.power_cap_w is None


def test_dynamic_full_when_idle_and_cool():
    p = plan(_prof(cpu=16, gpus=0, load=0.0, temp=0.0), Mode.DYNAMIC)
    assert p.n_threads == 16
    assert p.power_cap_w is None


def test_dynamic_throttles_on_heat():
    cool = plan(_prof(cpu=16, gpus=0, load=0.0, temp=0.0), Mode.DYNAMIC)
    hot = plan(_prof(cpu=16, gpus=0, load=0.0, temp=90.0), Mode.DYNAMIC)
    assert hot.n_threads < cool.n_threads
    assert hot.power_cap_w is None   # cpu-only -> no cap to apply
    assert "factor=" in hot.notes[0]


def test_dynamic_throttles_on_load_and_caps_gpu():
    cool = plan(_prof(cpu=16, gpus=1, load=0.0, temp=0.0), Mode.DYNAMIC)
    busy = plan(_prof(cpu=16, gpus=1, load=16.0, temp=0.0), Mode.DYNAMIC)
    assert busy.n_threads < cool.n_threads
    assert busy.power_cap_w == 150


def test_dynamic_factor_bounds():
    assert dynamic_factor(0, 16, 0) == 1.0
    assert dynamic_factor(0, 16, 90) <= 0.25
    assert 0.2 <= dynamic_factor(100, 16, 100) <= 1.0


def test_probe_is_best_effort_and_no_gpu_is_cpu():
    p = probe_system()
    assert p.cpu_threads >= 1
    if not p.gpus:
        assert any("CPU-only" in n for n in p.notes)
    d = p.to_dict()
    assert {"host", "cpu_model", "cpu_threads", "ram_gb", "gpus",
            "package_temp_c", "load1", "backends", "notes"} <= set(d)


def test_probe_bench_marks_dead_backend_zero():
    # 59999 is reserved/closed — deterministic regardless of what's running
    p = probe_system(bench_backends=[("ghost-model", "cpu")], bench_port=59999)
    assert len(p.backends) == 1
    assert p.backends[0].tok_s == 0.0   # nothing listening on that port
