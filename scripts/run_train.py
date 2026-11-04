#!/usr/bin/env python
"""CLI entry point for the train stage.

Usage:
    python scripts/run_train.py
"""

from fashion_trends import modelling, setup_logging

if __name__ == "__main__":
    setup_logging()
    modelling.train()
