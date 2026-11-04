#!/usr/bin/env python
"""CLI entry point for the predict stage.

Usage:
    python scripts/run_predict.py
"""

from fashion_trends import modelling, setup_logging

if __name__ == "__main__":
    setup_logging()
    modelling.predict()
