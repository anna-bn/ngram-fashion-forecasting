#!/usr/bin/env python
"""CLI entry point for the feature engineering pipeline stage.

Refuses to overwrite an existing feature table; delete it first to rebuild.

Usage:
    python scripts/build_features.py
"""

from fashion_trends import feature_engineering

if __name__ == "__main__":
    feature_engineering.run()
