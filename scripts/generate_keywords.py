#!/usr/bin/env python
"""CLI entry point for the keyword-generation pipeline stage.

Setup (once, from repo root):
    pip install -e .
    export GROQ_API_KEY="your-key-here"

Usage:
    python scripts/generate_keywords.py
"""

from fashion_trends import keyword_generation

if __name__ == "__main__":
    keyword_generation.run()
