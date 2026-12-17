from fastapi import APIRouter, HTTPException
from .schemas import EncodeRequest, DecodeRequest, EncodeResponse, DecodeResponse, HealthResponse
from .encoding import RS
from .exceptions import UncorrectableError, InvalidCodewordError

router = APIRouter()
_CODEC = RS()

@router.get("/health", response_model=HealthResponse)
def health():
    return {"status": "ok", "code": "RS(255,223)"}

@router.post("/encode", response_model=EncodeResponse)
def encode_endpoint(payload: EncodeRequest):
    try:
        result = _CODEC.encode(bytes.fromhex(payload.message_hex))
        return {"codeword_hex": bytes(result).hex()}
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@router.post("/decode", response_model=DecodeResponse)
def decode_endpoint(payload: DecodeRequest):
    try:
        message, codeword, positions = _CODEC.decode(bytes.fromhex(payload.received_hex))
        return {"message_hex": bytes(message).hex(), "codeword_hex": bytes(codeword).hex(), "corrected_positions": positions}
    except UncorrectableError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except (InvalidCodewordError, ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
