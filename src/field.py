"""Arithmetic in GF(2^8) using primitive polynomial 0x11D."""

class GF256:
    M = 8
    SIZE = 1 << M
    ORDER = SIZE - 1
    PRIMITIVE_POLY = 0x11D
    GENERATOR = 0x02

    def __init__(self):
        self.exp_table = [0] * (2 * self.ORDER)
        self.log_table = [-1] * self.SIZE
        value = 1
        for i in range(self.ORDER):
            self.exp_table[i] = value
            self.log_table[value] = i
            value <<= 1
            if value & self.SIZE:
                value ^= self.PRIMITIVE_POLY
        for i in range(self.ORDER, 2 * self.ORDER):
            self.exp_table[i] = self.exp_table[i - self.ORDER]

    @staticmethod
    def _check(value):
        if not isinstance(value, int) or not 0 <= value < 256:
            raise ValueError("Элемент GF(2^8) должен быть целым числом от 0 до 255")

    def add(self, a, b):
        self._check(a); self._check(b)
        return a ^ b

    def sub(self, a, b):
        return self.add(a, b)

    def mul(self, a, b):
        self._check(a); self._check(b)
        if a == 0 or b == 0:
            return 0
        return self.exp_table[self.log_table[a] + self.log_table[b]]

    def div(self, a, b):
        self._check(a); self._check(b)
        if b == 0:
            raise ZeroDivisionError("Деление на ноль в GF(2^8)")
        if a == 0:
            return 0
        return self.exp_table[(self.log_table[a] - self.log_table[b]) % self.ORDER]

    def inverse(self, a):
        self._check(a)
        if a == 0:
            raise ZeroDivisionError("Ноль не имеет обратного элемента")
        return self.exp_table[self.ORDER - self.log_table[a]]

    def pow(self, a, power):
        self._check(a)
        if not isinstance(power, int):
            raise TypeError("Показатель степени должен быть целым")
        if power == 0:
            return 1
        if a == 0:
            if power < 0:
                raise ZeroDivisionError("Ноль нельзя возвести в отрицательную степень")
            return 0
        return self.exp_table[(self.log_table[a] * power) % self.ORDER]

    def alpha_pow(self, power):
        return self.exp_table[power % self.ORDER]


GF = GF256()
