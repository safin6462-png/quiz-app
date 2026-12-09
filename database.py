"""Работа с базой данных sqlite3 (results.db создаётся автоматически)."""
import os
import sqlite3
from datetime import datetime

import questions

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.db")


def _connect(db_path=None):
    return sqlite3.connect(db_path or DB_PATH)


def init_db(db_path=None):
    """Создаёт файл БД и таблицы tests и results, заполняет темы."""
    conn = _connect(db_path)
    try:
        with conn:
            _create_schema(conn)
    finally:
        conn.close()


def _create_schema(conn):
    conn.execute(
        "CREATE TABLE IF NOT EXISTS tests ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "name TEXT NOT NULL UNIQUE)")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS results ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "date TEXT NOT NULL, "
        "test_id INTEGER NOT NULL REFERENCES tests(id), "
        "username TEXT NOT NULL, "
        "correct INTEGER NOT NULL, "
        "total INTEGER NOT NULL, "
        "score INTEGER NOT NULL, "
        "grade TEXT NOT NULL)")
    for theme in questions.get_themes():
        conn.execute("INSERT OR IGNORE INTO tests (name) VALUES (?)", (theme,))


def add_result(username, theme, correct, total, score, grade, db_path=None):
    """Записывает результат прохождения теста. Возвращает id записи."""
    username = (username or "").strip()
    if not username:
        raise ValueError("Имя пользователя не может быть пустым")
    conn = _connect(db_path)
    try:
        with conn:
            row = conn.execute("SELECT id FROM tests WHERE name = ?", (theme,)).fetchone()
            if row is None:
                raise ValueError(f"Тема не найдена: {theme}")
            cur = conn.execute(
                "INSERT INTO results (date, test_id, username, correct, total, score, grade) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), row[0], username,
                 correct, total, score, grade))
            return cur.lastrowid
    finally:
        conn.close()


def get_results(db_path=None):
    """Возвращает историю: список (дата, тема, имя, балл), новые сверху."""
    conn = _connect(db_path)
    try:
        return conn.execute(
            "SELECT r.date, t.name, r.username, r.score "
            "FROM results r JOIN tests t ON t.id = r.test_id "
            "ORDER BY r.id DESC").fetchall()
    finally:
        conn.close()


def clear_results(db_path=None):
    """Удаляет все записи истории. Возвращает число удалённых строк."""
    conn = _connect(db_path)
    try:
        with conn:
            return conn.execute("DELETE FROM results").rowcount
    finally:
        conn.close()
