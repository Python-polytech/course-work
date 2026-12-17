import pytest
from src.field import GF256

@pytest.fixture
def gf(): return GF256()

def test_add_is_xor(gf): assert gf.add(0x53, 0xCA) == (0x53 ^ 0xCA)
def test_sub_equals_add(gf): assert gf.sub(0x53, 0xCA) == gf.add(0x53, 0xCA)
def test_multiplication_known_value(gf): assert gf.mul(0x57, 0x83) == 0x31
def test_division_and_inverse(gf):
    for value in range(1, 256):
        assert gf.mul(value, gf.inverse(value)) == 1
        assert gf.div(value, value) == 1
def test_power(gf):
    assert gf.pow(0x02, 8) == 0x1D
    assert gf.pow(0x53, 0) == 1
    assert gf.pow(0x53, -1) == gf.inverse(0x53)
def test_alpha_cycle(gf):
    assert gf.alpha_pow(0) == 1
    assert gf.alpha_pow(255) == 1
    assert len({gf.alpha_pow(i) for i in range(255)}) == 255
def test_division_by_zero(gf):
    with pytest.raises(ZeroDivisionError): gf.div(1, 0)
def test_invalid_symbol(gf):
    with pytest.raises(ValueError): gf.mul(256, 1)
