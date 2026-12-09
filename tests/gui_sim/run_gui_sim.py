"""Headless-прогон gui.py на эмуляции tkinter. Запуск из корня проекта:
    python tests/gui_sim/run_gui_sim.py
Проверяется логика экранов (валидация, переходы, БД). Внешний вид и изменение
размера окна эмуляция НЕ проверяет."""
import os, sys, tempfile, sqlite3
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)

from tkinter import messagebox as mb
from tkinter import ttk
import database, gui, questions, main as main_mod

RESULTS = {}

def fresh_db():
    database.DB_PATH = os.path.join(tempfile.mkdtemp(), "results.db")
    database.init_db()

def walk(w):
    for c in w.winfo_children():
        yield c
        yield from walk(c)

def labels(app): return [w.kw.get("text", "") for w in walk(app.container) if isinstance(w, ttk.Label)]
def button(app, text):
    for w in walk(app.container):
        if isinstance(w, ttk.Button) and w.kw.get("text") == text: return w
    raise LookupError(text)
def click(app, text): button(app, text).kw["command"]()
def has_button(app, text):
    try: button(app, text); return True
    except LookupError: return False
def last(): return mb.calls[-1] if mb.calls else None
def start(app, name="Иван", theme="Python"):
    app.name_var.set(name); app.theme_var.set(theme); click(app, "Начать тест")
def play(app, n_correct, total=10):
    """Проходит тест, выбирая верный ответ в n_correct вопросах и неверный в остальных."""
    for i in range(total):
        q = app.quiz[app.index]
        wrong = (q["answer"] + 1) % 4
        app.answer_var.set(q["answer"] if i < n_correct else wrong)
        click(app, "Завершить" if i == total - 1 else "Далее")
def reset(): mb.calls.clear(); mb.answers["askyesno"] = True
def rec(tc, ok, text): RESULTS[tc] = (ok, text); print(("PASS " if ok else "FAIL ") + tc + " | " + text)

def run():
    # TC-01
    fresh_db(); reset(); app = gui.QuizApp()
    ok = has_button(app, "Начать тест") and has_button(app, "Результаты") and "Тестовая программа" in labels(app)
    rec("TC-01", ok, "QuizApp создаётся без исключений; на экране приветствия заголовок, «Начать тест», «Результаты»")
    # TC-02
    reset(); start(app)
    ok = "Вопрос 1 из 10" in labels(app) and not mb.calls
    rec("TC-02", ok, "Открылся «Вопрос 1 из 10», сообщений об ошибке нет")
    # TC-03, 04, 05, 06, 07, 23
    for tc, name, theme, key, expect in (
        ("TC-03", "", "Python", "Введите имя", True), ("TC-04", "     ", "Python", "Введите имя", True),
        ("TC-05", "а" * 31, "Python", "длиннее", True), ("TC-07", "Иван", "", "Выберите тему", True)):
        fresh_db(); reset(); app = gui.QuizApp(); start(app, name, theme)
        l = last(); ok = l and l[0] == "warning" and key in l[2] and has_button(app, "Начать тест") and not app.test_in_progress
        rec(tc, bool(ok), f"warning «{l[2] if l else None}», остались на приветствии, тест не начат")
    fresh_db(); reset(); app = gui.QuizApp(); start(app, "а" * 30)
    rec("TC-06", "Вопрос 1 из 10" in labels(app) and not mb.calls, "Имя из 30 символов принято, открыт вопрос 1")
    fresh_db(); reset(); app = gui.QuizApp(); start(app, "", "")
    rec("TC-23", has_button(app, "Начать тест") and last()[0] == "warning", "Без данных «Начать тест» оставляет на приветствии, показано предупреждение")
    # TC-08 + TC-24
    fresh_db(); reset(); app = gui.QuizApp(); start(app); mb.calls.clear()
    click(app, "Далее")
    rec("TC-08", last()[0] == "warning" and "Выберите вариант" in last()[2] and app.index == 0, "warning «Выберите вариант ответа», вопрос остался первым")
    mb.calls.clear()
    for _ in range(5): click(app, "Далее")
    rec("TC-24", app.index == 0 and len(mb.calls) == 5 and app.correct == 0, "5 быстрых нажатий без выбора: 5 предупреждений, вопрос не пропущен")
    # TC-09, 10, 11 + TC-13, 22
    for tc, n, score, grade in (("TC-09", 0, 0, "2"), ("TC-10", 10, 100, "5"), ("TC-11", 7, 70, "3")):
        fresh_db(); reset(); app = gui.QuizApp(); start(app); play(app, n)
        ls = labels(app)
        ok = f"Правильных ответов: {n} из 10" in ls and f"Балл: {score} из 100" in ls and f"Оценка: {grade}" in ls and "Результат сохранён в базу данных." in ls
        rec(tc, ok, f"Экран результата: {n} из 10, балл {score}, оценка «{grade}», запись в БД выполнена")
    # TC-13 (на последнем состоянии: 7 из 10)
    click(app, "Результаты"); rows = app.tree.items
    ok = len(rows) == 1 and rows[0][1:] == ("Python", "Иван", 70)
    rec("TC-13", ok, f"В таблице результатов 1 строка: {rows[0] if rows else None}")
    # TC-12 (границы через GUI)
    outs = []
    for n in (4, 5, 8, 9):
        fresh_db(); reset(); app = gui.QuizApp(); start(app, theme="Базы данных"); play(app, n)
        ls = labels(app); outs.append((n, [x for x in ls if x.startswith("Балл") or x.startswith("Оценка")]))
    ok = [o[1] for o in outs] == [["Балл: 40 из 100", "Оценка: 2"], ["Балл: 50 из 100", "Оценка: 3"], ["Балл: 80 из 100", "Оценка: 4"], ["Балл: 90 из 100", "Оценка: 5"]]
    rec("TC-12", ok, "4→40/«2», 5→50/«3», 8→80/«4», 9→90/«5» (проход через интерфейс, тема «Базы данных»)")
    # TC-14, 17
    fresh_db(); reset(); app = gui.QuizApp(); click(app, "Результаты")
    rec("TC-14", last() == ("info", "История", "История результатов пуста") and app.tree.items == [], "messagebox «История результатов пуста», таблица пуста")
    reset(); click(app, "Очистить историю")
    rec("TC-17", last() == ("info", "История", "История уже пуста") and not any(c[0] == "error" for c in mb.calls), "messagebox «История уже пуста», ошибок нет")
    # TC-15, 16
    fresh_db(); reset(); app = gui.QuizApp()
    for i in range(3): start(app, f"u{i}"); play(app, i); click(app, "В главное меню")
    click(app, "Результаты"); n0 = len(app.tree.items)
    mb.answers["askyesno"] = False; click(app, "Очистить историю"); n_no = len(app.tree.items); n_db_no = len(database.get_results())
    rec("TC-16", n0 == 3 and n_no == 3 and n_db_no == 3, "На вопрос «Удалить?» ответ «Нет»: в таблице и БД по-прежнему 3 записи")
    mb.answers["askyesno"] = True; click(app, "Очистить историю")
    rec("TC-15", len(app.tree.items) == 0 and database.get_results() == [], "Ответ «Да»: таблица и БД пусты")
    # TC-21
    fresh_db(); reset(); app = gui.QuizApp(); start(app); app.answer_var.set(0); click(app, "Далее")
    mb.answers["askyesno"] = False; app.handlers["WM_DELETE_WINDOW"]()
    cont = not app.destroyed and app.test_in_progress
    mb.answers["askyesno"] = True; app.handlers["WM_DELETE_WINDOW"]()
    rec("TC-21", cont and app.destroyed and database.get_results() == [], "Закрытие посреди теста: «Нет» — тест продолжается, «Да» — окно закрыто, записей в БД нет")
    fresh_db(); reset(); app = gui.QuizApp(); app.handlers["WM_DELETE_WINDOW"]()
    # TC-22
    fresh_db(); reset(); app = gui.QuizApp(); start(app); play(app, 5); click(app, "Результаты"); click(app, "Назад")
    rec("TC-22", has_button(app, "Начать тест"), "приветствие → тест → результат → история → приветствие: все переходы выполнены, ошибок нет")
    # TC-26
    orders = set()
    for _ in range(5):
        fresh_db(); reset(); app = gui.QuizApp(); start(app); orders.add(tuple(q["text"] for q in app.quiz))
    rec("TC-26", len(orders) > 1, f"За 5 запусков получено {len(orders)} разных порядков вопросов")
    # TC-28
    fresh_db(); reset()
    for i in range(60): database.add_result(f"user{i}", "Python", 5, 10, 50, "3")
    app = gui.QuizApp(); click(app, "Результаты")
    rec("TC-28", len(app.tree.items) == 60 and app.tree.items[0][2] == "user59", "Загружено 60 записей, первой идёт самая новая (user59). Прокрутка визуально не проверялась")
    # TC-20
    p = os.path.join(tempfile.mkdtemp(), "results.db")
    open(p, "wb").write(b"not a database" * 100); database.DB_PATH = p; reset()
    try: main_mod.main(); ok = last() and last()[0] == "error"
    except Exception as e: ok = False; print(repr(e))
    rec("TC-20", bool(ok), "При повреждённом results.db показан messagebox об ошибке, исключение не вылетело")
    # TC-18, 19
    p = os.path.join(tempfile.mkdtemp(), "results.db"); database.DB_PATH = p; reset()
    existed = os.path.exists(p); main_mod.main(); created = os.path.exists(p)
    rec("TC-18", (not existed) and created, "results.db отсутствовал и появился после запуска main()")
    database.add_result("Иван", "Python", 1, 10, 10, "2"); main_mod.main()
    conn = sqlite3.connect(p); themes = conn.execute("select count(*) from tests").fetchone()[0]; conn.close()
    rec("TC-19", themes == len(questions.get_themes()) and len(database.get_results()) == 1, "После повторного запуска тем столько же, запись сохранена")
    # TC-27
    fresh_db(); reset(); app = gui.QuizApp(); evil = "'); DROP TABLE results; --"[:30]
    start(app, evil); play(app, 3); click(app, "Результаты")
    rec("TC-27", len(app.tree.items) == 1 and app.tree.items[0][2] == evil, "Имя-инъекция сохранено как текст, таблица results цела")
    bad = [k for k, v in RESULTS.items() if not v[0]]
    print(f"\nИтого: {len(RESULTS) - len(bad)} из {len(RESULTS)} пройдено", "| FAILED: " + ", ".join(bad) if bad else "")
    return RESULTS

if __name__ == "__main__":
    run()
