# Technical Report

**Study:** Forecasting Fashion Macro-Trend Trajectories: A regression study using
longitudinal Google Books corpus frequency signals<br>
**Student:** Anna Busari Nasiru (2161613)<br>
**Supervisor:** dr. Javad Pourmostafa R. Sh.<br>
**Panel members:** dr. Federico Zamberlan, dr. Willem van der Deijl-Kloeg <br>
**Repository:** [https://gitlab.uvt.nl/capstone/2026-fall/u276920](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/tree/main)<br>
**Date:** 24 Nov 2026<br>
**Word count:** ..

---

## Abstract

Fashion is theorised to follow multi-decade cycles, yet forecasting data span only
a few years (Hou et al., 2024; Zajdela et al., 2026). This study tests whether
Google Books word frequencies (1900 to 2019) forecast the relative cultural
prominence of 183 women's fashion terms five years ahead. Under walk-forward validation, XGBoost
reduces mean absolute error from 0.297 for a historical-mean baseline to 0.272, beating it in five
of six folds and for 72% of terms, while Ridge increases it to 0.338, as its
predictions drift too low when features exceed their training range. Only 12 of
128 terms show a 20-year cycle signature, and removing the features measuring this
cycle has no significant effect. The corpus carries a weak but consistent
forecasting signal, with little evidence of a cycle.

---

## 1. Introduction

Secondhand fashion has become the strongest circular solution for textiles, and
consumer-to-consumer platforms let ordinary people resell their garments
(Dissanayake, 2026). As most secondhand purchases are driven by fashionability
(Ferraro et al., 2016), a garment's trend trajectory matters for pricing, yet
non-professional sellers have little access to it (Kuwahara, 2026). Fashion
forecasting models rely on transactional data that are sparse before the 2010s
(Hou et al., 2024), restricting them to short horizons, although fashion is
theorised to recur, and Zajdela et al. (2026) provide the first quantitative
evidence, a roughly 20-year cycle in about 37,000 images of women's clothing. This
study tests whether Google Books word frequencies, spanning over a century,
predict a term's five-year change better than an average change, as they would if
trends follow recognisable patterns of rise, decline and revival.

As a regression task, the model predicts for each term at year *t* the log
ratio[^log] of its frequency five years ahead, a relative target that makes terms
with very different baseline frequencies comparable.

[^log]: The target is ln(*f*<sub>*t*+5</sub> / *f*<sub>*t*</sub>), where *f* is the
    term's relative frequency. The log suits proportional change,
    giving a doubling and a halving equal size with opposite signs (+0.69 and
    −0.69), so the error weighs rises and falls equally, and it compresses rare,
    large increases that would otherwise dominate the error.

**Main question.** To what extent can word frequency signals extracted from the
Google Books corpus (Michel et al., 2011) forecast the relative cultural prominence
of fashion terms at a five-year horizon?

- **RQ1.** How does the length of the historical input window affect predictive
  performance?
- **RQ2.** How does a linear baseline (Ridge regression) compare to a tree-based
  approach (XGBoost)?
- **RQ3.** To what extent is the 20-year cycle found in images of women's clothing
  (Zajdela et al., 2026) present in lexical frequency data, and how much predictive
  value does it add?

---

## 2. Literature Review

State-of-the-art fashion forecasting applies multimodal deep learning to sales data
and other external sources, outperforming single-modality models (Avogaro et al.,
2025; Ma et al., 2020). Hsiao and Grauman (2021) find that in forecasting 20 years ahead, autoregression
barely beats a style's historical mean, with an average mean squared error (MSE) of 0.098
against 0.099, whereas adding topics mined from news articles lowers it to 0.080.
Furthermore, Mall et al. (2019) show that functional form matters, reducing
26-week mean absolute error (MAE) on street imagery from 0.0365 for a linear fit alone to 0.0145 by adding
a cyclical component. However, their three-year window limits cyclicality claims to
seasonal variation.

Despite these limited findings, Zajdela et al. (2026) find the 20-year cycle in
images of women's clothing from 1869 onwards. With most forecasting inputs spanning only a few 
years (Hou et al., 2024) and Zajdela et al. (2026) not testing the cycle's predictive 
value, a gap emerges. Google Books offers annual word
frequencies over more than a century (Michel et al., 2011), enough for several
cycles, although it ignores word ambiguity, lags actual trends, and reflects
cultural embeddedness, not consumer behaviour (Kumar & Sahu, 2010; Pechenick et
al., 2015). This study targets the cultural prominence of fashion terms rather than demand. It
tests whether lexical data alone carries predictive value for prominence, a precondition
for using the signal in multimodal models, and whether the 20-year cycle is present
in the data and cyclicality features improve forecasts.

Deep learning is not used, as gradient-boosted trees outperform it on
medium-sized tabular data (Grinsztajn et al., 2022). Evaluation uses a rolling
origin rather than random splits (Tashman, 2000) and an embargo where targets
overlap (López de Prado, 2018).

Find the full review in the [Literature Review](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/literature_review.md).

---

## 3. Methodology

Figure 1 shows the pipeline. See the [Methodology Overview](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md) (MO) and the [exploratory data analysis](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/notebooks/EDA.ipynb) (EDA)
notebook for full details.

![Pipeline](technical_report/pipeline_flowchart.png)

*Figure 1. Pipeline from keyword generation (A) to evaluation (H) and the
experiments (I), with the Make target for each stage. `make all` runs stages C to H
from the committed data; stage A.1 validates the keyword list and does not feed
the models. Targets are defined in the [Makefile](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/Makefile), and setup is described in the [README](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/README.md).*

### 3.1 Data

Keywords were generated with a large language model (LLM; `qwen/qwen3.8-27b`, temperature 0), 40 requested per
decade across 12 decades, constrained to garments documented in that decade
([MO §3.2](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#32-keyword-generation), [`keyword_generation.py`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/keyword_generation.py)). This produced 474 rows covering 213 unique terms. Annual normalised
frequencies for 1900 to 2019 were retrieved from the Google Books Ngram corpus
(English 2019, smoothing disabled); 207 terms returned usable series, giving 24,840
rows ([MO §3.1](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#31-source-and-access), [`ngram_scraping.py`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/ngram_scraping.py)).

To address the risk of hallucinated LLM output, a stratified sample of 72 rows (61
distinct terms) was rated by three annotators with backgrounds in fashion design
and merchandising ([MO §3.3](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#33-human-validation-of-the-keyword-list), [`annotation_agreement.R`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/scripts/annotation_agreement.R)). Agreement that terms unambiguously refer to clothing
was high (Gwet's AC1 0.871), while agreement on cultural prominence was moderate
(AC1 0.469).

Two checks compare frequency with the prominence ratings of two
annotators, the third's excluded as a non-response ([MO §3.3](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#33-human-validation-of-the-keyword-list); [MO §3.4](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#34-construct-validity)).
Terms rated prominent by both peak within 10 years of their decade's midpoint in
35% of cases, against 16% with decades shuffled (*p* = 0.001), so frequency indicates
when a term was prominent, though noisily and with a median
delay of 20 years. Across terms, those rated not prominent are more frequent,
significantly for one annotator (*p* = 0.021), consistent with a target measuring
within-term change rather than level.

### 3.2 Target, features and filtering

The target is the five-year log ratio defined in Section 1 ([MO §4.4](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#44-target)). Thirty-eight
features are computed from each term's own series, using only information available
up to year *t*. These features are divided into six groups, defined before any
results were examined: level, rate of change, volatility, position relative to the
term's own history, cyclicality, and lifecycle ([MO §4.2](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#42-feature-groups), [`features.py`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/features.py)).

Rows are excluded where the target is undefined: 4,369 with zero frequency at year
*t*, 1,023 whose outcome falls after 2019, and 760 where the term disappears within
the horizon. Terms with fewer than 40 usable rows are also removed, leaving 18,158
rows across 183 terms ([MO §4.5](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#45-filtering-and-its-effect), [`feature_engineering.py`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/feature_engineering.py)).

### 3.3 Models

Ridge regression and XGBoost are compared with a historical-mean baseline, which
predicts the mean training target after removal of the shared component
(Section 3.4). Comparing a linear and
a tree-based model separates whether the corpus has predictive value from whether a
model has the ability to extract it. Ridge provides the linear comparison and needs
regularisation because the engineered features are highly correlated by
construction, with 35 feature pairs correlating above 0.99. XGBoost suits
medium-sized tabular data such as these (Grinsztajn et al., 2022) and handles
missing values natively, which matters since `autocorr_lag20`, a long-window
feature, is undefined for 45.5% of rows.

All preprocessing and tuning happen within each training fold, with XGBoost
minimising absolute error, the reporting metric, and its settings chosen on an
inner validation window behind the same five-year embargo
([MO §6.1](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#61-baselines-and-contenders), [`modelling.py`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/modelling.py), Appendix C).

### 3.4 Evaluation

Walk-forward validation is applied with six cutoffs from 1975 to 2000 (Figure 2), where each
model trains on all rows up to the cutoff. Starting at 1975 ensures that every fold
has enough history for the long-window features, since the cyclicality features
need up to 60 years. A five-year embargo is placed between the training data and
the five-year test window because without it the test period could contain
outcomes already seen in training ([MO §5.1](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#51-walk-forward-validation-with-an-embargo), [`drift.py`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/drift.py)).

![Walk-forward folds](technical_report/walk_forward_folds.png)

*Figure 2. Walk-forward folds with a five-year embargo.*

Within each fold, a component of change shared across all terms is removed,
estimated from training rows only ([MO §5.2](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#52-removing-the-shared-component)). This component varies about 2.6 times more 
than expected if terms moved independently, and 10 words unrelated to clothing
correlate with it at 0.60, so part of it reflects the corpus rather than fashion.

MAE is the primary metric, because the target is heavy-tailed and
its extremes are not predictable from the features ([MO §6.2](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#62-metrics)).

### 3.5 Experiments

- **RQ1** repeats the evaluation with features restricted to lookbacks of 5, 10, 15, 20 and 60 years, and with all features.
- **RQ2** compares the models' MAE averaged per term, using a Wilcoxon signed-rank test (Demšar, 2006), since within-term rows are not independent.
- **RQ3** is split into two stages:
  - (a) To test presence, the 128 terms with a nonzero frequency in at least 90% of years are
    log-transformed and high-pass filtered to remove long-run trends. Their
    autocorrelation is then checked for the pattern a 20-year cycle produces, negative
    at lag 10 and positive at lag 20 (Chatfield, 2004). Before it was applied, the check
    was tested on 1,000 simulated trending, persistent series, generated with and
    without a 20-year cycle (Morris et al., 2019; [`experiments.py`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/experiments.py)).
    The signature is also computed for 1920 to 1979 only, before the weakening
    Zajdela et al. (2026) report after the 1980s.
  - (b) To test predictive value, the cyclicality features are removed from the
    model, both as a group and `autocorr_lag20` on its own, with the other feature
    groups removed in turn for comparison. Each removal is compared with the full
    model by folds with higher error and a Wilcoxon test on per-term error, as in RQ2 ([MO §6.3](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#63-experiments-for-the-research-questions)).

RQ1 and the RQ3 ablation re-run the full procedure for each condition, including
tuning ([`experiments.py`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/experiments.py)).

---

## 4. Results, Interpretation and Discussion

### 4.1 Model comparison (RQ2)

*Table 1. MAE per fold, and each model's gain over the
historical-mean baseline.*

| Cutoff | Baseline | Ridge | XGBoost | Ridge gain | XGBoost gain |
|---|---|---|---|---|---|
| 1975 | 0.3186 | 0.3734 | 0.2928 | −17.2% | +8.1% |
| 1980 | 0.2884 | 0.3284 | 0.2779 | −13.9% | +3.7% |
| 1985 | 0.2966 | 0.3110 | 0.2509 | −4.8% | +15.4% |
| 1990 | 0.2622 | 0.3139 | 0.2656 | −19.7% | −1.3% |
| 1995 | 0.3409 | 0.3860 | 0.2799 | −13.2% | +17.9% |
| 2000 | 0.2775 | 0.3170 | 0.2675 | −14.2% | +3.6% |
| **Mean** | **0.2974** | **0.3383** | **0.2724** | **−13.8%** | **+7.9%** |

<small>Naive persistence, which predicts no change, has a mean MAE of 0.2982.
Produced by [`modelling.results()`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/modelling.py).</small>

XGBoost beats the baseline in five of six folds and Ridge in none (Table 1). R² is 0.111 for
XGBoost and −0.128 for Ridge. Across the 183 terms (Appendix A), XGBoost has lower error than Ridge for 84.7%
(median difference −0.054, Wilcoxon *p* < 0.001) and lower than the baseline for 72.1% (median difference
−0.018, *p* < 0.001). Ridge is worse than the baseline for 62.8% of terms
(*p* < 0.001). Neither model predicts the direction of change better than the
majority-class rate of 62.7%, with XGBoost at 62.1% and Ridge at 50.6%.

![Error distribution](technical_report/error_distribution.png)

*Figure 3. Prediction errors (actual minus predicted) of Ridge (top) and XGBoost
(bottom), across all folds (left) and per fold (right).*

Ridge's errors are centred above zero in every fold, with medians between 0.11 and
0.30, so it systematically under-predicts (Figure 3). Its mean prediction falls
below the training mean in every fold, mainly through the lifecycle and position
features ([MO §7.2](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#72-error-analysis)). XGBoost's errors are also centred above zero, but less so (medians 0.02 to
0.12).

*Table 2. Terms with the lowest and highest XGBoost error, with their mean actual
and predicted five-year change (log ratio) over the test windows.*

| Term | Actual change | Predicted change | XGBoost MAE | Baseline MAE |
|---|---|---|---|---|
| ***Best predicted*** | | | | |
| vest | −0.055 | −0.050 | 0.046 | 0.080 |
| silk | −0.032 | −0.062 | 0.059 | 0.094 |
| linen | −0.028 | −0.057 | 0.067 | 0.087 |
| ***Worst predicted*** | | | | |
| floral coat | −0.043 | +0.432 | 0.849 | 0.912 |
| corset top | +0.687 | +0.040 | 0.879 | 0.951 |
| cargo pants | +0.987 | −0.012 | 1.093 | 1.111 |

XGBoost is most accurate for common, stable terms such as vest, silk and linen (Table 2), whose
five-year changes are close to zero. Its largest errors come from abrupt changes.
Over their test windows, cargo pants almost tripled and corset top doubled on
average, while XGBoost predicted almost no change. The model therefore tracks gradual movement
but misses the sudden rises that matter most for anticipating trends.

Differences between terms are 3.6 times larger than changes within them ([EDA §3](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/notebooks/EDA.ipynb#3-how-the-variation-is-structured)),
so level features say more about which term a row describes than how it is
moving, while the ratio target is indifferent to level ([MO §3.5](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#35-descriptive-characteristics)). Yet their
correlations with the target, near zero when terms are pooled, are clearer within
terms. For `sig_t`, the pooled correlation is −0.04 against a mean within-term
correlation of −0.27, clear for 119 of 183 terms ([EDA §8](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/notebooks/EDA.ipynb#8-features-vs-target); [MO §7.3](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#73-pooled-versus-within-keyword-structure)).

XGBoost can split on level to separate terms and learn these within-term
relationships, whereas Ridge fits a single relationship across all terms and
extends it when lifecycle and position features take values in test years outside
their training range, where a tree's predictions stay within it. Accordingly,
removing the position features changes Ridge's gain over the baseline from −13.8%
to +0.2% in the ablation. XGBoost therefore shows that a term's own history
carries some signal, which a linear model misses.

Ridge's result differs from Hsiao and Grauman (2021), where autoregression barely
beat a style's historical mean at a 20-year horizon (MSE 0.098 against 0.099).

### 4.2 Input window (RQ1)

*Table 3. MAE and gain over the baseline by maximum feature lookback. Produced by [`experiments.rq1()`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/experiments.py).*

| Lookback | Features | Ridge MAE | Ridge gain | XGBoost MAE | XGBoost gain | XGBoost folds beating baseline |
|---|---|---|---|---|---|---|
| 5 years | 9 | 0.2949 | +0.9% | 0.2935 | +1.4% | 3 |
| 10 years | 18 | 0.3295 | −10.8% | 0.2892 | +2.7% | 3 |
| 15 years | 22 | 0.3316 | −11.5% | 0.2891 | +2.8% | 3 |
| 20 years | 31 | 0.3277 | −10.2% | 0.2888 | +2.9% | 5 |
| 60 years | 32 | 0.3270 | −9.9% | 0.2813 | +5.3% | 6 |
| All | 38 | 0.3383 | −13.8% | 0.2724 | +7.9% | 5 |

![Input window](technical_report/rq1_window_60.png)

*Figure 4. MAE across folds by maximum feature lookback. The dashed
line is the historical-mean baseline.*

XGBoost's error falls as the lookback lengthens (Table 3, Figure 4), from 0.2935
with five years to 0.2724 with all features, barely changing between 10 and 20
years. Ridge is best with five-year features, its only condition beating the
baseline on average (+0.9%, four of six folds), losing 9.9 to 14% in every
longer one.

The step from 20 to 60 years adds only `autocorr_lag20` and lowers XGBoost's error
in all six folds, while the step to all features adds six expanding-history
features, part of the lifecycle group whose removal
increases XGBoost's error most (*p* < 0.001; Table 4). A longer history therefore
helps XGBoost but not Ridge, although with features rising from 9 to 38, history
length cannot be fully separated from their number, the 20 to 60 year step
coming closest by tripling the lookback with one feature.

### 4.3 Cyclicality (RQ3)

**(a) Presence**

Of the 128 well-measured terms, 12 (9.4%) show the 20-year cycle signature
(Appendix B). For comparison, simulated series with a 20-year cycle show the
signature in 100% of cases, and simulated series without one in 30.4%
([`signature_validation()`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/experiments.py)).
The observed share is therefore lower than in series without a cycle. Across all
128 terms, median autocorrelation is −0.02 at lag 10 and −0.11 at lag 20, whereas a
cycle would require a positive value at lag 20.

**(b) Predictive value**

*Table 4. Change in MAE when each feature group, or
`autocorr_lag20` alone, is removed.*

| Removed | XGBoost change | Folds worse | *p* | Ridge change | Folds worse | *p* |
|---|---|---|---|---|---|---|
| Level | +0.0006 | 4 of 6 | 0.48 | −0.0016 | 0 of 6 | < 0.001 |
| Rate of change | −0.0006 | 2 of 6 | 0.23 | +0.0005 | 5 of 6 | < 0.001 |
| Volatility | +0.0002 | 3 of 6 | 0.94 | −0.0009 | 0 of 6 | < 0.001 |
| Position | +0.0025 | 4 of 6 | 0.030 | −0.0414 | 0 of 6 | < 0.001 |
| Cyclicality | −0.0010 | 3 of 6 | 0.36 | −0.0087 | 0 of 6 | 0.074 |
| Lifecycle | +0.0088 | 5 of 6 | < 0.001 | −0.0073 | 0 of 6 | < 0.001 |
| `autocorr_lag20` only | +0.0002 | 3 of 6 | 0.61 | −0.0001 | 2 of 6 | 0.81 |

<small>Positive changes mean the model is worse without the features. "Folds worse"
counts how many of the six folds have higher error; *p*-values are from a Wilcoxon
signed-rank test on per-term error. Produced by
[`experiments.rq3()`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/experiments.py).</small>

Removing the lifecycle group makes XGBoost worse for 72.7% of terms (*p* < 0.001)
and in five of six folds, and removing the position group makes it worse for 54.6%
(*p* = 0.030, uncorrected). No other removal changes its error significantly,
including the cyclicality group and `autocorr_lag20` alone (Figure 5).

`autocorr_lag20` needs 60 years of history and is undefined for 45.5% of rows
([EDA §7](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/notebooks/EDA.ipynb#7-features-missingness-and-redundancy)), so nearly half the rows carry no information from the feature most
directly linked to the cycle ([MO §4.3](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#43-missing-values)).

Removing each of the position, cyclicality, lifecycle, level and volatility groups
improves Ridge in all six folds, significantly except for the cyclicality group.
Without the position group, Ridge performs similarly to the baseline (MAE 0.2969, +0.2%).

![Ablation](technical_report/rq3_ablation_features.png)

*Figure 5. Change in XGBoost MAE when each feature group, or
`autocorr_lag20` alone, is removed. Cyclicality features are shown in orange.*

These results give little evidence of the 20-year cycle in lexical
data. `autocorr_lag20` helps in the 60-year condition but not the full
model, likely because the expanding-history features carry the same long-run
information, suggesting its gain reflects history length rather than cyclicality.
Annual series rule out the sparse sampling of Hsiao and Grauman (2021), four to five
years apart, and the post-1980s weakening Zajdela et al. (2026)
report does not explain the contrast, as cyclicality is also
rare before 1980 ([MO §7.5](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#75-research-question-results)). The difference may lie in the signal, as
writing about a garment need not recur like its look.

### 4.4 Robustness and limitations of the evaluation

The gain varies across folds, from −1.3% in 1990 to +17.9% in 1995, and all
errors are out of sample, with XGBoost's validation error averaging 0.291 against
0.272 on the test windows (Appendix C). Removing the shared component falls short
when the component is rising, leaving part of it in the test targets
([MO §5.2](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#52-removing-the-shared-component)), most clearly in the 1995 fold, where the mean corrected test target is
+0.25 and XGBoost's mean prediction +0.14, so part of that fold's gain, the
largest, may reflect the shared component rather than term-specific change,
although the 1985 fold gives the second largest gain (15.4%) with almost no
residual. Design choices were tested on the reported folds with no period held
back, including dropping a 2005 cutoff because the projection fails when the
shared component changes direction ([MO §5.1](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#51-walk-forward-validation-with-an-embargo)) and comparing four
projection windows ([MO §5.2](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#52-removing-the-shared-component)).

---

## 5. Conclusion, Limitations and Future Work

Google Books frequencies carry a weak but consistent forecasting signal for fashion
terms five years ahead. XGBoost improves on the historical mean by 7.9% and for 72%
of terms, a typical forecast missing the actual change by a factor of 1.31
against 1.35, but it does not predict direction. A longer window
helps XGBoost, though not fully separably from the added features (RQ1), and
XGBoost outperforms Ridge for 85% of terms, consistent with a within-term signal
(RQ2). The lexical series show little
evidence of the 20-year cycle found in images, and cyclicality features do not
improve forecasts (RQ3).

Book frequency is only a proxy for trend prominence, peaking near the decade
annotators rated prominent for about a third of terms, with a median delay of 20
years. The 760 rows where a term disappears are excluded, though among the
cases of most interest, and regenerating the keyword list may not reproduce it
([MO §3.2](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/docs/methodology_overview.md#32-keyword-generation)).

This century-long test positions the signal as one input to multimodal
models (Avogaro et al., 2025), not a standalone forecaster. Future work could
calibrate it against resale prices to correct its delay, encode disappearance as a
declared constant, and classify rise versus fall, the direction a reseller most
needs.

---

## References

Avogaro, A., Capogrosso, L., Toaiari, A., Fummi, F., & Cristani, M. (2025). *New fashion products performance forecasting: A survey on evolutions, models and emerging trends* (arXiv:2501.10324). arXiv.

Chatfield, C. (2004). *The analysis of time series: An introduction* (6th ed.). Chapman & Hall/CRC.

Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *Journal of Machine Learning Research*, *7*, 1–30.

Dissanayake, K. (2026). Fashion re-commerce: A state-of-the-art review and future research agenda. *International Journal of Retail & Distribution Management*, 1–21.

Ferraro, C., Sands, S., & Brace-Govan, J. (2016). The role of fashionability in second-hand shopping motivations. *Journal of Retailing and Consumer Services*, *32*, 262–268.

Grinsztajn, L., Oyallon, E., & Varoquaux, G. (2022). Why do tree-based models still outperform deep learning on typical tabular data? *Advances in Neural Information Processing Systems*, *35*, 507–520.

Hou, Y., Li, J., He, Z., Yan, A., Chen, X., & McAuley, J. (2024). *Bridging language and items for retrieval and recommendation* (arXiv:2403.03952). arXiv.

Hsiao, W.-L., & Grauman, K. (2021). From culture to clothing: Discovering the world events behind a century of fashion images. In *Proceedings of the IEEE/CVF International Conference on Computer Vision* (pp. 1046–1055).

Kumar, N., & Sahu, M. (2010). The evolution of marketing history: A peek through Google Ngram Viewer. *Asian Journal of Management Research*, *1*, 415–426.

Kuwahara, K. (2026). *When sellers are uncertain about quality* (arXiv:2601.04942). arXiv.

López de Prado, M. (2018). *Advances in financial machine learning*. Wiley.

Ma, Y., Ding, Y., Yang, X., Liao, L., Wong, W. K., & Chua, T.-S. (2020). Knowledge enhanced neural fashion trend forecasting. In *Proceedings of the 2020 International Conference on Multimedia Retrieval* (pp. 82–90).

Mall, U., Matzen, K., Hariharan, B., Snavely, N., & Bala, K. (2019). GeoStyle: Discovering fashion trends and events. In *Proceedings of the IEEE/CVF International Conference on Computer Vision* (pp. 411–420).

Michel, J.-B., Shen, Y. K., Aiden, A. P., Veres, A., Gray, M. K., The Google Books Team, Pickett, J. P., Hoiberg, D., Clancy, D., Norvig, P., Orwant, J., Pinker, S., Nowak, M. A., & Aiden, E. L. (2011). Quantitative analysis of culture using millions of digitized books. *Science*, *331*(6014), 176–182.

Morris, T. P., White, I. R., & Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods. *Statistics in Medicine*, *38*(11), 2074–2102.

Pechenick, E. A., Danforth, C. M., & Dodds, P. S. (2015). Characterizing the Google Books corpus: Strong limits to inferences of socio-cultural and linguistic evolution. *PLoS ONE*, *10*(10), e0137041.

Tashman, L. J. (2000). Out-of-sample tests of forecasting accuracy: An analysis and review. *International Journal of Forecasting*, *16*(4), 437–450.

Zajdela, E. R., Abrams, D. M., Caticha, A., White, J., & Kohlberg, E. (2026, March 17). *Back in fashion: Modeling the cyclical dynamics of trends* [Conference presentation]. APS Global Physics Summit 2026, Denver, CO, United States.

---

## Appendix A. Modelled terms by assigned decade

*Table A1. The 183 modelled terms, listed under the earliest decade for which the
LLM generated them.*

| Decade | Terms | n |
|---|---|---|
| 1900s | blouse, boater hat, bonnet, button boot, chemise, corset, corset cover, derby hat, drawers, dust coat, evening gown, feather hat, full skirt, garter, handbag, handkerchief, hostess gown, loafer, opera cloak, oxford shoe, parasol, petticoat, picture hat, pleated skirt, ribbon, riding boot, riding habit, riding skirt, shirtwaist, silk, slipper, stockings, tea gown, traveling coat, waistcoat, walking dress, walking skirt, walking suit | 38 |
| 1910s | ankle boot, cape, day dress, drop waist, flared skirt, glove, headband, hobble skirt, linen, necktie, scarf, wool | 12 |
| 1920s | beret, brassiere, cardigan, cheviot coat, cocktail dress, duffle coat, feather headband, flapper dress, leather jacket, pearl necklace, skirt suit, slip, vest, wool coat | 14 |
| 1930s | blazer, boater, bracelet, culotte, earring, mary jane, necklace, poncho, sandal, sequin, slit skirt, stocking, veil, velvet | 14 |
| 1940s | anorak, apron skirt, culottes, girdle, housecoat, oxford, peplum, shift dress, skort, slip dress, watch, wrap skirt | 12 |
| 1950s | ball gown, brooch, clutch bag, diadem, dirndl skirt, earrings, empire waist, eyeglasses, headscarf, princess line, purse, ring, shawl, slip skirt, stole, sunglasses, swing skirt, tiara, umbrella, veiling | 20 |
| 1960s | mini dress, tea dress | 2 |
| 1970s | button-down shirt, denim coat, denim jacket, denim shirt, embroidered blouse, embroidered coat, floral blouse, floral coat, fringe jacket, fringe top, halter top, kaftan, leather coat, sequin jacket, sequin top, smock, smock coat, smock dress, striped coat, striped shirt, velvet coat, velvet jacket, velvet shirt, wrap coat, wrap dress, wrap top | 26 |
| 1980s | crew neck, crop top, leg warmers, shirt dress, smock shirt, smock top, sweater, turtleneck, v neck, windbreaker jacket | 10 |
| 1990s | cargo pants, clip-on earrings, corset top, denim skirt, hot pants, jeans, leather skirt, leather trench, leggings, metallic skirt, mini bag, mini skirt, parachute pants, plaid shirt, quilted jacket, ribbed tank, slim jeans, velour pants, wide belt, wide-leg pants, windbreaker | 21 |
| 2000s | button down, coat, flare skirt, parka, tee shirt | 5 |
| 2010s | bootie, denim shorts, espadrille, flat shoe, flip flop, high heel, platform shoe, shacket, sneaker | 9 |

## Appendix B. Terms with the 20-year cycle signature

Day dress, earring, flared skirt, jeans, kaftan, loafer, skort, slit skirt,
sneaker, striped shirt, sweater and walking skirt (12 of 128; [`experiments.cycle_signature()`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/experiments.py)).

## Appendix C. Settings selected within each fold

*Table C1. Ridge penalty and XGBoost settings chosen inside each training fold, with
XGBoost's error on the inner validation window. Grid: tree depth 3, 4 or 6; minimum
child weight 10, 20 or 50; trees by early stopping after 50 rounds without
improvement. Written to `results/models/tuning.csv` by `make train` ([`modelling.fit_xgb()`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/main/src/fashion_trends/modelling.py)).*

| Cutoff | Ridge α | Tree depth | Min. child weight | Trees | Validation MAE |
|---|---|---|---|---|---|
| 1975 | 316 | 3 | 20 | 215 | 0.3439 |
| 1980 | 562 | 3 | 20 | 26 | 0.3368 |
| 1985 | 316 | 3 | 20 | 334 | 0.2859 |
| 1990 | 562 | 3 | 10 | 110 | 0.2721 |
| 1995 | 562 | 3 | 10 | 554 | 0.2475 |
| 2000 | 562 | 6 | 10 | 40 | 0.2580 |
