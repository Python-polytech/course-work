from pydantic import BaseModel, Field, field_validator

class EncodeRequest(BaseModel):
    message_hex: str = Field(..., description="223 байта в шестнадцатеричном формате")
    @field_validator("message_hex")
    @classmethod
    def validate_hex(cls, value):
        try:
            raw = bytes.fromhex(value)
        except ValueError as exc:
            raise ValueError("message_hex должен содержать корректную hex-строку") from exc
        if len(raw) != 223:
            raise ValueError("Сообщение должно содержать ровно 223 байта")
        return value

class DecodeRequest(BaseModel):
    received_hex: str = Field(..., description="255 байт принятого кодового слова в hex")
    @field_validator("received_hex")
    @classmethod
    def validate_hex(cls, value):
        try:
            raw = bytes.fromhex(value)
        except ValueError as exc:
            raise ValueError("received_hex должен содержать корректную hex-строку") from exc
        if len(raw) != 255:
            raise ValueError("Кодовое слово должно содержать ровно 255 байт")
        return value

class EncodeResponse(BaseModel):
    codeword_hex: str

class DecodeResponse(BaseModel):
    message_hex: str
    codeword_hex: str
    corrected_positions: list[int]

class HealthResponse(BaseModel):
    status: str
    code: str
