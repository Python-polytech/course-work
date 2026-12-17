import pytest
from src import polynomial as p

def test_add(): assert p.add([1, 2, 3], [1, 2, 1]) == [2]
def test_multiply_and_divide():
    a, b = [1, 2, 3], [1, 5]
    product = p.multiply(a, b)
    quotient, remainder = p.divide(product, b)
    assert quotient == a and remainder == [0]
def test_evaluate(): assert p.evaluate([1, 1], 1) == 0
def test_derivative(): assert p.derivative([1, 2, 3, 4]) == [1, 0, 3]
def test_divide_zero_polynomial():
    with pytest.raises(ZeroDivisionError): p.divide([1, 2], [0])
