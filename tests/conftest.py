import json
from pathlib import Path
import pytest

@pytest.fixture(scope="session")
def vectors():
    path = Path(__file__).resolve().parents[1] / "data" / "test_vectors.json"
    return json.loads(path.read_text(encoding="utf-8"))
