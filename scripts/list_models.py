#!/usr/bin/env python
"""List the models available through the Groq API.

Used when selecting a model for keyword generation. Not part of the pipeline.

Usage:
    python scripts/list_models.py
"""

import logging

from groq import Groq

from fashion_trends import setup_logging

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    setup_logging()
    for m in Groq().models.list().data:
        logger.info(m.id)
