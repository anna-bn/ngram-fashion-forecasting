"""fashion_trends: shared code for the fashion macro-trend forecasting thesis pipeline."""

import logging


def setup_logging(level: int = logging.INFO) -> None:
    """Configure logging for a pipeline run.

    Called once by each runner in scripts/. Modules only declare a logger, so
    that importing the package does not produce output on its own.
    """
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
