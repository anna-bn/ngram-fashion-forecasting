# Data

`keywords_raw_1900_2019.csv` and `raw_ngram_frequencies.csv` are committed, so
`make all` runs from them without an application programming interface (API) key. Every other file here is produced by
the pipeline in `src/fashion_trends/` and can be rebuilt. See the root README for
how to regenerate the inputs.

The committed keyword list is the one this study uses. Regenerating it does not
reproduce it, since the output depends on a hosted model that may change.

---

## Pipeline order

```
keywords_raw_1900_2019.csv        stage A     (large language model)
  ├─> annotation_sheet_template.csv           (stratified sample, stage A.1)
  └─> raw_ngram_frequencies.csv   stage B     (Google Books Ngram API)
        ├─> ngram_failed_keywords.csv         (keywords the API returned nothing for)
        └─> master_features.csv   stages C, D (feature engineering)
```

---

## `keywords_raw_1900_2019.csv`

Fashion keywords generated per decade by a large language model.

| Column | Type | Description |
|---|---|---|
| `decade` | str | Decade the keyword was generated for, e.g. `1900-1909` |
| `id` | int | Row number within the decade (1–40), assigned by the model |
| `keyword` | str | The fashion term |

**Source**: generated with `qwen/qwen3.8-27b` via the Groq API at
`temperature=0`, with 40 keywords requested per decade across 12 decades (1900 to
2019). Six decades returned 39, giving 474 rows and 213 unique terms. The prompt
constrains terms to specific garments documented in the decade, limits length to
one or two words for Ngram compatibility, and excludes generic umbrella
words. See the full prompt in `src/fashion_trends/keyword_generation.py`.

**Reproducibility note**: the keyword set depends on the model and generation
settings. A different model, provider, or temperature would produce a
different list.

## `annotation_sheet_template.csv`

Stratified random sample drawn for human validation. 6 keywords per decade,
72 in total, sampled with `random_state=42`.

| Column | Type | Description |
|---|---|---|
| `decade` | str | Decade the keyword belongs to |
| `keyword` | str | The term being validated |
| `unambiguous` | str | Annotator judgement: does the term have a single fashion meaning? |
| `culturally_prominent` | str | Annotator judgement: was it prominent in that decade? |
| `annotator_notes` | str | Free text |

See annotator guidelines in `docs/annotation_guidelines.docx`.

The completed sheets from the three annotators are `annotation_A.xlsx`,
`annotation_B.xlsx` and `annotation_C.xlsx`. They are not committed.
`scripts/annotation_agreement.R` reads them and reports the agreement given in
the methodology overview (§3.3). Annotator C marked every term prominent, so the
prominence agreement uses Annotators A and B only.

## `raw_ngram_frequencies.csv`

Yearly normalised frequencies scraped from the Google Books Ngram API.

| Column | Type | Description |
|---|---|---|
| `keyword` | str | Lowercased, stripped fashion term |
| `year` | int | Observation year, 1900 to 2019 |
| `frequency` | float | Normalised frequency in the corpus that year |

**Source**: Google Books Ngram Viewer, corpus 26 (English 2019),
`smoothing=0`, `case_insensitive=true`.

The file holds 24,840 rows across 207 keywords, the 207 of the 213 generated
terms that returned a series.

## `ngram_failed_keywords.csv`

Keywords for which the API returned no usable series after all retries.
Written only when failures occur. These are recorded as failures rather than
as zero frequencies, so that missing data stays distinguishable from genuine
absence from the corpus. Re-running `make scrape` retries only these.

## `master_features.csv`

The modelling table. One row per (keyword, year) with engineered features and
the forecast target.

Key columns:

| Column | Description |
|---|---|
| `keyword`, `year` | Identifiers |
| `frequency` | Raw normalised frequency at year *t* |
| `sig_t` | `log1p(frequency)`, the base signal all features are built on |
| `target_log_5` | Five-year log ratio: `log(frequency[t+5] / frequency[t])` |
| `target_pct_5` | Percentage change, for interpretation only |

Feature columns, by group:

| Group | Columns | Captures |
|---|---|---|
| level | `sig_t`, `sig_lag_*`, `roll_mean_*` | Where the term sits |
| rate_of_change | `slope_*yr`, `slope_accel_5` | Direction and speed of change |
| volatility | `roll_std_*`, `cv_10` | How much it fluctuates |
| position | `ratio_prior_max_*`, `pct_rank_20`, `drawdown_from_peak`, `sig_z_*`, `sig_vs_expanding_mean` | Where it sits relative to its own history |
| cyclicality | `autocorr_lag20`, `ratio_vs_lag20`, `diff_vs_lag20`, `years_since_peak`, `years_since_trough` | Whether it repeats on a ~20-year period |
| lifecycle | `years_since_first_appearance`, `nonzero_frac_10` | Facts about the term's existence |

38 features across 6 groups.

Each feature's group and lookback window are declared in `src/fashion_trends/features.py`.

**Conventions:**

- All features are computed on `log1p(frequency)`. Because every frequency
  falls far below 1, this leaves the values substantially unchanged; its function
  here is to handle zeros, for which `log` is undefined.
- `NaN` means "not computable" (insufficient history), never zero.
- Corpus-wide drift is **not** removed here. Removing it requires a per-year
  cross-sectional mean that embeds future information, so the correction is
  applied per fold at modelling time via `fashion_trends.drift.DriftCorrector`.

**Filtering applied** (thresholds in `src/fashion_trends/config.py`):

1. Rows with an undefined target. The target is a ratio, so it has no value when
   the frequency is zero at *t* or at *t+5*. This removes 6,152 rows: 4,369 with zero frequency at *t*,
   1,023 whose outcome falls after 2019, and 760 where the term disappears.
2. Rows whose frequency at *t* falls below `NOISE_FLOOR`. This is set to 0, so no
   rows are removed on this basis.
3. Keywords contributing fewer than `MIN_ROWS_PER_KEYWORD` labelled rows, since
   they cannot span the walk-forward folds. This removes 530 rows across 24 keywords.

The modelling table holds 18,158 rows across 183 keywords.

Running `make features` prints the row count removed at each step.

---

## Known limitations

The corpus does not account for word ambiguity, so a term may carry meanings outside fashion. Publication lags behind actual trends by several years, meaning corpus peaks follow real-world peaks rather than coinciding with them, and frequency reflects cultural embeddedness in published text rather than consumer behaviour.
