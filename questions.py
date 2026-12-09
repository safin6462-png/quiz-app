"""Вопросы теста. Чтобы добавить тему — добавьте новый ключ в QUESTIONS."""
import copy
import random

# формат вопроса: (текст, [4 варианта], индекс правильного ответа)
QUESTIONS = {
    "Python": [
        ("Какой функцией выводят текст на экран в Python 3?",
         ["echo()", "print()", "write()", "console()"], 1),
        ("Какой тип данных у значения 3.14?",
         ["int", "str", "float", "bool"], 2),
        ("Как называется изменяемая упорядоченная коллекция?",
         ["tuple", "list", "frozenset", "str"], 1),
        ("Какой оператор выполняет целочисленное деление?",
         ["/", "%", "//", "**"], 2),
        ("Какое ключевое слово объявляет функцию?",
         ["func", "function", "def", "lambda only"], 2),
        ("Что вернёт len('abc')?",
         ["2", "3", "4", "abc"], 1),
        ("Как начинается однострочный комментарий?",
         ["//", "#", "--", "/*"], 1),
        ("Какой модуль нужен для генерации случайных чисел?",
         ["math", "os", "random", "sys"], 2),
        ("Чему равно 2 ** 3?",
         ["6", "5", "9", "8"], 3),
        ("Какой цикл перебирает элементы последовательности?",
         ["for", "loop", "repeat", "foreach"], 0),
    ],
    "Базы данных": [
        ("Что означает аббревиатура SQL?",
         ["Structured Query Language", "Simple Query Logic",
          "Strong Question Language", "Standard Quick List"], 0),
        ("Какая команда выбирает данные из таблицы?",
         ["INSERT", "UPDATE", "SELECT", "DELETE"], 2),
        ("Какая команда добавляет новую запись?",
         ["INSERT", "SELECT", "DROP", "ALTER"], 0),
        ("Что такое первичный ключ?",
         ["Пароль к базе", "Уникальный идентификатор записи",
          "Название таблицы", "Тип столбца"], 1),
        ("Какая команда удаляет записи из таблицы?",
         ["REMOVE", "CLEAR", "DELETE", "ERASE"], 2),
        ("Какая СУБД хранит всю базу в одном файле и входит в стандартную библиотеку Python?",
         ["PostgreSQL", "SQLite", "Oracle", "MySQL"], 1),
        ("Какой оператор фильтрует строки в SELECT?",
         ["WHERE", "ORDER BY", "GROUP", "LIMIT"], 0),
        ("Как называется связь «один ко многим» между таблицами через внешний ключ?",
         ["Foreign key", "Index", "View", "Trigger"], 0),
        ("Какая команда создаёт таблицу?",
         ["MAKE TABLE", "CREATE TABLE", "NEW TABLE", "ADD TABLE"], 1),
        ("Чем защищаются от SQL-инъекций?",
         ["Параметризованными запросами", "Длинными именами таблиц",
          "Отключением индексов", "Заглавными буквами"], 0),
    ],
}


def get_themes():
    """Список названий тем."""
    return list(QUESTIONS.keys())


def get_questions(theme):
    """Возвращает перемешанную копию вопросов темы: список словарей
    {'text', 'options', 'answer'}, где answer - индекс верного варианта
    уже ПОСЛЕ перемешивания вариантов."""
    if theme not in QUESTIONS:
        raise KeyError(f"Неизвестная тема: {theme}")
    items = copy.deepcopy(QUESTIONS[theme])
    random.shuffle(items)
    result = []
    for text, options, answer in items:
        correct_text = options[answer]
        random.shuffle(options)
        result.append({"text": text, "options": options,
                       "answer": options.index(correct_text)})
    return result
