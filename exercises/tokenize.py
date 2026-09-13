# src/tokenize.py

from typing import List

from exercises.normalize import normalize


def tokenize(text: str, lowercase: bool = True) -> List[str]:
    cleaned = normalize(text, lowercase=lowercase)
    if not cleaned:
        raise ValueError("Text is empty.")
    return cleaned.split()


if __name__ == "__main__":
    print(tokenize("  Hello   WORLD "))
