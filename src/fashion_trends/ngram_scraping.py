"""Stage 2: scrape normalized frequencies from the Google Books Ngram API.

Reads the keyword list produced by stage 1 and fetches one timeseries per
keyword, writing a long-format table with one row per (keyword, year).

Design notes:
  - Resumable. Results are checkpointed after every keyword, and a re-run
    skips keywords already present in the output file. A crash, a rate
    limit, or a closed laptop costs you one keyword, not the whole scrape.
  - Retries with exponential backoff on transient network/HTTP errors.
  - A keyword that returns an empty payload is recorded as a *failure*, not
    as a row of zeros. A term Google has no data for and a term that is
    genuinely absent from the corpus are different things, and silently
    conflating them would poison every downstream feature.
"""

import os
import time
from typing import Iterable

import pandas as pd
import requests

from . import config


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
        ValueError: if the API returns no usable timeseries for the keyword.
        requests.RequestException: if every retry attempt fails.
    """
    params = {
        "content": keyword,
        "year_start": year_start,
        "year_end": year_end,
        "corpus": config.NGRAM_CORPUS,
        "smoothing": config.NGRAM_SMOOTHING,
        "case_insensitive": str(config.NGRAM_CASE_INSENSITIVE).lower(),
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

            # case_insensitive=true makes the API return an aggregated
            # "(All)" series whose length still matches the year range; if it
            # ever doesn't, fail loudly rather than silently misaligning years.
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
                print(f"  retry {attempt + 1}/{max_retries - 1} for '{keyword}' in {backoff:.1f}s ({exc})")
                time.sleep(backoff)

    raise RuntimeError(f"Failed to fetch '{keyword}' after {max_retries} attempts") from last_error


def load_keywords(path: str = config.RAW_KEYWORDS_PATH) -> list[str]:
    """Load the deduplicated, normalized keyword list from stage 1."""
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Keyword file not found at '{path}'. Run the keyword generation stage first."
        )
    df = pd.read_csv(path)
    keywords = (
        df["keyword"].astype(str).str.strip().str.lower().drop_duplicates().tolist()
    )
    return keywords


def scrape_keywords(
    keywords: Iterable[str],
    output_path: str = config.NGRAM_RAW_PATH,
    failed_path: str = config.NGRAM_FAILED_PATH,
) -> pd.DataFrame:
    """Scrape every keyword, checkpointing after each so the run is resumable."""
    keywords = list(keywords)

    # Resume: skip anything already scraped in a previous run.
    if os.path.exists(output_path):
        existing = pd.read_csv(output_path)
        already_done = set(existing["keyword"].unique())
        remaining = [k for k in keywords if k not in already_done]
        print(f"Resuming: {len(already_done)} keywords already scraped, {len(remaining)} to go.")
    else:
        existing = pd.DataFrame(columns=["keyword", "year", "frequency"])
        remaining = keywords
        print(f"Starting fresh: {len(remaining)} keywords to scrape.")

    if not remaining:
        print("Nothing to do — all keywords already scraped.")
        return existing

    session = requests.Session()
    session.headers.update({"User-Agent": config.NGRAM_USER_AGENT})

    collected: list[dict] = []
    failed: list[str] = []

    for idx, keyword in enumerate(remaining, start=1):
        print(f"[{idx}/{len(remaining)}] {keyword}")
        try:
            collected.extend(fetch_keyword_timeseries(keyword, session))
        except (RuntimeError, Exception) as exc:  # noqa: B014 - log and continue
            print(f"  FAILED: {exc}")
            failed.append(keyword)

        # Checkpoint after every keyword so an interrupted run loses at most one.
        if collected:
            checkpoint = pd.concat(
                [existing, pd.DataFrame(collected)], ignore_index=True
            )
            checkpoint.to_csv(output_path, index=False)

        time.sleep(config.NGRAM_SLEEP_SECONDS)

    df_ngrams = pd.concat([existing, pd.DataFrame(collected)], ignore_index=True)
    df_ngrams.to_csv(output_path, index=False)

    if failed:
        pd.DataFrame({"keyword": failed}).to_csv(failed_path, index=False)
        print(f"\n{len(failed)} keyword(s) failed; written to '{failed_path}'")
        print("Re-running this script will retry only the missing keywords.")

    print(f"\nCollected {len(df_ngrams)} rows across {df_ngrams['keyword'].nunique()} keywords.")
    return df_ngrams


def run() -> None:
    """Orchestrate stage 2."""
    os.makedirs(config.DATA_DIR, exist_ok=True)
    keywords = load_keywords()
    scrape_keywords(keywords)
