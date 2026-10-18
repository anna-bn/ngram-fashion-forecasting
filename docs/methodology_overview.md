# methodology_overview

# Methodology Overview

**Deliverable D3, Capstone PortfolioStudent:** Anna Busari Nasiru (u276920)
**Supervisor:** dr. Javad Pourmostafa R. Sh.
**Repository:** `[ADD GITLAB LINK]`**Date:** 17 Oct 2026

---

## Purpose of this document

This Methodology Overview documents the implementation of the machine learning
pipeline for this capstone and the reasoning behind each methodological choice.
It is written so that a reader with access to the source data can reproduce the
results. It should be read alongside:

- Literature Review: `[ADD LINK]`
- Project Requirements: `[ADD LINK]`
- Exploratory Data Analysis: [`notebooks/EDA.ipynb`](../notebooks/EDA.ipynb)
- Data documentation: [`data/README.md`](../data/README.md)
- Repository overview: [`README.md`](../README.md)

---

## 1. Research question and strategy

Existing fashion forecasting models are trained on datasets spanning months to a
few years, which cannot contain the multi-decade cycles fashion is theorised to
follow. This project evaluates whether word frequencies from the Google Books
corpus, spanning 1900 to 2019, carry predictive information about the relative
cultural prominence of women’s fashion terms.

**Main question:** To what extent can word frequency signals extracted from the
Google Books corpus forecast the relative cultural prominence of fashion terms
at a five-year horizon?

|  | Sub-question | Implemented by |
| --- | --- | --- |
| RQ1 | How does the length of the historical input window affect predictive performance? | `features.features_for_window()` over 5, 10, 15 and 20 years |
| RQ2 | How does a linear baseline (Ridge) compare to a tree-based approach (XGBoost)? | Both fitted on identical folds and feature sets |
| RQ3 | Is the 20-year cycle present in lexical data, and does it carry predictive value? | 20-year autocorrelation per keyword; ablation of the cyclicality feature group |

Each sub-question is answered using the same walk-forward procedure, changing
only the feature set or the model between conditions.

---

## 2. Pipeline overview

![Pipeline flowchart](methodology_overview/f0ea5dd3-d900-4fe3-ad24-dbdd6f25c0f9.png)

*Figure 1: Data flow from keyword generation (A) to evaluation (H). Stage A.1 validates the keyword list and does not feed the modelling pipeline.*

| Stage | Module | Make target |
| --- | --- | --- |
| A, A.1 | `fashion_trends/keyword_generation.py` , `scripts/annotation_agreement.py`, `.R` | `make keywords` |
| B | `fashion_trends/ngram_scraping.py` | `make scrape` |
| C,D | `fashion_trends/feature_engineering.py`, `features.py` | `make features` |
| E | `fashion_trends/modelling.py` | `make split` |
| F, G | `fashion_trends/drift.py`, `modelling.py` | `make train` |
| G | `fashion_trends/modelling.py` | `make predict` |
| H | `fashion_trends/modelling.py` | `make results` |

`make all` runs stages A through H in order. All thresholds are declared in
`fashion_trends/config.py`, so every parameter referenced below is a named
constant.

---

## 3. Dataset

### 3.1 Source and access

Data were obtained from the Google Books Ngram Viewer JSON endpoint, with parameters fixed in `ngram_scraping.fetch_keyword_timeseries()`: corpus 26 (English 2019), years
1900 to 2019, `case_insensitive=true`, `smoothing=0`.

Smoothing is deliberately disabled, because the API applies a centered moving
average, so a smoothed value at year *t* would incorporate values from *t+1*
onward. Since the target is defined at *t+5*, smoothing would place future information inside the predictors.

Collection ran once, with a 1.2 second delay between requests and up to three
attempts per keyword. Of 269 keywords submitted, 261 returned usable series and
7 failed, producing 31,440 rows. Failures are recorded in
`data/ngram_failed_keywords.csv` .

### 3.2 Keyword generation

40 keywords per decade across 12 decades were generated with an LLM,
constrained to specific garments documented in that decade and to one or two
words for Ngram compatibility.

The list was initially generated with `qwen/qwen3.8-27b` at `temperature=0`, and
that output was used throughout the project, including the human validation
described in §3.3. When the pipeline was re-run end-to-end to verify
reproducibility, the same model and settings produced degenerate output for one
decade, repeating a single token for most of the requested keywords. The
generation model was therefore changed to `openai/gpt-oss-120b`, which produced
463 rows covering 268 unique terms.

`temperature=0` makes sampling deterministic within a single request, but the
output still depends on the hosted model behaving consistently, which this case
shows cannot be assumed. The keyword list in use is therefore not the one that
was validated, which §3.3 addresses.

### 3.3 Human validation of the keyword list

Because the list is LLM output rather than a curated list, a stratified
random sample of six terms per decade (72 rows, 61 distinct keywords, seed 42)
was rated independently by three annotators: Jimin Lee, an independent fashion
designer, Ana Lomidze, a fashion design graduate, and Tanya Naumova, a fashion
merchandising graduate. None were involved in generating the keyword list. They
rated each term on two criteria: whether it unambiguously refers to clothing,
and whether it was a culturally notable trend in its assigned decade.

| Criterion | Unanimous | Kappa | Gwet’s AC1 |
| --- | --- | --- | --- |
| Unambiguous (3 raters) | 83.3% | Fleiss +0.190 (p = 0.005) | **+0.871, 95% CI [0.79, 0.95]** |
| Culturally prominent (2 raters) | 69.4% | Cohen +0.340 (p < 0.001) | **+0.469, 95% CI [0.25, 0.69]** |

Annotators judged terms unambiguous in roughly 92% of responses. When one
category dominates like this, two raters answering at random would agree most of
the time, and kappa corrects for that expected agreement. The correction is large
enough here to pull kappa toward zero even though the raters genuinely agree,
which is why Gwet’s AC1 is reported as the primary statistic and kappa alongside
it for comparability. Computed in `scripts/annotation_agreement.R`.

The ambiguity result validates the keyword list. Prominence agreement is weaker, but prominence was collected as a descriptive check rather than an inclusion filter, so it does not affect which terms enter the modelling sample.

The annotation was carried out on the earlier keyword list described in §3.2. Of
the 61 annotated terms, 24 appear in the list currently in use. The validation
therefore speaks to the generation procedure rather than to the specific list,
and the ambiguity result should be read with that limitation in mind. Resolving
this is the first item of outstanding work in §7.5.

### 3.4 Descriptive characteristics

Full exploratory analysis is in [`notebooks/EDA.ipynb`](../notebooks/EDA.ipynb). The findings that bear on methodological choices are summarised here.

Frequencies span 5.9 orders of magnitude, from 2.7e-11 to 2.3e-05. The interquartile range spans a factor of 45, from 9.3e-10 to 4.2e-08, so the spread is not driven by a few outliers.

![*Figure 2: Mean frequency per keyword, sorted. There is no natural grouping into common and rare terms.*](methodology_overview/image.png)

*Figure 2: Mean frequency per keyword, sorted. There is no natural grouping into common and rare terms.*

Between keyword variation is 2.3 times larger than within keyword variation. Features that encode level therefore carry more information about which term a row describes than about how that term is moving, while the target, being a ratio, is indifferent to level. This mismatch is examined in §7.3.

Zeros account for 25.6% of observations. Of these, 46% are leading, meaning the term had not yet entered use, and 54% interspersed, meaning the term sits close to the corpus detection threshold.

---

## 4. Preprocessing and feature engineering

### 4.1 Handling zeros

All features are computed on `log1p(frequency)`, which handles zeros safely since `log` is undefined at zero. Because every frequency falls far below 1, the transform leaves the values substantially unchanged, correlating with the untransformed series above 0.9999. 

### 4.2 Feature groups

Features are declared a priori in `fashion_trends/features.py`, which records
each feature’s conceptual group and its lookback horizon in years. Declaring the
registry before inspecting results is what makes RQ1 and RQ3 answerable.

| Group | Captures | Example features |
| --- | --- | --- |
| level | Where the term currently sits | `sig_t`, `sig_lag_*`, `roll_mean_*` |
| rate_of_change | Direction and speed of change | `slope_*yr`, `slope_accel_5` |
| variability | How much it fluctuates | `roll_std_*`, `cv_10` |
| position | Position relative to its own history | `ratio_prior_max_*`, `pct_rank_20`, `drawdown_from_peak`, `sig_z_*` |
| cyclicality | Whether it repeats on a ~20-year period | `autocorr_lag20`, `ratio_vs_lag20`, `diff_vs_lag20`, `years_since_peak` |
| lifecycle | Facts about the term’s existence | `years_since_first_appearance`, `nonzero_frac_10` |

The registry currently declares 38 features across 6 groups. Many columns are
near-identical by construction, since they summarise overlapping windows of the
same series: 12 pairs correlate above 0.99.  Attribution to a single column is therefore arbitrary, which is why results are reported at group level. For the same reason, the cyclicality group supplies comparisons directly, such as `ratio_vs_lag20`, so that the linear model receives the same information as the tree model.

### 4.3 Missing values

`NaN` denotes a quantity that cannot be computed from the available history, and is distinct from a frequency of zero. XGBoost handles missing values natively and receives the feature matrix unaltered. Ridge requires complete input, so median imputation is applied inside the cross-validation loop, with imputation values estimated from training rows alone. The median is used rather than the mean because several features are right-skewed.

Missingness is concentrated in the long-window features. `autocorr_lag20`, which requires forty years of history, is undefined for 43.2% of rows. This constrains RQ3, since nearly half the sample cannot inform the cyclicality question. See Section 7 of `notebooks/EDA.ipynb`.

### 4.4 Target

```
target_log_5 = log( frequency[t+5] / frequency[t] )
```

The log ratio is symmetric in a way percentage change is not, which matters
because the model is scored on absolute error in both directions. A percentage
target is retained for interpretation and is never used for fitting. The distribution is sharply peaked with long thin tails, with an interquartile range of −0.193 to 0.385. 58.1% of observations are positive before correction.

![Figure 3. Distribution of `target_log_5`, with counts on a linear and a logarithmic axis.](methodology_overview/image%201.png)

Figure 3. Distribution of `target_log_5`, with counts on a linear and a logarithmic axis.

### 4.5 Filtering and its effect

Two filters stand between the raw data and the modelling table.

| Criterion | Rows removed | Justification |
| --- | --- | --- |
| Undefined target | 10,371 (33.1%) | The target is a ratio, so it has no value when frequency is zero at *t* or at *t+5* |
| Support: keyword contributes fewer than 40 rows | 1,091 | Cannot span the walk-forward folds |

This leaves 19,858 rows across 209 keywords. The exclusion is not random. Of the 10,371 rows removed, 8,039 have no frequency at year *t*, so no target exists. The remaining 2,332 reach zero within the five year horizon. Exclusions concentrate at both ends of the period, in early decades because terms had not yet entered use, and in the 2010s because the series ends in 2019. The support filter compounds this, removing 52 keywords whose median first appearance is 1954 against 1900 for those kept. The modelling sample is therefore weighted toward terms with long corpus histories, which limits what can be concluded about recently emerged vocabulary.

---

## 5. Splitting and leakage prevention

### 5.1 Walk-forward validation with an embargo

`drift.walk_forward_splits()` implements expanding-window validation: training
uses all observations at or before each cutoff, and testing a five-year window
beginning after an embargo of one forecast horizon. The embargo is required
because targets overlap, so a test window beginning at *T+1* would contain
outcomes already encoded in the training rows. Test windows therefore begin at
cutoff + 6.

| Cutoff | Train rows | Test window | Test rows |
| --- | --- | --- | --- |
| 1975 | 11,794 | 1981–1985 | 1,023 |
| 1980 | 12,810 | 1986–1990 | 1,029 |
| 1985 | 13,833 | 1991–1995 | 1,036 |
| 1990 | 14,862 | 1996–2000 | 1,041 |
| 1995 | 15,898 | 2001–2005 | 1,043 |
| 2000 | 16,939 | 2006–2010 | 1,044 |

A 2005 cutoff was evaluated and excluded, since the shared component changes direction during its test window and the projection fails. Both are discussed in §5.2.

### 5.2 Removing the shared component

The mean five-year change across all keywords varies systematically over time.
If changes were independent across terms, the yearly mean would vary with a
standard deviation of approximately 0.053 given the number of keywords observed
per year. The observed standard deviation is 0.146, roughly 2.8 times larger,
indicating a component shared across keywords rather than sampling variation.

Part of that component is a property of the corpus rather than of fashion. Ten
words unrelated to clothing (chair, window, river, Tuesday, bread, mountain,
letter, garden, bridge, morning) show a similar pattern over the same period,
correlating with the fashion series at 0.49 (see Figure 4). But, amplitudes differ substantially, so the corpus-wide component accounts for only part of the variation.

![Figure 4: Yearly mean of `target_log_5` for fashion keywords and for ten unrelated control words.](methodology_overview/image%202.png)

Figure 4: Yearly mean of `target_log_5` for fashion keywords and for ten unrelated control words.

Subtracting the per-year mean computed across all keywords results in data leakage, because the mean for a test year is built from changes that only resolve after the forecast origin.

`drift.DriftCorrector` removes the same component using training rows only. Standing at cutoff *T*, the most recent fully resolved change is that of origin year *T − 5*; later origins are projected by carrying the last few observed years forward. The projection window was evaluated at two, three, five and eight years, with negligible difference between them, so the setting does not materially affect results.

The correction removes most of the shared component, but not all of it. When the component is rising, the projection underestimates it, so part of it stays in the test targets. The folds where this happens are also where the models gain most, which means the reported gain is somewhat higher than the term-specific signal alone.

---

## 6. Models and evaluation

### 6.1 Baselines and contenders

Two baselines establish whether the models have practical forecasting value at
all: naive persistence (predict no change) and historical mean (predict the
training mean). After correction these nearly coincide, since the corrected
training mean is close to zero. Failure to beat them implies no practical value
regardless of absolute error.

| Model | Rationale |
| --- | --- |
| Ridge regression | Linear comparison. Regularisation is required because the engineered features are near-collinear by construction. |
| XGBoost | Strong on structured tabular data and handles `NaN` natively, avoiding imputation of long-window features. |

Ridge tunes `alpha` over a 25-point logarithmic grid inside each training fold
via `RidgeCV`. XGBoost is fitted with `reg:absoluteerror` so the training objective matches the reporting metric. `[XGBoost has not been implemented yet.]`

### 6.2 Metrics

MAE is the primary evaluation metric, since the target is heavy-tailed and the extremes are not predictable from the available features. MSE and R² are reported for comparability with the forecasting literature.

Directional accuracy is secondary and is reported against the observed
majority-class rate rather than against 50%, since the corrected target is not
balanced within every fold.

Performance is computed per fold and reported as a mean with the spread across folds, rather than pooled across all test rows. Since each keyword contributes up to 120 rows, per-keyword error is reported alongside.

---

## 7. Baseline model results

The baseline implementation is Ridge regression. The pipeline runs in four
stages, each writing its output to `results/`: `make split` defines the folds,
`make train` fits a drift corrector and a model per fold, `make predict` applies
them to the test rows, and `make results` aggregates.

### 7.1 Ridge does not outperform the baseline

| Cutoff | Baseline MAE | Ridge MAE | Gain |
| --- | --- | --- | --- |
| 1975 | 0.3751 | 0.4804 | −28.1% |
| 1980 | 0.3207 | 0.3595 | −12.1% |
| 1985 | 0.3132 | 0.3417 | −9.1% |
| 1990 | 0.3059 | 0.3890 | −27.2% |
| 1995 | 0.3542 | 0.4394 | −24.1% |
| 2000 | 0.2829 | 0.3481 | −23.1% |
| **Mean** | **0.3253** | **0.3930** | **−20.6%** |

Ridge loses to the historical mean in all six folds. R² is −0.235, and
directional accuracy falls 10.6 percentage points below the majority-class rate.
Per-keyword MAE has a median of 0.363, ranging from 0.114 for `spats` to 1.259
for `maxi dress`.

### 7.2 Error analysis

![*Figure 5: Prediction error overall and by fold.*](methodology_overview/error_distribution.png)

*Figure 5: Prediction error overall and by fold.*

The error distribution is centred above zero in every fold, with medians between
roughly 0.1 and 0.35, indicating that the model systematically under-predicts
rather than being wrong in both directions. This is consistent with the regularisation
strengths selected, which pull predictions toward the training mean while the
test targets sit above it. Spread is similar across folds, with outliers reaching
roughly ±3 in each, so no single fold accounts for the overall error.

Substituting a robust loss and restricting the feature set to shorter lookbacks were both evaluated and neither brought the linear model level with the baseline.

### 7.3 Pooled versus within-keyword structure

Pooled correlations between features and the target are near zero for every
feature. Within-keyword correlations, computed per keyword and then averaged,
reach −0.29 for `sig_t` and are above 0.2 in 138 of 209 keywords. The
relationship is therefore present in most terms but invisible when they are
pooled, since the baseline differences documented in §3.5 dominate the
comparison.

Binning `sig_t` into deciles shows the direction: the mean target falls from 0.73
in the lowest decile toward zero in the highest, and the standard deviation falls
with it. Terms at low frequency are both more likely to rise and far more
variable, while terms at high frequency barely move.

### 7.4 Comparison model

`[Coming soon...]`

### 7.5 Outstanding work

- Aligning the annotation with the keyword list in use, either by re-annotating a sample, or by reverting to the validated list
- XGBoost hyperparameter tuning inside each fold, so that RQ2 compares two
equally tuned models
- RQ1 and RQ3 results on the current keyword set

---

## 8. Reproducibility and limitations

`make all` runs the full chain from keyword generation through to results, so a
Groq API key is required. The generated data is not committed, so a reviewer
cloning the repository regenerates the keyword list rather than reproducing the
one used here. 

Two limitations are worth stating directly. The keyword list is not reproducible. Generation depends on a hosted model that may change, which is what occurred in this case: the same model and settings produced a different output on a later run, as described in §3.2.

---

## References

`[ADD full citations]`

- Abrahamson, E., & Fairchild, G. (1999). Management fashion: Lifecycles,
triggers, and collective learning processes. *Administrative Science
Quarterly*, 44(4), 708–740.
- Kapoor, S., & Narayanan, A. (2022). Leakage and the reproducibility crisis in
ML-based science. arXiv:2207.07048.
- Kumar, N., & Sahu, M. (2010). The evolution of marketing history: a peek
through Google Ngram Viewer. *Asian Journal of Management Research*, 1, 415–426.
- Madsen, D. Ø., & Slåtten, K. (2022). The possibilities and limitations of using
Google Books Ngram Viewer in research on management fashions. *Societies*,
12(6), 171.
- Pechenick, E. A., Danforth, C. M., & Dodds, P. S. (2015). Characterizing the
Google Books corpus. *PLOS ONE*, 10(10).