from synthmind.lifecycle import parse_verdict


def test_strips_trailing_punctuation_and_words():
    assert parse_verdict("flawed then REASON: x") == "flawed"
    assert parse_verdict("flawed. REASON: x") == "flawed"
    assert parse_verdict("viable") == "viable"
    assert parse_verdict("uncertain, REASON: y") == "uncertain"
    assert parse_verdict("VIABLE\nREASON: z") == "viable"


def test_none_or_empty_defaults_uncertain():
    assert parse_verdict(None) == "uncertain"
    assert parse_verdict("") == "uncertain"
