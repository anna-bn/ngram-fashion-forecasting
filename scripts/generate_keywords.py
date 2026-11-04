#!/usr/bin/env python
"""CLI entry point for the keyword-generation pipeline stage.

Setup (once, from repo root):
    pip install -e .
    export GROQ_API_KEY="your-key-here"

Usage:
    python scripts/generate_keywords.py
"""

from fashion_trends import keyword_generation, setup_logging

if __name__ == "__main__":
    setup_logging()
    keyword_generation.run()
