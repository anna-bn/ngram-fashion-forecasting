#!/usr/bin/env python
"""CLI entry point for the split stage.

Usage:
    python scripts/run_split.py
"""

from fashion_trends import modelling, setup_logging

if __name__ == "__main__":
    setup_logging()
    modelling.split()
