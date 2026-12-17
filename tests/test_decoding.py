import pytest
from src.encoding import RS
from src.decoding import decode
from src.exceptions import UncorrectableError, InvalidCodewordError

def test_reference_decoding(vectors):
    codec = RS()
    for vector in vectors["vectors"]:
        message, codeword, positions = codec.decode(bytes.fromhex(vector["received_hex"]))
        assert bytes(message).hex() == vector["expected_message_hex"]
        assert bytes(codeword).hex() == vector["expected_codeword_hex"]
        assert positions == vector["error_positions"]

def test_too_many_errors(vectors):
    raw = bytearray.fromhex(vectors["vectors"][0]["codeword_hex"])
    for i in range(17): raw[i] ^= (i + 1)
    with pytest.raises(UncorrectableError): decode(raw)

def test_invalid_codeword_length():
    with pytest.raises(InvalidCodewordError): decode([0] * 254)

def test_invalid_codeword_symbol():
    raw = [0] * 255
    raw[3] = 256
    with pytest.raises(InvalidCodewordError): decode(raw)
