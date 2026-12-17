from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_health():
    response = client.get('/health')
    assert response.status_code == 200 and response.json()['status'] == 'ok'

def test_encode_reference_vector(vectors):
    vector = vectors['vectors'][0]
    response = client.post('/encode', json={'message_hex': vector['message_hex']})
    assert response.status_code == 200
    assert response.json()['codeword_hex'] == vector['codeword_hex']

def test_decode_reference_vector(vectors):
    vector = vectors['vectors'][1]
    response = client.post('/decode', json={'received_hex': vector['received_hex']})
    assert response.status_code == 200
    assert response.json()['message_hex'] == vector['expected_message_hex']
    assert response.json()['corrected_positions'] == vector['error_positions']

def test_invalid_message_length():
    response = client.post('/encode', json={'message_hex': '00'})
    assert response.status_code == 422 and 'detail' in response.json()

def test_invalid_hex():
    response = client.post('/encode', json={'message_hex': 'zz' * 223})
    assert response.status_code == 422 and 'detail' in response.json()

def test_invalid_codeword_length():
    response = client.post('/decode', json={'received_hex': '00'})
    assert response.status_code == 422 and 'detail' in response.json()


def test_unknown_route():
    response = client.get('/unknown')
    assert response.status_code == 404 and 'detail' in response.json()


def test_uncorrectable_errors_return_409(vectors):
    word = bytearray.fromhex(vectors['vectors'][0]['codeword_hex'])
    for i in range(17):
        word[i] ^= (i + 1)
    response = client.post('/decode', json={'received_hex': word.hex()})
    assert response.status_code == 409
    assert 'detail' in response.json()
