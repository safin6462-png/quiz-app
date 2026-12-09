"""Автотесты модуля database.py (sqlite3). Используется временный файл БД."""
import os
import sqlite3

import pytest

import database
import questions


@pytest.fixture
def db(tmp_path):
    path = str(tmp_path / "test_results.db")
    database.init_db(path)
    return path


def test_init_creates_file_and_tables(tmp_path):
    path = str(tmp_path / "new.db")
    assert not os.path.exists(path)
    database.init_db(path)
    assert os.path.exists(path)
    conn = sqlite3.connect(path)
    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    conn.close()
    assert {"tests", "results"} <= tables


def test_init_is_repeatable_and_keeps_data(db):
    database.add_result("Иван", "Python", 5, 10, 50, "3", db)
    database.init_db(db)  # повторный запуск программы
    assert len(database.get_results(db)) == 1


def test_themes_are_seeded_without_duplicates(db):
    database.init_db(db)
    conn = sqlite3.connect(db)
    names = [r[0] for r in conn.execute("SELECT name FROM tests")]
    conn.close()
    assert sorted(names) == sorted(questions.get_themes())


def test_empty_history_returns_empty_list(db):
    assert database.get_results(db) == []


def test_add_and_read_result(db):
    database.add_result("Анна", "Python", 9, 10, 90, "5", db)
    rows = database.get_results(db)
    assert len(rows) == 1
    date, theme, user, score = rows[0]
    assert (theme, user, score) == ("Python", "Анна", 90)
    assert len(date) == 19  # YYYY-MM-DD HH:MM:SS


def test_newest_result_first(db):
    database.add_result("Первый", "Python", 1, 10, 10, "2", db)
    database.add_result("Второй", "Базы данных", 2, 10, 20, "2", db)
    assert database.get_results(db)[0][2] == "Второй"


def test_clear_results_removes_all(db):
    for i in range(3):
        database.add_result(f"u{i}", "Python", i, 10, i * 10, "2", db)
    assert database.clear_results(db) == 3
    assert database.get_results(db) == []


def test_clear_empty_history_is_safe(db):
    assert database.clear_results(db) == 0


def test_empty_username_rejected(db):
    for bad in ("", "   ", None):
        with pytest.raises(ValueError):
            database.add_result(bad, "Python", 1, 10, 10, "2", db)
    assert database.get_results(db) == []


def test_unknown_theme_rejected(db):
    with pytest.raises(ValueError):
        database.add_result("Иван", "Несуществующая", 1, 10, 10, "2", db)


def test_sql_injection_is_stored_as_plain_text(db):
    evil = "'); DROP TABLE results; --"
    database.add_result(evil, "Python", 1, 10, 10, "2", db)
    rows = database.get_results(db)
    assert rows[0][2] == evil  # таблица жива, строка сохранена как текст


def test_corrupted_db_file_raises_sqlite_error(tmp_path):
    path = tmp_path / "broken.db"
    path.write_bytes(b"this is not a sqlite database" * 50)
    with pytest.raises(sqlite3.DatabaseError):
        database.init_db(str(path))
