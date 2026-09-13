# tests/test_cleaner.py
import pytest

from exercises.cleaner import TextNormalizer


@pytest.mark.parametrize("text,expected", [
    ("  Hello   WORLD ", "hello world"),
    ("Spam", "spam"),
    ("MiXeD CaSe", "mixed case"),
])
def test_normalize_lowercases(text, expected):
    assert TextNormalizer(lowercase=True).normalize(text) == expected


@pytest.mark.parametrize("text,expected", [
    ("Hello   WORLD", 2),
    ("Spam", 1),
    ("one two three", 3),
])
def test_token_count(text, expected):
    assert TextNormalizer().token_count(text) == expected


@pytest.mark.parametrize("text", ["", "   ", "\t\n"])
def test_empty_text_raises(text):
    with pytest.raises(ValueError):
        TextNormalizer().tokenize(text)
