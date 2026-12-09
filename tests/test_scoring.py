"""Автотесты модуля scoring.py (подсчёт баллов и оценка)."""
import pytest

import scoring


def test_score_zero_correct():
    assert scoring.calculate_score(0, 10) == 0


def test_score_all_correct():
    assert scoring.calculate_score(10, 10) == 100


def test_score_one_correct_boundary():
    assert scoring.calculate_score(1, 10) == 10


def test_score_middle_value():
    assert scoring.calculate_score(7, 10) == 70


def test_score_rounding():
    assert scoring.calculate_score(1, 3) == 33


def test_score_negative_correct_raises():
    with pytest.raises(ValueError):
        scoring.calculate_score(-1, 10)


def test_score_correct_more_than_total_raises():
    with pytest.raises(ValueError):
        scoring.calculate_score(11, 10)


def test_score_zero_total_raises():
    with pytest.raises(ValueError):
        scoring.calculate_score(0, 0)


def test_score_wrong_type_raises():
    with pytest.raises(ValueError):
        scoring.calculate_score("5", 10)


def test_grade_boundaries():
    cases = {0: "2", 49: "2", 50: "3", 74: "3", 75: "4", 89: "4", 90: "5", 100: "5"}
    for score, grade in cases.items():
        assert scoring.get_grade(score) == grade


def test_grade_out_of_range_raises():
    for bad in (-1, 101):
        with pytest.raises(ValueError):
            scoring.get_grade(bad)
