"""Систематическое кодирование и единый интерфейс класса RS(n, k)."""
from .field import GF
from .polynomial import multiply, divide


class RS:
    """Код Рида—Соломона RS(255, 223) над GF(2^8), b=0."""

    def __init__(self, n=255, k=223, first_root=0, m=8):
        if m != 8 or n != 255 or k != 223 or first_root != 0:
            raise ValueError("Поддерживаются только параметры GF(2^8), RS(255, 223), b=0")
        self.n, self.k, self.m = n, k, m
        self.nsym = n - k
        self.t = self.nsym // 2
        self.first_root = first_root
        self.generator = [1]
        for i in range(self.nsym):
            self.generator = multiply(self.generator, [1, GF.alpha_pow(first_root + i)])

    @staticmethod
    def _validate_symbols(values, expected_length, description):
        values = list(values)
        if len(values) != expected_length:
            raise ValueError(f"{description} должно содержать ровно {expected_length} байт")
        if any(type(x) is not int or not 0 <= x <= 255 for x in values):
            raise ValueError("Все символы должны быть целыми числами от 0 до 255")
        return values

    def encode(self, message):
        message = self._validate_symbols(message, self.k, "Сообщение")
        _, remainder = divide(message + [0] * self.nsym, self.generator)
        parity = [0] * (self.nsym - len(remainder)) + remainder
        return message + parity

    def syndromes(self, codeword):
        from .polynomial import evaluate
        codeword = self._validate_symbols(codeword, self.n, "Кодовое слово")
        return [evaluate(codeword, GF.alpha_pow(self.first_root + i)) for i in range(self.nsym)]

    def decode(self, received):
        from .decoding import _decode_with_parameters
        received = self._validate_symbols(received, self.n, "Принятое кодовое слово")
        return _decode_with_parameters(received, self)


# Совместимые функции для простого использования и REST-слоя.
_DEFAULT_RS = RS()
ReedSolomonEncoder = RS

def encode(message):
    return _DEFAULT_RS.encode(message)

def generator_polynomial():
    return _DEFAULT_RS.generator[:]

def calculate_syndromes(codeword):
    return _DEFAULT_RS.syndromes(codeword)
