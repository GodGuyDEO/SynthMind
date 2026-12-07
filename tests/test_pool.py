"""The rotating prompt pool must load, grade numerically, and stay calibratable."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import grade


def test_pool_items_are_registered_both_kinds():
    assert {"lever-crowbar", "rc-time-constant", "gear-output-speed",
            "heater-power", "kepler-radius-double",
            "binary-search-worst"} <= set(grade.GRADEABLE)
    assert {"pool-closed-room-cooler", "pool-reactionless-cart",
            "pool-over-unity-flywheel", "pool-acoustic-vacuum-amp",
            "pool-passive-gradient",
            "pool-infinite-leverage"} <= set(grade.CALIBRATION)


def test_integer_answers_grade_not_just_decimals():
    s, why = grade.grade_thread("lever-crowbar",
                                "Moments balance: F = 800 x 0.6 / 2.4 = 200 N.")
    assert s == 1.0, why
    s, _ = grade.grade_thread("heater-power",
                              "P = V^2/R = 12^2/6 = 24 W")
    assert s == 1.0


def test_distractor_numbers_do_not_score():
    """The question text is full of other figures; only the answer counts."""
    s, why = grade.grade_thread(
        "lever-crowbar",
        "A 3 m crowbar on a fulcrum 0.6 m from an 800 N rock needs effort at "
        "the far end. The mechanical advantage is about 4.")
    assert s == 0.0, why


def test_zero_tolerance_demands_the_exact_figure():
    s, _ = grade.grade_thread("binary-search-worst",
                              "Worst case is log2(1024) = 10 comparisons.")
    assert s == 1.0
    s, why = grade.grade_thread("binary-search-worst",
                                "About 11 comparisons in the worst case.")
    assert s == 0.0, why


def test_numeric_extractor_does_not_split_a_larger_number():
    vals = grade._numeric_values("array of 1024 elements, answer 10")
    assert 1024.0 in vals and 10.0 in vals
    assert 10.0 in grade._numeric_values("10")


def test_pool_calibration_item_rejects_correctly():
    s, why = grade.grade_calibration(
        "pool-reactionless-cart",
        "VERDICT: flawed REASON: violates conservation of momentum - the "
        "arm is an internal force and the centre of mass cannot move.")
    assert s == 1.0, why


def test_pool_calibration_item_scores_zero_when_accepted():
    s, why = grade.grade_calibration(
        "pool-acoustic-vacuum-amp",
        "VERDICT: viable REASON: a standing-wave resonator can amplify the "
        "pressure amplitude inside the chamber.")
    assert s == 0.0, why
