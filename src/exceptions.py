class ReedSolomonError(Exception):
    """Базовая ошибка операций кодека Рида—Соломона."""

class UncorrectableError(ReedSolomonError):
    """Принятое слово не удалось исправить в пределах t ошибок."""

class InvalidCodewordError(ReedSolomonError):
    """Некорректная длина или состав кодового слова."""
