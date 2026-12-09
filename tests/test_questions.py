"""Автотесты данных вопросов и перемешивания (questions.py)."""
import pytest

import questions


def test_at_least_two_themes_with_ten_questions():
    themes = questions.get_themes()
    assert len(themes) >= 2
    for theme in themes:
        assert len(questions.QUESTIONS[theme]) >= 10


def test_each_question_has_four_distinct_options_and_valid_answer():
    for theme in questions.get_themes():
        for text, options, answer in questions.QUESTIONS[theme]:
            assert text.strip()
            assert len(options) == 4 and len(set(options)) == 4
            assert 0 <= answer < 4


def test_shuffle_keeps_correct_answer_pointing_to_same_text():
    for theme in questions.get_themes():
        original = {t: o[a] for t, o, a in questions.QUESTIONS[theme]}
        for _ in range(20):
            for q in questions.get_questions(theme):
                assert q["options"][q["answer"]] == original[q["text"]]


def test_get_questions_does_not_modify_source_data():
    theme = questions.get_themes()[0]
    before = repr(questions.QUESTIONS[theme])
    questions.get_questions(theme)
    assert repr(questions.QUESTIONS[theme]) == before


def test_unknown_theme_raises_keyerror():
    with pytest.raises(KeyError):
        questions.get_questions("Нет такой темы")
