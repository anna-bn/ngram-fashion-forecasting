"""Keyword generation: prompts an LLM per decade, parses the CSV it returns,
and draws a stratified sample for human annotation.
"""

import io
import logging
import os
import re
import time

import pandas as pd
from groq import Groq

from . import config

logger = logging.getLogger(__name__)


def get_groq_client() -> Groq:
    """Instantiate the Groq client using an API key from the environment.

    Raises:
        RuntimeError: if GROQ_API_KEY is not set.
    """
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY environment variable not set. "
            "Set it first, e.g.:\n    export GROQ_API_KEY='your-key-here'"
        )
    return Groq(api_key=api_key)


def generate_fashion_keywords(client: Groq, start_year: int, end_year: int) -> pd.DataFrame:
    """Query the LLM for 40 fashion keywords for a given decade and parse the CSV response."""
    prompt = f"""
You are an expert academic fashion historian. Generate exactly 40 distinct women's fashion trend keywords that were culturally prominent during {start_year}–{end_year} for a Google Books Ngram corpus study.

Output Format:
Return ONLY raw CSV content with three columns: id,category,keyword
Do not include markdown codeblocks, notes, or commentary.
Example:
id,category,keyword
1,Gowns,tea gown
2,Tops,shirtwaist
3,Outerwear,walking suit

Rules:
1. Specificity & No Umbrella Terms:
   - Identify specific physical garments or products.
   - Absolutely NO generic umbrella single-words (do NOT output bare words like "hat", "coat", "jacket", "shoe", "boot", "dress", "skirt", "glove").
   - Use the historically documented specific term (e.g., "picture hat", "dust coat", "button boot", "hobble skirt").
2. Strict Historical Grounding ({start_year}–{end_year}):
   - Use only terms documented in primary literature, department store catalogs, or fashion periodicals of this exact decade.
   - Strictly exclude modern garments (e.g., no leggings) or anachronisms from other centuries (no hoop skirts).
3. Tangible Items Only:
   - Must be manufactured or sewn physical clothing items, footwear, millinery, accessories, or textiles. No hairstyles, beauty trends, or body shapes.
4. Natural Category Distribution:
   - Assign each item to a relevant category (e.g., Gowns, Tops, Skirts, Outerwear, Undergarments, Millinery, Footwear, Accessories, Fabrics). You do NOT need equal numbers per category, but provide a natural historical distribution across the wardrobe.
5. Strict Uniqueness:
   - All 40 keywords must be completely unique. Never repeat a term.
6. Ngram Length Constraint:
   - Every keyword must be 1 or 2 words maximum (rarely 3 words only if it is a standard compound noun like Mary Jane shoe).
   - Never combine multiple descriptive adjectives (e.g., use satin slippers, never low-heeled satin slippers; use linen skirt, never high-waisted linen skirt).
   - Strictly confine terms to {start_year}–{end_year}; do not borrow silhouette staples from adjacent decades (e.g., no Victorian bustles in the 1900s, no 1910s hobble skirts before 1910).
7. Select keywords whose primary nominal form remained in use across subsequent 20th-century fashion revivals rather than terms that suffered complete lexical obsolescence (e.g., prefer 'pleated skirt' over 'bicycle skirt').
"""

    completion = client.chat.completions.create(
        model=config.KEYWORD_MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        frequency_penalty=0.8,
    )

    raw_output = completion.choices[0].message.content.strip()

    # Clean CSV
    lines = [line.strip() for line in raw_output.splitlines()]
    lines = [line for line in lines if line and not line.startswith("```")]

    csv_start_idx = 0
    for idx, line in enumerate(lines):
        if "keyword" in line.lower() or re.match(r"^1\s*[,;]", line):
            csv_start_idx = idx
            break

    cleaned_csv = "\n".join(lines[csv_start_idx:])

    # Read CSV into DataFrame
    df = pd.read_csv(io.StringIO(cleaned_csv), names=["id", "category", "keyword"], header=None, on_bad_lines="skip")
    df = df[df["id"].astype(str).str.lower() != "id"] # Drops the header if the model does include it
    df = df.dropna(subset=["keyword"])

    return df[["id", "keyword"]]


def generate_all_decades(
    client: Groq,
    start_year: int = config.START_YEAR,
    end_year_exclusive: int = config.END_YEAR_EXCLUSIVE,
    step: int = config.DECADE_STEP,
) -> pd.DataFrame:
    """Loop over every decade in range and concatenate the results into one DataFrame."""
    raw_list = []

    for decade_start in range(start_year, end_year_exclusive, step):
        decade_end = decade_start + (step - 1)
        decade_label = f"{decade_start}-{decade_end}"

        logger.info(f"Generating {decade_label}")

        df_decade = generate_fashion_keywords(client, decade_start, decade_end)
        df_decade.insert(0, "decade", decade_label)
        raw_list.append(df_decade)

        time.sleep(config.SLEEP_BETWEEN_CALLS_SECONDS)

    return pd.concat(raw_list, ignore_index=True)


def build_annotation_sample(
    raw_df: pd.DataFrame,
    sample_size: int = config.SAMPLE_SIZE_PER_DECADE,
    seed: int = config.RANDOM_SEED,
) -> pd.DataFrame:
    """Clean the raw keywords and draw a stratified random sample for human annotation."""
    clean_df = raw_df.copy()
    clean_df["keyword"] = clean_df["keyword"].astype(str).str.strip().str.lower()
    clean_df = clean_df.drop_duplicates(subset=["decade", "keyword"])

    validation_sample = (
        clean_df.groupby("decade")
        .sample(n=sample_size, random_state=seed)
        .reset_index(drop=True)
    )

    validation_sheet = validation_sample[["decade", "keyword"]].copy()
    validation_sheet["unambiguous"] = ""
    validation_sheet["culturally_prominent"] = ""
    validation_sheet["annotator_notes"] = ""

    return validation_sheet


def run() -> None:
    """Generate keywords and build the annotation sample.

    Skips either step if its output file already exists.
    """
    os.makedirs(config.DATA_DIR, exist_ok=True)

    if os.path.exists(config.RAW_KEYWORDS_PATH):
        logger.info(f"Skipping generation: found existing raw keywords file at '{config.RAW_KEYWORDS_PATH}'.")
        raw_df = pd.read_csv(config.RAW_KEYWORDS_PATH)
    else:
        client = get_groq_client()
        raw_df = generate_all_decades(client)
        raw_df.to_csv(config.RAW_KEYWORDS_PATH, index=False)
        logger.info(f"Saved {raw_df.shape[0]} rows to '{config.RAW_KEYWORDS_PATH}'")

    if os.path.exists(config.ANNOTATION_SHEET_PATH):
        logger.info(f"Annotation sheet already exists at '{config.ANNOTATION_SHEET_PATH}'.")
    else:
        validation_sheet = build_annotation_sample(raw_df)
        validation_sheet.to_csv(config.ANNOTATION_SHEET_PATH, index=False)
        logger.info(f"Exported {len(validation_sheet)} items to '{config.ANNOTATION_SHEET_PATH}'")
