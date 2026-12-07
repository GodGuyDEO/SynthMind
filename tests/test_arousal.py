from synthmind.arousal import active_budget


def test_quiet_vs_music_scaling():
    assert active_budget(0.0, slots=24) == 6    # quiet: few active
    assert active_budget(1.0, slots=24) == 24   # music: max active
    assert active_budget(0.5, slots=24) == 15


def test_bounds_and_clamping():
    assert active_budget(-1.0, slots=24) == 6
    assert active_budget(2.0, slots=24) == 24
    assert active_budget(0.0, slots=1) == 1     # never zero — mind runs
