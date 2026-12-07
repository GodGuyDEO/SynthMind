from synthmind.prompts import extract_tag, phase_messages, PHASE_SYSTEM, TAGS, system_prompt


def test_extract_tag_last_occurrence():
    text = "reasoning...\nIDEA: first guess\nmore reasoning\nIDEA: balance shaft analogy"
    assert extract_tag(text, "IDEA") == "balance shaft analogy"


def test_extract_tag_missing_returns_none():
    assert extract_tag("no tag here", "IDEA") is None


def test_extract_tag_case_insensitive():
    assert extract_tag("verdict: viable", "VERDICT") == "viable"


def test_phase_messages_have_system_and_problem():
    for phase in ("SEED", "WIREFRAME", "SIMULATE", "RESOLVE"):
        msgs = phase_messages(phase, "engine vibration", "prior content")
        assert msgs[0]["role"] == "system"
        assert msgs[0]["content"] == system_prompt(phase)
        assert "engine vibration" in msgs[1]["content"]
        assert "prior content" in msgs[1]["content"]
        assert TAGS[phase] in PHASE_SYSTEM[phase]


def test_bound_content_preserves_head_and_tail():
    from synthmind.prompts import bound_content, CONTENT_MAX_CHARS
    long = "HEAD_" + "x" * 100 + "_TAIL"
    long = long * 200  # well over the limit
    out = bound_content(long)
    assert len(out) <= CONTENT_MAX_CHARS + 40
    assert out.startswith("HEAD_")
    assert out.endswith("_TAIL")


def test_bound_content_short_passthrough():
    from synthmind.prompts import bound_content
    assert bound_content("short") == "short"


def test_fleet_identity_is_opt_in(monkeypatch):
    from synthmind.prompts import system_prompt, FLEET_IDENTITY
    monkeypatch.setenv("SM_FLEET_IDENTITY", "control")
    assert system_prompt("SIMULATE") == PHASE_SYSTEM["SIMULATE"]
    monkeypatch.setenv("SM_FLEET_IDENTITY", "1")
    out = system_prompt("SIMULATE")
    assert out.startswith(PHASE_SYSTEM["SIMULATE"])
    assert "one of many workers" in out
    # the required final-line discipline must survive the addition
    assert "VERDICT:" in out
    monkeypatch.delenv("SM_FLEET_IDENTITY")
    monkeypatch.delenv("SM_PROMPT_ARM", raising=False)
    assert "one of many workers" in system_prompt("SIMULATE")  # new default


def test_terse_only_arm_has_no_group_narrative(monkeypatch):
    from synthmind.prompts import system_prompt, TERSE_ONLY
    monkeypatch.setenv("SM_FLEET_IDENTITY", "terse")
    out = system_prompt("SIMULATE")
    assert out == PHASE_SYSTEM["SIMULATE"] + TERSE_ONLY
    assert "larger mind" not in out
    assert "completed contribution" not in out


def test_phase_messages_embeds_bounded_trace():
    from synthmind.prompts import phase_messages
    msgs = phase_messages("SIMULATE", "p", "z" * 9000)
    assert len(msgs[1]["content"]) < 5000


def test_no_objective_by_default_so_measured_batteries_are_unchanged(monkeypatch):
    """Default-off is the whole point: every battery measured so far keeps its
    exact prompt."""
    monkeypatch.delenv("SM_OBJECTIVE", raising=False)
    for phase in ("SEED", "WIREFRAME", "SIMULATE", "RESOLVE"):
        assert "HOW THIS IS SCORED" not in system_prompt(phase)


def test_objective_is_stated_in_the_system_prompt(monkeypatch):
    monkeypatch.setenv("SM_OBJECTIVE",
                       "deliberately-flawed designs must be correctly rejected")
    out = system_prompt("SIMULATE")
    assert "HOW THIS IS SCORED" in out
    assert "deliberately-flawed designs must be correctly rejected" in out
    # phase discipline and fleet identity must both survive
    assert "VERDICT:" in out
    assert "one of many workers" in out


def test_objective_can_be_pinned_explicitly_overriding_the_env(monkeypatch):
    monkeypatch.setenv("SM_OBJECTIVE", "env value")
    assert "env value" not in system_prompt("SEED", objective="pinned")
    assert "pinned" in system_prompt("SEED", objective="pinned")


def test_empty_objective_adds_nothing(monkeypatch):
    monkeypatch.setenv("SM_OBJECTIVE", "   ")
    assert system_prompt("SIMULATE") == system_prompt("SIMULATE", objective="")
