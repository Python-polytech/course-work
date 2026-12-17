"""Polynomial operations over GF(2^8); coefficients are high-degree first."""
from .field import GF


def _trim(poly):
    p = list(poly)
    while len(p) > 1 and p[0] == 0:
        p.pop(0)
    return p or [0]


def add(a, b):
    a, b = list(a), list(b)
    size = max(len(a), len(b))
    a = [0] * (size - len(a)) + a
    b = [0] * (size - len(b)) + b
    return _trim([x ^ y for x, y in zip(a, b)])


def multiply(a, b):
    a, b = _trim(a), _trim(b)
    if a == [0] or b == [0]:
        return [0]
    result = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i + j] ^= GF.mul(x, y)
    return _trim(result)


def scale(poly, scalar):
    return _trim([GF.mul(x, scalar) for x in poly])


def divide(dividend, divisor):
    dividend, divisor = _trim(dividend), _trim(divisor)
    if divisor == [0]:
        raise ZeroDivisionError("Деление многочлена на нулевой многочлен")
    remainder = dividend[:]
    quotient = [0] * max(1, (len(dividend) - len(divisor) + 1))
    while remainder != [0] and len(remainder) >= len(divisor):
        factor = GF.div(remainder[0], divisor[0])
        offset = len(remainder) - len(divisor)
        quotient[len(quotient) - offset - 1] = factor
        subtractor = [GF.mul(factor, c) for c in divisor] + [0] * offset
        remainder = add(remainder, subtractor)
    return _trim(quotient), _trim(remainder)


def evaluate(poly, x):
    result = 0
    for coefficient in poly:
        result = GF.mul(result, x) ^ coefficient
    return result


def derivative(poly):
    degree = len(poly) - 1
    result = []
    for index, coefficient in enumerate(poly[:-1]):
        power = degree - index
        result.append(coefficient if power % 2 else 0)
    return _trim(result) if result else [0]


def from_roots(roots):
    result = [1]
    for root in roots:
        result = multiply(result, [1, root])  # subtraction equals addition in characteristic 2
    return result