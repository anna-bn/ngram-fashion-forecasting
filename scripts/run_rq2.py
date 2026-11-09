#!/usr/bin/env python
"""CLI entry point for the RQ2 experiment.

Usage:
    python scripts/run_rq2.py
"""

from fashion_trends import experiments, setup_logging

if __name__ == "__main__":
    setup_logging()
    experiments.rq2()
