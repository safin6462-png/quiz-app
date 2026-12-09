"""Точка входа: python main.py"""
import sqlite3
import tkinter as tk
from tkinter import messagebox

import database
from gui import QuizApp


def main():
    try:
        database.init_db()
    except sqlite3.Error as err:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Ошибка базы данных",
                             f"Не удалось открыть results.db:\n{err}\n"
                             "Удалите повреждённый файл results.db и запустите программу снова.")
        root.destroy()
        return
    QuizApp().mainloop()


if __name__ == "__main__":
    main()
