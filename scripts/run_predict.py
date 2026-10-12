#!/usr/bin/env python
"""CLI entry point for the predict stage.

Usage:
    python scripts/run_predict.py
"""

from fashion_trends import modelling

if __name__ == "__main__":
    modelling.predict()
