"""Подсчёт баллов и определение оценки."""

MAX_SCORE = 100


def calculate_score(correct: int, total: int) -> int:
    """Возвращает балл (0..100) = процент правильных ответов, округлённый до целого."""
    if isinstance(correct, bool) or isinstance(total, bool):
        raise ValueError("Количество ответов должно быть целым числом")
    if not isinstance(correct, int) or not isinstance(total, int):
        raise ValueError("Количество ответов должно быть целым числом")
    if total <= 0:
        raise ValueError("Число вопросов должно быть больше нуля")
    if correct < 0 or correct > total:
        raise ValueError("Число правильных ответов должно быть от 0 до числа вопросов")
    return round(correct * MAX_SCORE / total)


def get_grade(score: int) -> str:
    """Оценка по баллу: 90-100 -> 5, 75-89 -> 4, 50-74 -> 3, 0-49 -> 2."""
    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError("Балл должен быть числом")
    if score < 0 or score > MAX_SCORE:
        raise ValueError("Балл должен быть в диапазоне 0..100")
    if score >= 90:
        return "5"
    if score >= 75:
        return "4"
    if score >= 50:
        return "3"
    return "2"
