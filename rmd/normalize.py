# src/normalize.py

def normalize(text: str, lowercase: bool = True) -> str:
    if text is None:
        raise ValueError("Text is empty.")
    cleaned = " ".join(text.split())
    if lowercase:
        cleaned = cleaned.lower()
    return cleaned


if __name__ == "__main__":
    print(normalize("  Hello   WORLD "))
