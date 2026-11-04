"""Ngram scraping: scrapes yearly frequencies from the Google Books Ngram API.

Writes one row per (keyword, year). A re-run skips keywords that have already
been scraped. Keywords that fail are written to a separate file, not stored as
zeros.
"""

import logging
import os
import time
from typing import Iterable

import pandas as pd
import requests

from . import config

logger = logging.getLogger(__name__)

# Progress is logged every this many keywords rather than for each one.
PROGRESS_EVERY = 25


def fetch_keyword_timeseries(
    keyword: str,
    session: requests.Session,
    year_start: int = config.NGRAM_YEAR_START,
    year_end: int = config.NGRAM_YEAR_END,
    max_retries: int = config.NGRAM_MAX_RETRIES,
) -> list[dict]:
    """Fetch one keyword's yearly frequencies.

    Returns:
        A list of {keyword, year, frequency} dicts, one per year.

    Raises:
        RuntimeError: if every retry attempt fails.
    """
    params = {
        "content": keyword,
        "year_start": year_start,
        "year_end": year_end,
        "corpus": 26,        # English 2019
        "smoothing": 0,
        "case_insensitive": "true",
    }
    years = list(range(year_start, year_end + 1))

    last_error: Exception | None = None
    for attempt in range(max_retries):
        try:
            response = session.get(
                config.NGRAM_URL,
                params=params,
                timeout=config.NGRAM_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            payload = response.json()

            if not payload:
                raise ValueError(f"No ngram data returned for '{keyword}'")

            timeseries = payload[0]["timeseries"]

            # Guard against year misalignment
            if len(timeseries) != len(years):
                raise ValueError(
                    f"Length mismatch for '{keyword}': got {len(timeseries)} "
                    f"points for {len(years)} years"
                )

            return [
                {"keyword": keyword, "year": year, "frequency": value}
                for year, value in zip(years, timeseries)
            ]

        except (requests.RequestException, ValueError, KeyError, IndexError) as exc:
            last_error = exc
            if attempt < max_retries - 1:
                backoff = config.NGRAM_SLEEP_SECONDS * (2**attempt)
                logger.warning(
                    f"Retry {attempt + 1}/{max_retries - 1} for '{keyword}' "
                    f"in {backoff:.1f}s ({exc})"
                )
                time.sleep(backoff)

    raise RuntimeError(f"Failed to fetch '{keyword}' after {max_retries} attempts") from last_error


def load_keywords(path: str = config.RAW_KEYWORDS_PATH) -> list[str]:
    """Load the deduplicated, normalized keyword list from keyword_generation."""
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Keyword file not found at '{path}'. Run the keyword generation stage first."
        )
    df = pd.read_csv(path).dropna(subset=["keyword"])
    keywords = (
        df["keyword"].astype(str).str.strip().str.lower().drop_duplicates().tolist()
    )
    return keywords


def scrape_keywords(
    keywords: Iterable[str],
    output_path: str = config.NGRAM_RAW_PATH,
    failed_path: str = config.NGRAM_FAILED_PATH,
) -> pd.DataFrame:
    """Scrape every keyword, skipping any already present in the output file."""
    keywords = list(keywords)

    if os.path.exists(output_path):
        existing = pd.read_csv(output_path)
        already_done = set(existing["keyword"].dropna().unique())
        remaining = [k for k in keywords if k not in already_done]
        logger.info(f"Resuming: {len(already_done)} already scraped, {len(remaining)} to go.")
    else:
        existing = pd.DataFrame(columns=["keyword", "year", "frequency"])
        remaining = keywords
        logger.info(f"Starting fresh: {len(remaining)} keywords to scrape.")

    if not remaining:
        logger.info("All keywords already scraped.")
        return existing

    session = requests.Session()
    session.headers.update({"User-Agent": config.NGRAM_USER_AGENT})

    collected: list[dict] = []
    failed: list[str] = []

    for idx, keyword in enumerate(remaining, start=1):
        if idx % PROGRESS_EVERY == 0 or idx == len(remaining):
            logger.info(f"[{idx}/{len(remaining)}] {keyword}")
        try:
            collected.extend(fetch_keyword_timeseries(keyword, session))
        except Exception as exc:
            logger.warning(f"Failed '{keyword}': {exc}")
            failed.append(keyword)

        time.sleep(config.NGRAM_SLEEP_SECONDS)

    df_ngrams = pd.concat([existing, pd.DataFrame(collected)], ignore_index=True)
    df_ngrams.to_csv(output_path, index=False)

    if failed:
        pd.DataFrame({"keyword": failed}).to_csv(failed_path, index=False)
        logger.warning(
            f"{len(failed)} keyword(s) failed; written to '{failed_path}'. "
            "Re-running will retry only the missing keywords."
        )

    logger.info(f"Collected {len(df_ngrams)} rows across {df_ngrams['keyword'].nunique()} keywords.")
    return df_ngrams


def run() -> None:
    """Load the keyword list and scrape frequencies for each."""
    os.makedirs(config.DATA_DIR, exist_ok=True)
    keywords = load_keywords()
    scrape_keywords(keywords)
