"""Все окна и виджеты приложения (tkinter)."""
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

import database
import questions
import scoring

MAX_NAME_LEN = 30


class QuizApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Тестовая программа")
        self.geometry("680x520")
        self.minsize(560, 460)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.username = ""
        self.theme = ""
        self.quiz = []
        self.index = 0
        self.correct = 0
        self.test_in_progress = False

        self.container = ttk.Frame(self, padding=20)
        self.container.pack(fill="both", expand=True)
        self.show_welcome()

    # ---------- служебные методы ----------
    def clear(self):
        for child in self.container.winfo_children():
            child.destroy()

    def on_close(self):
        """Закрытие окна: во время теста спрашиваем подтверждение,
        результат незавершённого теста не сохраняется."""
        if self.test_in_progress:
            if not messagebox.askyesno(
                    "Выход", "Тест не завершён. Выйти? Результат не будет сохранён."):
                return
        self.destroy()

    # ---------- экран приветствия ----------
    def show_welcome(self):
        self.test_in_progress = False
        self.clear()
        f = self.container
        ttk.Label(f, text="Тестовая программа", font=("Arial", 22, "bold")).pack(pady=(10, 20))

        ttk.Label(f, text="Ваше имя:").pack(anchor="w")
        self.name_var = tk.StringVar(value=self.username)
        name_entry = ttk.Entry(f, textvariable=self.name_var)
        name_entry.pack(fill="x", pady=(0, 12))

        ttk.Label(f, text="Тема теста:").pack(anchor="w")
        self.theme_var = tk.StringVar()
        ttk.Combobox(f, textvariable=self.theme_var, values=questions.get_themes(),
                     state="readonly").pack(fill="x", pady=(0, 20))

        ttk.Button(f, text="Начать тест", command=self.start_test).pack(fill="x", pady=4)
        ttk.Button(f, text="Результаты", command=self.show_history).pack(fill="x", pady=4)
        name_entry.focus_set()

    def start_test(self):
        name = self.name_var.get().strip()
        theme = self.theme_var.get()
        if not name:
            messagebox.showwarning("Ошибка", "Введите имя пользователя")
            return
        if len(name) > MAX_NAME_LEN:
            messagebox.showwarning("Ошибка", f"Имя не должно быть длиннее {MAX_NAME_LEN} символов")
            return
        if not theme:
            messagebox.showwarning("Ошибка", "Выберите тему теста")
            return
        self.username = name
        self.theme = theme
        self.quiz = questions.get_questions(theme)
        self.index = 0
        self.correct = 0
        self.test_in_progress = True
        self.show_question()

    # ---------- экран теста ----------
    def show_question(self):
        self.clear()
        f = self.container
        total = len(self.quiz)
        q = self.quiz[self.index]

        ttk.Label(f, text=f"Тема: {self.theme}").pack(anchor="w")
        ttk.Label(f, text=f"Вопрос {self.index + 1} из {total}",
                  font=("Arial", 11, "bold")).pack(anchor="w")
        ttk.Progressbar(f, maximum=total, value=self.index).pack(fill="x", pady=(4, 16))

        text = ttk.Label(f, text=q["text"], font=("Arial", 14), justify="left")
        text.pack(fill="x", pady=(0, 12))
        text.bind("<Configure>", lambda e: text.configure(wraplength=max(e.width - 10, 100)))

        self.answer_var = tk.IntVar(value=-1)
        for i, option in enumerate(q["options"]):
            ttk.Radiobutton(f, text=option, variable=self.answer_var, value=i).pack(
                anchor="w", pady=3)

        last = self.index == total - 1
        ttk.Button(f, text="Завершить" if last else "Далее",
                   command=self.next_question).pack(side="bottom", anchor="e", pady=(16, 0))

    def next_question(self):
        choice = self.answer_var.get()
        if choice < 0:
            messagebox.showwarning("Ошибка", "Выберите вариант ответа")
            return
        if choice == self.quiz[self.index]["answer"]:
            self.correct += 1
        self.index += 1
        if self.index < len(self.quiz):
            self.show_question()
        else:
            self.show_result()

    # ---------- экран результата ----------
    def show_result(self):
        self.test_in_progress = False
        total = len(self.quiz)
        score = scoring.calculate_score(self.correct, total)
        grade = scoring.get_grade(score)

        saved = True
        try:
            database.add_result(self.username, self.theme, self.correct, total, score, grade)
        except (sqlite3.Error, ValueError) as err:
            saved = False
            messagebox.showerror("Ошибка базы данных", f"Результат не сохранён:\n{err}")

        self.clear()
        f = self.container
        ttk.Label(f, text="Результат", font=("Arial", 22, "bold")).pack(pady=(10, 16))
        ttk.Label(f, text=f"Пользователь: {self.username}").pack(anchor="w")
        ttk.Label(f, text=f"Тема: {self.theme}").pack(anchor="w")
        ttk.Label(f, text=f"Правильных ответов: {self.correct} из {total}").pack(anchor="w")
        ttk.Label(f, text=f"Балл: {score} из {scoring.MAX_SCORE}").pack(anchor="w")
        ttk.Label(f, text=f"Оценка: {grade}", font=("Arial", 16, "bold")).pack(anchor="w", pady=8)
        ttk.Label(f, text="Результат сохранён в базу данных." if saved
                  else "Результат НЕ сохранён.").pack(anchor="w", pady=(0, 16))
        ttk.Button(f, text="В главное меню", command=self.show_welcome).pack(fill="x", pady=4)
        ttk.Button(f, text="Результаты", command=self.show_history).pack(fill="x", pady=4)

    # ---------- экран таблицы результатов ----------
    def show_history(self):
        self.clear()
        f = self.container
        ttk.Label(f, text="Таблица результатов", font=("Arial", 18, "bold")).pack(pady=(0, 10))

        columns = ("date", "theme", "user", "score")
        self.tree = ttk.Treeview(f, columns=columns, show="headings", height=12)
        for col, title, width in (("date", "Дата", 150), ("theme", "Тема", 130),
                                  ("user", "Имя", 150), ("score", "Балл", 60)):
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor="w")
        bar = ttk.Scrollbar(f, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=bar.set)

        buttons = ttk.Frame(f)
        buttons.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(buttons, text="Очистить историю", command=self.clear_history).pack(side="left")
        ttk.Button(buttons, text="Назад", command=self.show_welcome).pack(side="right")
        bar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        self.load_history(notify_if_empty=True)

    def load_history(self, notify_if_empty=False):
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            rows = database.get_results()
        except sqlite3.Error as err:
            messagebox.showerror("Ошибка базы данных", f"Не удалось прочитать историю:\n{err}")
            return
        for row in rows:
            self.tree.insert("", "end", values=row)
        if not rows and notify_if_empty:
            messagebox.showinfo("История", "История результатов пуста")

    def clear_history(self):
        try:
            if not database.get_results():
                messagebox.showinfo("История", "История уже пуста")
                return
            if not messagebox.askyesno("Очистка", "Удалить все записи истории?"):
                return
            database.clear_results()
        except sqlite3.Error as err:
            messagebox.showerror("Ошибка базы данных", f"Операция не выполнена:\n{err}")
            return
        self.load_history()
