
# src/cleaner.py
"""Public OOP wrapper around the normalize and tokenize modules."""

from typing import List

from exercises.normalize import normalize
from exercises.tokenize import tokenize


class TextNormalizer:
    """Normalize messy text before classification.

    Stores one setting (whether to lowercase) and delegates the work
    to src.normalize and src.tokenize.

    Attributes:
        lowercase: If True, fold text to lowercase.
    """

    def __init__(self, lowercase: bool = True) -> None:
        """Initialize the normalizer.

        Args:
            lowercase: If True, fold text to lowercase.
        """
        self.lowercase = lowercase

    def normalize(self, text: str) -> str:
        """Return cleaned text.

        Args:
            text: Raw message or title.

        Returns:
            Whitespace-collapsed text, optionally lowercased.

        Raises:
            ValueError: If text is None.
        """
        return normalize(text, lowercase=self.lowercase)

    def tokenize(self, text: str) -> List[str]:
        """Split cleaned text into words.

        Args:
            text: Raw message or title.

        Returns:
            Tokens after normalization.

        Raises:
            ValueError: If the text is empty after cleaning.
        """
        return tokenize(text, lowercase=self.lowercase)

    def token_count(self, text: str) -> int:
        """Return how many tokens remain after cleaning.

        Args:
            text: Raw message or title.

        Returns:
            Number of tokens.

        Raises:
            ValueError: If the text is empty after cleaning.
        """
        return len(self.tokenize(text))

if __name__ == "__main__":
    cleaner = TextNormalizer() #instantiation
    help(TextNormalizer.tokenize)
    message = "  The FAIR Principles: Findable, Accessible, Interoperable, Reusable "
    print("raw:        ", repr(message))
    print("normalized: ", cleaner.normalize(message))
    print("tokens:     ", cleaner.tokenize(message))
    print("token_count:", cleaner.token_count(message))
