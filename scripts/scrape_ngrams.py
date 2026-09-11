#!/usr/bin/env python
"""CLI entry point for the ngram scraping pipeline stage.

Resumable: re-running skips keywords already present in the output file,
so an interrupted scrape can simply be restarted.

Usage:
    python scripts/scrape_ngrams.py
"""

from fashion_trends import ngram_scraping

if __name__ == "__main__":
    ngram_scraping.run()
