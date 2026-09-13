# tests/test_tokenize.py
import pytest

from exercises.tokenize import tokenize


def test_tokenize_basic():
    assert tokenize("Hello   WORLD") == ["hello", "world"]


def test_tokenize_empty():
    with pytest.raises(ValueError):
        tokenize("   ")
