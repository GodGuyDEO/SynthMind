from synthmind.prompts import extract_tag, PHASE_SYSTEM


def test_inline_midtext_tag():
    assert extract_tag("reasoning here. IDEA: balance shaft analogy", "IDEA") == "balance shaft analogy"


def test_markdown_bold_tag():
    assert extract_tag("**IDEA:** balance shaft", "IDEA") == "balance shaft"
    assert extract_tag("**VERDICT:** viable", "VERDICT") == "viable"


def test_last_occurrence_wins():
    assert extract_tag("IDEA: first\nIDEA: second", "IDEA") == "second"


def test_bare_tag_without_colon_returns_none():
    assert extract_tag("some reasoning then IDEA", "IDEA") is None


def test_case_insensitive():
    assert extract_tag("idea: x", "IDEA") == "x"


def test_prompts_enforce_final_line_tag():
    for phase, sysmsg in PHASE_SYSTEM.items():
        assert "VERY LAST line" in sysmsg


def test_seed_guides_toward_standard_viable_fix():
    assert "standard" in PHASE_SYSTEM["SEED"].lower()
