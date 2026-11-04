#!/usr/bin/env python
"""CLI entry point for the results stage.

Usage:
    python scripts/run_results.py
"""

from fashion_trends import modelling, setup_logging

if __name__ == "__main__":
    setup_logging()
    modelling.results()
