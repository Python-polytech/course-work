"""Декодирование: Берлекэмп—Месси, поиск Ченя и вычисление Форни."""
from .field import GF
from .exceptions import UncorrectableError, InvalidCodewordError
from .polynomial import evaluate


def _poly_mul_asc(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] ^= GF.mul(x, y)
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def _poly_eval_asc(poly, x):
    result = 0
    for coefficient in reversed(poly):
        result = GF.mul(result, x) ^ coefficient
    return result


def _berlekamp_massey(syndromes):
    """Возвращает коэффициенты локатора ошибок в порядке возрастания степеней."""
    locator, previous = [1], [1]
    degree, shift, previous_discrepancy = 0, 1, 1
    for step in range(len(syndromes)):
        discrepancy = syndromes[step]
        for i in range(1, degree + 1):
            if i < len(locator):
                discrepancy ^= GF.mul(locator[i], syndromes[step - i])
        if discrepancy == 0:
            shift += 1
            continue
        old_locator = locator[:]
        factor = GF.div(discrepancy, previous_discrepancy)
        if len(locator) < len(previous) + shift:
            locator += [0] * (len(previous) + shift - len(locator))
        for i, value in enumerate(previous):
            locator[i + shift] ^= GF.mul(factor, value)
        if 2 * degree <= step:
            degree = step + 1 - degree
            previous = old_locator
            previous_discrepancy = discrepancy
            shift = 1
        else:
            shift += 1
    while len(locator) > 1 and locator[-1] == 0:
        locator.pop()
    return locator


def _decode_with_parameters(received, codec):
    n, k, nsym = codec.n, codec.k, codec.nsym
    syndromes = codec.syndromes(received)
    if not any(syndromes):
        return received[:k], received[:], []

    locator = _berlekamp_massey(syndromes)
    error_count = len(locator) - 1
    if error_count == 0 or error_count > codec.t:
        raise UncorrectableError(f"Количество ошибок превышает исправляющую способность ({codec.t})")

    # Поиск Ченя: корень Lambda(X^-1) задаёт позицию символа.
    positions, locations = [], []
    for position in range(n):
        location = GF.alpha_pow(n - 1 - position)
        if _poly_eval_asc(locator, GF.inverse(location)) == 0:
            positions.append(position)
            locations.append(location)
    if len(positions) != error_count:
        raise UncorrectableError("Не удалось определить все позиции ошибок")

    # Форни: Omega(z) = S(z) * Lambda(z) mod z^nsym.
    omega = _poly_mul_asc(syndromes, locator)[:nsym]
    omega += [0] * (nsym - len(omega))
    corrected = received[:]
    for idx, (position, location) in enumerate(zip(positions, locations)):
        inverse_location = GF.inverse(location)
        denominator = 1
        for other_idx, other_location in enumerate(locations):
            if idx != other_idx:
                denominator = GF.mul(denominator, 1 ^ GF.mul(other_location, inverse_location))
        if denominator == 0:
            raise UncorrectableError("Вырожденная система локаторов ошибок")
        magnitude = GF.div(_poly_eval_asc(omega, inverse_location), denominator)
        corrected[position] ^= magnitude

    if any(codec.syndromes(corrected)):
        raise UncorrectableError("Декодирование не подтвердило нулевые синдромы")
    return corrected[:k], corrected, positions


def decode(received, n=255, k=223, first_root=0):
    from .encoding import RS
    try:
        codec = RS(n=n, k=k, first_root=first_root)
        received = list(received)
        if len(received) != n:
            raise InvalidCodewordError("Принятое слово должно содержать ровно 255 байт")
        if any(type(x) is not int or not 0 <= x <= 255 for x in received):
            raise InvalidCodewordError("Все символы кодового слова должны быть байтами от 0 до 255")
        return _decode_with_parameters(received, codec)
    except ValueError as exc:
        if isinstance(exc, InvalidCodewordError):
            raise
        raise InvalidCodewordError(str(exc)) from exc


def decode_codeword(received):
    return decode(received)
