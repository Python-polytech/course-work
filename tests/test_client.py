from src.client import introduce_errors
from src.encoding import RS


def test_client_injects_four_errors(vectors):
    original = vectors['vectors'][0]['codeword_hex']
    damaged_hex, positions = introduce_errors(original, 4)
    assert positions == [0, 85, 169, 254]
    damaged = bytes.fromhex(damaged_hex)
    clean = bytes.fromhex(original)
    assert sum(a != b for a, b in zip(clean, damaged)) == 4
    message, restored, found_positions = RS().decode(damaged)
    assert bytes(message).hex() == vectors['vectors'][0]['message_hex']
    assert restored == list(clean)
    assert found_positions == positions


def test_client_can_inject_maximum_errors(vectors):
    original = vectors['vectors'][0]['codeword_hex']
    damaged_hex, positions = introduce_errors(original, 16)
    message, _, found_positions = RS().decode(bytes.fromhex(damaged_hex))
    assert len(positions) == 16
    assert bytes(message).hex() == vectors['vectors'][0]['message_hex']
    assert found_positions == positions
