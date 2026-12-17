import pytest
from src.encoding import RS, encode, generator_polynomial, calculate_syndromes

def test_generator_coefficients():
    expected = [0x01,0x74,0x40,0x34,0xAE,0x36,0x7E,0x10,0xC2,0xA2,0x21,0x21,0x9D,0xB0,0xC5,0xE1,0x0C,0x3B,0x37,0xFD,0xE4,0x94,0x2F,0xB3,0xB9,0x18,0x8A,0xFD,0x14,0x8E,0x37,0xAC,0x58]
    assert generator_polynomial() == expected

def test_reference_encoding(vectors):
    vector = vectors["vectors"][0]
    result = encode(bytes.fromhex(vector["message_hex"]))
    assert bytes(result).hex() == vector["codeword_hex"]
    assert set(calculate_syndromes(result)) == {0}

def test_rs_class_round_trip(vectors):
    codec = RS(255, 223)
    message = bytes.fromhex(vectors["vectors"][0]["message_hex"])
    assert codec.decode(codec.encode(message))[0] == list(message)

def test_invalid_code_parameters():
    with pytest.raises(ValueError): RS(128, 96)

def test_invalid_message():
    with pytest.raises(ValueError): RS().encode([256] * 223)
    with pytest.raises(ValueError): RS().encode([0] * 222)
