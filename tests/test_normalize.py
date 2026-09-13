# tests/test_normalize.py
from exercises.normalize import normalize


def test_normalize_basic():
    assert normalize("  Hello   WORLD ") == "hello world"

def test_normalize_keeps_case_when_asked():
    assert normalize("Hello WORLD", lowercase=False) == "Hello WORLD"
