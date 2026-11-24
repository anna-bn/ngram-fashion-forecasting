# Methodology Overview

**Deliverable D3, Capstone Portfolio**<br>
**Student:** Anna Aioola Busari Nasiru (2161613)<br>
**Supervisor:** dr. Javad Pourmostafa R. Sh.<br>
**Repository:** [https://gitlab.uvt.nl/capstone/2026-fall/u276920](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/tree/old-keywords) (branch `old-keywords`)<br>
**Date:** 17 Oct 2026

---

## Purpose of this document

This Methodology Overview documents the implementation of the machine learning
pipeline for this capstone project and the reasoning behind each methodological choice.
It is written so that a reader with access to the source data can reproduce the
results. It should be read alongside:

- Literature Review: [`docs/literature_review.md`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/old-keywords/docs/literature_review.md)
- Exploratory Data Analysis (EDA): [`notebooks/EDA.ipynb`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/old-keywords/notebooks/EDA.ipynb)
- Data documentation: [`data/README.md`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/old-keywords/data/README.md)
- Repository overview: [`README.md`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/old-keywords/README.md)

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
| RQ1 | How does the length of the historical input window affect predictive performance? | `features.features_for_window()` over 5, 10, 15, 20 and 60 years, and all features |
| RQ2 | How does a linear baseline (Ridge regression) compare to a tree-based approach (XGBoost)? | Both fitted on identical folds and feature sets; Wilcoxon signed-rank test on per-keyword error |
| RQ3 | To what extent is the 20-year cycle found in images of women's clothing (Zajdela et al., 2026) present in lexical frequency data, and how much predictive value does it add? | Cycle signature per keyword, validated on simulated series; ablation of the cyclicality group and of `autocorr_lag20` alone |

Each sub-question is answered using the same walk-forward procedure, changing
only the feature set or the model between conditions.

---

## 2. Pipeline overview

![Pipeline flowchart](methodology_overview/pipeline_flowchart.png)

*Figure 1: Data flow from keyword generation (A) to evaluation (H) and the experiments (I). Stage A.1 validates the keyword list and does not feed the modelling pipeline.*

| Stage | Module | Make target |
| --- | --- | --- |
| A | `fashion_trends/keyword_generation.py` | `make keywords` |
| A.1 | `scripts/annotation_agreement.R` | none (run in R) |
| B | `fashion_trends/ngram_scraping.py` | `make scrape` |
| C,D | `fashion_trends/feature_engineering.py`, `features.py` | `make features` |
| E | `fashion_trends/modelling.py` | `make split` |
| F, G | `fashion_trends/drift.py`, `modelling.py` | `make train` |
| G | `fashion_trends/modelling.py` | `make predict` |
| H | `fashion_trends/modelling.py` | `make results` |
| I | `fashion_trends/experiments.py` | `make experiments` |

`make all` runs from the committed input data through to results, without an application programming interface (API) key. Shared thresholds are declared in
`fashion_trends/config.py`, model grids and settings in `modelling.py`, and the RQ3
settings in `experiments.py`, so every parameter referenced below is a named
constant.

---

## 3. Dataset

### 3.1 Source and access

Data were obtained from the Google Books Ngram Viewer JSON endpoint, with parameters fixed in `ngram_scraping.fetch_keyword_timeseries()`: corpus 26 (English 2019), years
1900 to 2019, `case_insensitive=true`, `smoothing=0`.

Smoothing is deliberately disabled, because the API applies a centred moving
average, so a smoothed value at year *t* would incorporate values from *t+1*
onward. Since the target is defined at *t+5*, smoothing would place future information inside the predictors.

Collection ran once, with a 1.2 second delay between requests and up to three
attempts per keyword. Of 213 unique keywords submitted, 207 returned usable series
and 6 did not. The scraped file holds 24,840 rows, 120 years for each keyword.

### 3.2 Keyword generation

40 keywords per decade across 12 decades were generated with a large language model (LLM),
constrained to specific garments documented in that decade and to one or two
words for Ngram compatibility.

The list was generated with `qwen/qwen3.8-27b` at `temperature=0`, producing 474
rows covering 213 unique terms. This list is used throughout the project, including
the human validation described in §3.3. When the pipeline was re-run end-to-end to
verify reproducibility, the same model and settings produced degenerate output for
one decade, repeating a single token for most of the requested keywords. A
replacement list generated with `openai/gpt-oss-120b` (463 rows, 268 unique terms)
was used for a time, and the original list was then restored because it is the one
the annotators validated.

`temperature=0` makes sampling deterministic within a single request, but the
output still depends on the hosted model behaving consistently, which this case
shows cannot be assumed. Regenerating the list therefore does not reproduce it, so
the original list and its scraped frequencies are committed to the repository (§8).

### 3.3 Human validation of the keyword list

Because the list is LLM output, a stratified
random sample of six terms per decade (72 rows, 61 distinct keywords, seed 42)
was rated independently by three annotators with backgrounds in fashion design
and merchandising, referred to as Annotators A, B and C. None were involved in
generating the keyword list. They rated each term on two criteria: whether it
unambiguously refers to clothing, and whether it was a culturally notable trend
in its assigned decade. Annotator C marked every term prominent, stating a lack
of the historical knowledge to judge, so prominence is analysed for Annotators A
and B only.

| Criterion | Unanimous | Kappa | Gwet’s AC1 |
| --- | --- | --- | --- |
| Unambiguous (3 raters) | 83.3% | Fleiss +0.190 (p = 0.005) | **+0.871, 95% confidence interval (CI) [0.79, 0.95]** |
| Culturally prominent (2 raters) | 69.4% | Cohen +0.340 (p < 0.001) | **+0.469, 95% CI [0.25, 0.69]** |

Annotators judged terms unambiguous in roughly 92% of responses. With one category dominating, kappa’s chance correction pulls the estimate toward zero even where raters genuinely agree, so Gwet’s AC1 is reported as the primary statistic and kappa alongside it for comparability. Computed in scripts/annotation_agreement.R.

The ambiguity result validates the keyword list. Prominence agreement is weaker, but prominence was collected as a descriptive check rather than an inclusion filter, so it does not affect which terms enter the modelling sample.

All 61 annotated terms are in the keyword list in use, so the validation applies
to that list directly.

### 3.4 Construct validity

Two checks compare the frequency signal with the annotators' prominence ratings (§3.3).

The first compares frequency levels across terms. Mean frequency during each
term's assigned decade is compared between terms rated prominent and not
prominent, using a two-sided Mann-Whitney U test. For both annotators, terms rated
not prominent have the higher median frequency (Annotator A: log10 frequency −7.21 against
−7.91, n = 31 and 38, p = 0.068; Annotator B: −6.34 against −7.81, n = 12 and 57,
p = 0.021). Three rows with zero frequency throughout their decade are excluded.

The second checks timing within each term. For the 34 terms rated prominent by
both annotators, the year of highest frequency, smoothed over nine years, is
compared with the midpoint of the assigned decade. 35% peak within ten years of
that midpoint, against 16% when decades are shuffled between terms (10,000
permutations, p = 0.001). The median peak falls 20 years after the midpoint.

These checks are run separately and are not part of the `make` pipeline.

### 3.5 Descriptive characteristics

Full exploratory analysis is in [`notebooks/EDA.ipynb`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/old-keywords/notebooks/EDA.ipynb). The findings that bear on methodological choices are summarised here.

Nonzero frequencies span 6.5 orders of magnitude, from 2.7e-11 to 9.4e-05. The interquartile range (IQR) spans a factor of 222, from 1.9e-09 to 4.2e-07, so the spread is not driven by a few outliers.

![*Figure 2: Mean frequency per keyword, sorted. There is no natural grouping into common and rare terms.*](methodology_overview/keyword_levels.png)

*Figure 2: Mean frequency per keyword, sorted. There is no natural grouping into common and rare terms.*

The standard deviation (SD) of log frequency between keywords is 3.6 times that within keywords. Features that encode level therefore carry more information about which term a row describes than about how that term is moving, while the target, being a ratio, is indifferent to level. This mismatch is examined in §7.3.

Finally, zeros account for 17.6% of observations. Of these, 30% are leading, meaning the term had not yet entered use, and 70% interspersed, meaning the term sits close to the corpus detection threshold; seven are trailing.

---

## 4. Preprocessing and feature engineering

### 4.1 Base transformation

All features are computed on `log1p(frequency)`, which handles zeros safely since `log` is undefined at zero. Because every frequency falls far below 1, the transform leaves the values substantially unchanged, correlating with the untransformed series above 0.9999. 

### 4.2 Feature groups

Features are declared a priori in `fashion_trends/features.py`, which records
each feature’s conceptual group and its lookback horizon in years. Declaring the
registry before inspecting results is what makes RQ1 and RQ3 answerable.

| Group | Captures | Example features |
| --- | --- | --- |
| level | Where the term currently sits | `sig_t`, `sig_lag_*`, `roll_mean_*` |
| rate_of_change | Direction and speed of change | `slope_*yr`, `slope_accel_5` |
| volatility | How much it fluctuates | `roll_std_*`, `cv_10` |
| position | Position relative to its own history | `ratio_prior_max_*`, `pct_rank_20`, `drawdown_from_peak`, `sig_z_*` |
| cyclicality | Whether it repeats on a ~20-year period | `autocorr_lag20`, `ratio_vs_lag20`, `diff_vs_lag20`, `years_since_peak` |
| lifecycle | Facts about the term’s existence | `years_since_first_appearance`, `nonzero_frac_10` |

The registry currently declares 38 features across 6 groups. Many columns are
near-identical by construction, since they summarise overlapping windows of the
same series: 35 pairs correlate above 0.99. Attribution to a single column is therefore arbitrary, which is why results are reported at group level. For the same reason, the cyclicality group supplies comparisons directly, such as `ratio_vs_lag20`, so that the linear model receives the same information as the tree model.

### 4.3 Missing values

`NaN` denotes a quantity that cannot be computed from the available history, and is distinct from a frequency of zero. XGBoost handles missing values natively and receives the feature matrix unaltered. Ridge requires complete input, so median imputation is fitted within each training fold, with imputation values estimated from training rows alone. The median is used rather than the mean because several features are right-skewed.

Missingness is concentrated in the long-window features. `autocorr_lag20`, for example, requires sixty years of history and is undefined for 45.5% of rows. This constrains RQ3, since nearly half the sample cannot inform the cyclicality question. See [EDA §7](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/old-keywords/notebooks/EDA.ipynb#7-features-missingness-and-redundancy).

### 4.4 Target

```
target_log_5 = log( frequency[t+5] / frequency[t] )
```

The log ratio is symmetric in a way percentage change is not, which matters
because the model is scored on absolute error in both directions. A percentage
target is retained for interpretation and is never used for fitting. The distribution is sharply peaked with long thin tails, with an IQR of −0.149 to 0.293. 57.0% of observations are positive before the correction described in §5.2.

![Figure 3. Distribution of `target_log_5`, with counts on a linear and a logarithmic axis.](methodology_overview/target_distribution.png)

Figure 3. Distribution of `target_log_5`, with counts on a linear and a logarithmic axis.

### 4.5 Filtering and its effect

Two filters are applied to the raw data. The first removes individual rows where
the target is undefined, and the second removes whole keywords that do not have enough rows left to be used.

| Filter | Criterion | Rows removed | Justification |
| --- | --- | --- | --- |
| 1. Undefined target | Frequency zero at year *t* | 4,369 | Relative change from zero has no finite value, since the ratio divides by zero |
| | Outcome after 2019 | 1,023 | The value at *t+5* falls beyond the end of the series and is not observed |
| | Frequency reaches zero within the horizon | 760 | The log of zero is undefined, so a disappearance has no value on the log scale |
| 2. Support | Keyword has fewer than 40 rows | 530 | Too few rows to span the walk-forward folds |

This leaves 18,158 rows across 183 keywords, but the exclusion is not random. Zero
frequencies at year *t* fall mostly in the early decades, before terms entered use,
and the unobserved outcomes are the last five years of every series. The 760
disappearances, together with emergences among the zero-frequency rows, are the
only excluded outcomes of real interest that the target cannot express. The
support filter[^support] removes 24 keywords whose median first appearance is 1921,
compared to 1900 for those kept, so the sample leans slightly toward terms with
long histories in the corpus.

[^support]: The threshold of 40 rows follows from the walk-forward design. The last
year with an observed outcome is 2014, so a keyword with at least 40 labelled rows
must have its first labelled row in 1975 or earlier, the first training cutoff.
Every keyword kept therefore contributes training data to every fold.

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
| 1975 | 11,119 | 1981–1985 | 888 |
| 1980 | 11,999 | 1986–1990 | 899 |
| 1985 | 12,887 | 1991–1995 | 907 |
| 1990 | 13,786 | 1996–2000 | 909 |
| 1995 | 14,693 | 2001–2005 | 912 |
| 2000 | 15,602 | 2006–2010 | 914 |

A 2005 cutoff was evaluated and excluded, since the shared component changes direction during its test window and the projection described in §5.2 then fails.

### 5.2 Removing the shared component

The mean five-year change across all keywords varies systematically over time.
If changes were independent across terms, the yearly mean would vary with an
SD of approximately 0.048 given the number of keywords observed
per year. However, the observed SD is 0.125, roughly 2.6 times larger,
indicating a component shared across keywords rather than sampling variation.

Part of that component is a property of the corpus rather than of fashion. Ten
words unrelated to clothing (chair, window, river, Tuesday, bread, mountain,
letter, garden, bridge, morning) show a similar pattern over the same period,
correlating with the fashion series at 0.60 (see Figure 4). However, the amplitudes differ substantially, so the corpus-wide component accounts for only part of the variation.

![Figure 4: Yearly mean of `target_log_5` for fashion keywords and for ten unrelated control words.](methodology_overview/shared_component.png)

Figure 4: Yearly mean of `target_log_5` for fashion keywords and for ten unrelated control words.

Subtracting the per-year mean computed across all keywords results in data leakage, because the mean for a test year is built from changes that only resolve after the forecast origin.

`drift.DriftCorrector` removes the same component using training rows only. Standing at cutoff *T*, the most recent fully resolved change is that of origin year *T − 5*; later origins are projected by carrying the last few observed years forward. The projection window was evaluated at two, three, five and eight years, with negligible difference between them, so the setting does not materially affect results.

The correction removes most of the shared component, but not all of it. When the component is rising, the projection underestimates it, so part of it stays in the test targets. This is clearest in the 1995 fold, where the mean corrected test target is +0.25 against a training mean close to zero, and where XGBoost, with a mean prediction of +0.14, gains most (17.9%). Part of the reported gain may therefore reflect the shared component rather than the term-specific signal alone. The pattern does not hold in every fold: the 1985 fold gives XGBoost its second largest gain (15.4%) with a mean corrected test target of only +0.02.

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
| Ridge regression | Linear baseline. Regularisation is required because the engineered features are near-collinear by construction. |
| XGBoost | Strong on structured tabular data and handles `NaN` natively, avoiding imputation of long-window features. |

Ridge is fitted as a pipeline of median imputation (§4.3), standardisation and
`RidgeCV`, all within each training fold, with `alpha` tuned over a 25-point
logarithmic grid from 0.01 to 10,000. XGBoost is fitted with `reg:absoluteerror`, so the training
objective matches the reporting metric. Its tree depth (3, 4 or 6) and minimum
child weight (10, 20 or 50) are selected on an inner validation window: the last
five years of the fold's training rows, separated from the inner training rows by
the same five-year embargo as the outer split (`modelling.inner_split()`). The
number of trees, up to 1,000, is set by early stopping after 50 rounds without
improvement, and the model is then refitted on all training rows with the selected
settings. The learning rate (0.05) and row and column subsampling (0.8) are fixed.
The selected settings are written to `results/models/tuning.csv` (§7.4).

### 6.2 Metrics

Mean absolute error (MAE) is the primary evaluation metric, since the target is heavy-tailed and the extremes are not predictable from the available features. Mean squared error (MSE) and R² are reported for comparability with the forecasting literature.

Directional accuracy is secondary and is reported against the observed
majority-class rate rather than against 50%, since the corrected target is not
balanced within every fold.

Performance is computed per fold and reported as a mean with the spread across folds, rather than pooled across all test rows. Since each keyword contributes up to 30 test rows, per-keyword error is reported alongside.

### 6.3 Experiments for the research questions

The experiments are implemented in `fashion_trends/experiments.py` and run with
`make experiments` after `make all`, writing to `results/experiments/`. RQ1 and the
RQ3 ablation re-run the full walk-forward procedure for each condition, with the
drift correction and both models fitted inside each fold, so conditions differ only
in their features.

**RQ1.** Each feature's lookback is declared in the registry (§4.2). Conditions keep
only the features with a lookback of at most 5, 10, 15, 20 or 60 years, giving 9,
18, 22, 31 and 32 features, against 38 for all features. `autocorr_lag20` is the
only feature with a 60-year lookback, and the six features without a bound
(expanding or since-inception) enter only with all features. Because the conditions
differ in both lookback and number of features, the comparison does not isolate
history length on its own.

**RQ2.** Each keyword's MAE over all its test rows is the unit of comparison, since
rows within a keyword are not independent. Paired differences between models are
tested with a Wilcoxon signed-rank test across the 183 keywords.
`ridge_prediction_shift()` splits the difference between Ridge's mean prediction on
the test and training rows into contributions per feature group, to show which
groups shift its predictions between training and test years.

**RQ3, presence.** The 128 keywords with a nonzero frequency in at least 90% of years
are log-transformed, with interior gaps interpolated, and a centred 41-year rolling
mean is removed so that long-run trends do not inflate autocorrelation at every
lag. A 20-year cycle makes values ten years apart move in opposite directions and
values twenty years apart move together, so a keyword shows the cycle signature
when its autocorrelation is negative at lag 10 and positive at lag 20
(`cycle_signature()`). The check needs no null model. A lag profile comparing each
keyword with first-order autoregressive (AR(1)) surrogates (`cycle_presence()`) is also produced, but the real
series are more persistent than AR(1) at short lags, so it is used descriptively
only. The signature check is validated on 1,000 simulated series with a random
linear trend and AR(1) noise (coefficient 0.6), with
and without a 20-year cycle of amplitude 0.8 on the log scale and random phase
(`simulate_panel()`, `signature_validation()`).

To check whether a cycle that weakened after the 1980s (Zajdela et al., 2026) is
diluted over the full series, the signature is also computed on the filtered values
from 1920 to 1979 only (`EARLY_PERIOD`), with reference rates from the same
simulated series. Near 1979 the centred filter draws on values up to 1999.

**RQ3, predictive value.** Each feature group is removed in turn, and
`autocorr_lag20` on its own. Each condition is compared with the full feature set
by the number of folds in which it is worse, and by a Wilcoxon signed-rank test on
per-keyword error, as in RQ2 (`ablation_significance()`). *p*-values are not
corrected for the 14 comparisons.

---

## 7. Results

The pipeline runs in four stages, each writing its output to `results/`:
`make split` defines the folds, `make train` fits a drift corrector and both models
per fold, `make predict` applies them to the test rows, and `make results`
aggregates. `make experiments` writes the research question results to
`results/experiments/`.

### 7.1 Ridge and XGBoost against the baselines

| Cutoff | Baseline MAE | Ridge MAE | Ridge gain | XGBoost MAE | XGBoost gain |
| --- | --- | --- | --- | --- | --- |
| 1975 | 0.3186 | 0.3734 | −17.2% | 0.2928 | +8.1% |
| 1980 | 0.2884 | 0.3284 | −13.9% | 0.2779 | +3.7% |
| 1985 | 0.2966 | 0.3110 | −4.8% | 0.2509 | +15.4% |
| 1990 | 0.2622 | 0.3139 | −19.7% | 0.2656 | −1.3% |
| 1995 | 0.3409 | 0.3860 | −13.2% | 0.2799 | +17.9% |
| 2000 | 0.2775 | 0.3170 | −14.2% | 0.2675 | +3.6% |
| **Mean** | **0.2974** | **0.3383** | **−13.8%** | **0.2724** | **+7.9%** |

XGBoost beats the historical mean in five of six folds and Ridge in none, with an
SD of the gain across folds of 7.4 and 5.0 percentage points.
Naive persistence (MAE 0.2982) performs almost the same as the historical mean.
R² is 0.111 for XGBoost and −0.128 for Ridge. Directional accuracy is 62.1% for
XGBoost and 50.6% for Ridge, against a majority-class rate of 62.7%. Per-keyword
MAE has a median of 0.215 for XGBoost, 0.299 for Ridge and 0.222 for the
historical mean; the hardest keyword for all three is `cargo pants`, with MAE
above 1.09.

### 7.2 Error analysis

![*Figure 5: Prediction error for each model, overall and by fold.*](methodology_overview/error_distribution_both_models.png)

*Figure 5: Prediction error for each model, overall and by fold.*

The errors of both models are centred above zero in every fold, so both
under-predict, Ridge more so: its median error lies between 0.11 and 0.30, against
0.02 and 0.12 for XGBoost. Ridge's mean prediction on the test rows lies 0.05 to
0.11 below its mean on the training rows in every fold, while the corrected
training mean is close to zero. Split by feature group
(`results/experiments/rq2_ridge_shift.csv`), this shift comes mainly from the
lifecycle group in the earlier folds and the position group in the later ones,
partly offset by the cyclicality group. Within the lifecycle group,
`years_since_first_appearance` rises by one each year, so its values are higher in
every test window than in the training rows. Spread is similar across folds, with
the largest absolute errors between about 1.8 and 3.3 per fold, so no single fold
accounts for the overall error.

Restricting the features to five-year lookbacks brings Ridge level with the
baseline (+0.9%, §7.5), and so does removing the position group (MAE 0.2969, +0.2%;
`rq3_ablation.csv`).

### 7.3 Pooled versus within-keyword structure

Correlations between features and the target are near zero when computed across all keywords at once: −0.04 for `sig_t`. Computed within each keyword and then averaged, they reach −0.27 for `sig_t`, with an absolute value above 0.2 in 119 of 183 keywords ([EDA §8](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/old-keywords/notebooks/EDA.ipynb#8-features-vs-target)). The relationship is therefore present in most terms but disappears when they are pooled, because the baseline differences described in §3.5 dominate.

### 7.4 Comparison model

XGBoost's settings are selected inside each fold (§6.1). Shallow trees are chosen
in five of six folds, and the number of trees varies from 26 to 554.

| Cutoff | Ridge α | Tree depth | Min. child weight | Trees | Validation MAE |
| --- | --- | --- | --- | --- | --- |
| 1975 | 316 | 3 | 20 | 215 | 0.3439 |
| 1980 | 562 | 3 | 20 | 26 | 0.3368 |
| 1985 | 316 | 3 | 20 | 334 | 0.2859 |
| 1990 | 562 | 3 | 10 | 110 | 0.2721 |
| 1995 | 562 | 3 | 10 | 554 | 0.2475 |
| 2000 | 562 | 6 | 10 | 40 | 0.2580 |

XGBoost's error on the inner validation windows averages 0.291, against 0.272 on
the test windows.

### 7.5 Research question results

**RQ1: input window.** Mean across folds, by maximum feature lookback
(`results/experiments/rq1_window.csv`).

| Lookback | Features | Ridge MAE | Ridge gain | XGBoost MAE | XGBoost gain | XGBoost folds beating baseline |
| --- | --- | --- | --- | --- | --- | --- |
| 5 years | 9 | 0.2949 | +0.9% | 0.2935 | +1.4% | 3 |
| 10 years | 18 | 0.3295 | −10.8% | 0.2892 | +2.7% | 3 |
| 15 years | 22 | 0.3316 | −11.5% | 0.2891 | +2.8% | 3 |
| 20 years | 31 | 0.3277 | −10.2% | 0.2888 | +2.9% | 5 |
| 60 years | 32 | 0.3270 | −9.9% | 0.2813 | +5.3% | 6 |
| All | 38 | 0.3383 | −13.8% | 0.2724 | +7.9% | 5 |

The step from 20 to 60 years adds only `autocorr_lag20` and lowers XGBoost's error
in all six folds (`rq1_window_folds.csv`).

**RQ2: model comparison.** Paired per-keyword comparison across 183 keywords
(`results/experiments/rq2_significance.csv`).

| Comparison | Keywords where the first is better | Median difference in MAE | Wilcoxon *p* |
| --- | --- | --- | --- |
| XGBoost vs Ridge | 84.7% | −0.054 | < 0.001 |
| XGBoost vs historical mean | 72.1% | −0.018 | < 0.001 |
| Ridge vs historical mean | 37.2% | +0.024 | < 0.001 |

**RQ3: presence.** Of the 128 well-measured keywords, 12 (9.4%) show the 20-year
cycle signature, with median autocorrelation of −0.02 at lag 10 and −0.11 at lag
20 (`rq3_cycle_signature.csv`). Among the simulated series, the signature appears
in 100% of those with a 20-year cycle and in 30.4% of those without one
(`rq3_signature_validation.csv`). Restricted to 1920 to 1979 (§6.3), 21 of the 128
keywords (16.4%) show the signature, against 99.9% of simulated series with a
cycle and 30.5% of those without (`rq3_cycle_signature_early.csv`). Nine keywords
show it in both periods, three in the full series only and 12 in the early period
only.

**RQ3: predictive value.** Change in mean MAE when features are removed, folds in
which the model is worse, share of keywords with higher error, and the Wilcoxon
test on per-keyword error (`results/experiments/rq3_ablation.csv`).

| Removed | XGBoost change | Folds worse | Keywords worse | *p* | Ridge change | Folds worse | Keywords worse | *p* |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Level | +0.0006 | 4 | 48.1% | 0.48 | −0.0016 | 0 | 38.8% | < 0.001 |
| Rate of change | −0.0006 | 2 | 45.4% | 0.23 | +0.0005 | 5 | 40.4% | < 0.001 |
| Volatility | +0.0002 | 3 | 49.7% | 0.94 | −0.0009 | 0 | 37.7% | < 0.001 |
| Position | +0.0025 | 4 | 54.6% | 0.030 | −0.0414 | 0 | 36.6% | < 0.001 |
| Cyclicality | −0.0010 | 3 | 44.8% | 0.36 | −0.0087 | 0 | 43.2% | 0.074 |
| Lifecycle | +0.0088 | 5 | 72.7% | < 0.001 | −0.0073 | 0 | 25.7% | < 0.001 |
| `autocorr_lag20` only | +0.0002 | 3 | 46.4% | 0.61 | −0.0001 | 2 | 48.6% | 0.81 |

---

## 8. Reproducibility and limitations

The keyword list and scraped frequencies are committed, so `make all` runs from
the data used in this study through to the results table without an API key, and
`make experiments` then reproduces §7.5. Keyword generation and scraping remain
available as separate targets, but regenerating the list does not reproduce it
(§3.2).

Two limitations are worth noting. First, the keyword list is not fully
reproducible. Generation depends on a hosted model that may change, which is what
occurred in this case: the same model and settings produced a different output on
a later run, as described in §3.2. Second, rows where a term reaches zero within
the horizon have no defined target and are excluded, so the model cannot learn
from terms that disappear, although these are among the cases of most interest.
This affects 760 rows, as described in §4.5.