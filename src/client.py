"""Демонстрационный HTTP-клиент: кодирует, портит слово и декодирует его."""
import argparse
import httpx


def introduce_errors(codeword_hex, count):
    """Вносит count воспроизводимых ошибок XOR в разные позиции слова."""
    if not 0 <= count <= 16:
        raise ValueError("Число ошибок должно быть от 0 до 16")
    word = bytearray.fromhex(codeword_hex)
    # Разнесённые позиции показывают исправление ошибок в разных частях слова.
    positions = [round(i * 254 / max(count - 1, 1)) for i in range(count)] if count else []
    for index, position in enumerate(positions):
        word[position] ^= (index + 1)
    return word.hex(), positions


def main():
    parser = argparse.ArgumentParser(description="Демонстрационный HTTP-клиент RS(255,223)")
    parser.add_argument("--url", default="http://127.0.0.1:8000", help="Адрес REST-сервиса")
    parser.add_argument("--errors", type=int, default=4, help="Количество искусственно вносимых ошибок (0–16)")
    parser.add_argument("--message", default=bytes(range(223)).hex(), help="Сообщение из 223 байт в hex; по умолчанию 00..de")
    args = parser.parse_args()
    if not 0 <= args.errors <= 16:
        parser.error("--errors должен быть в диапазоне от 0 до 16")
    try:
        message = bytes.fromhex(args.message)
    except ValueError:
        parser.error("--message должен быть корректной hex-строкой")
    if len(message) != 223:
        parser.error("--message должен содержать ровно 223 байта")

    with httpx.Client(base_url=args.url, timeout=30.0, trust_env=False) as client:
        health = client.get("/health")
        health.raise_for_status()
        print("Сервис:", health.json())
        encoded = client.post("/encode", json={"message_hex": message.hex()})
        encoded.raise_for_status()
        codeword_hex = encoded.json()["codeword_hex"]
        print("Кодовое слово получено:", len(bytes.fromhex(codeword_hex)), "байт")

        received_hex, positions = introduce_errors(codeword_hex, args.errors)
        print(f"Внесено ошибок: {args.errors}; позиции: {positions}")
        decoded = client.post("/decode", json={"received_hex": received_hex})
        decoded.raise_for_status()
        result = decoded.json()
        print("Исправленные позиции:", result["corrected_positions"])
        print("Исходное сообщение восстановлено:", result["message_hex"] == message.hex())


if __name__ == "__main__":
    main()
