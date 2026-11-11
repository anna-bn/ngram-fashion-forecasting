# ELSA Report

**Forecasting Fashion Macro-Trend Trajectories: A regression study using
longitudinal Google Books corpus frequency signals**

**Deliverable D5, ELSA Report**<br>
880509-M-12, Final Project / Data Science in Action<br>
Anna Aioola Busari Nasiru (2161613)<br>
Supervisor: dr. Javad Pourmostafa R. Sh.<br>
Evaluator: dr. Willem van der Deijl-Kloeg<br>
Date of submission: 11-11-2026<br>
Repository: <https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/tree/old-keywords>

---

## 1. Introduction and societal relevance

Overconsumption is a central problem for the fashion industry, accelerated by
short trend cycles, low quality materials and overproduction. Secondhand fashion
has become the strongest circular alternative: buying secondhand instead of new
can lower the climate impact of a garment by up to 42% (Klooster, Corona, Henry,
& Shen, 2024). The global secondhand market was valued at $177 billion in 2024 and
is projected to reach $448 billion by 2029 (Dissanayake, 2026; Statista, 2024).

Much of this market now runs through consumer-to-consumer platforms, where
ordinary people resell their own items. In Finland, such platforms account for
roughly 60% of the resale market (Finnish Commerce Federation, 2023). Sellers on
these platforms are typically non-professionals who lack the expertise to judge
what a garment is worth (Kuwahara, 2026). Because most secondhand purchases are
driven by fashionability (Ferraro, Sands, & Brace-Govan, 2016), part of that value
depends on whether a style is gaining or losing cultural relevance.

This project tests whether word frequencies in the Google Books corpus can
forecast the relative cultural prominence of women's fashion terms five years
ahead. If they could, the signal might eventually inform pricing tools for the
people who currently have the least access to market knowledge. Table 1 lists
who would be affected.

*Table 1. Stakeholders and their relation to the project.*

| Stakeholder | Relation to the project | Potential benefit | Potential harm |
|---|---|---|---|
| Non-professional resellers | Intended beneficiaries of a pricing aid | Better pricing and timing of sales | Over-reliance on a weak signal |
| Buyers | Affected through prices | Prices closer to fashion value | Overpricing of popular items |
| Resale platforms | Likely deployers | Better price suggestions, more sales | Liability for misleading suggestions |
| Fashion producers and trend agencies | Possible secondary users | Long-horizon trend data | Faster trend cycles |
| Researchers using corpus data | Users of the findings | Evidence on what corpus signals can show | None identified |
| Annotators | Validated the keyword list | Acknowledgement | Exposure of their names |
| The environment | Indirectly affected | Garments kept in use for longer | Overproduction, if producers use the signal to shorten trend cycles |

---

## 2. ELSA analysis, mitigation and results

The issues below were identified with the Deon data science ethics checklist
([`ETHICS.md`](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/old-keywords/ETHICS.md);
DrivenData, n.d.) and the course ELSA worksheet. Items on data storage, the right
to be forgotten and deployment (B.1 to B.3, E.1 to E.3) do not apply in the usual
sense, since the project processes no personal data beyond the annotators' names
and no model has been deployed; they return as conditions for deployment in
Section 3. Section numbers marked MO refer to the
[Methodology Overview](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/blob/old-keywords/docs/methodology_overview.md).

### 2.1 Data validity, quality and representativeness

**Fitness for purpose.** Google Books offers annual frequencies for 1900 to 2019,
long and dense enough to contain several hypothesised 20-year cycles, which sales
and image datasets cannot (Michel et al., 2011). Whether frequency reflects
cultural prominence was tested against expert ratings (MO §3.4). Terms that both
annotators rated prominent peak within ten years of their assigned decade in 35%
of cases, against 16% when decades are shuffled (p = 0.001), but with a median
delay of 20 years. Frequency levels do not track prominence across terms: terms
rated not prominent are, if anything, more frequent (p = 0.021 and 0.068 for the
two annotators). The signal therefore carries information about *when* a term
mattered rather than *how much*, which suits a target that measures change within
a term, but it is noisy and lags fashion itself. (C.3, D.5)

**Representativeness.** The corpus records published writing, which
over-represents educated and commercial discourse (Pechenick, Danforth, & Dodds,
2015). One annotator noted that early twentieth-century trends were largely
upper-class phenomena, while lower-class dress was often dismissed as
inappropriate, so the signal is expected to capture the former more readily. The
scope is also narrow by design: women's fashion in English-language books only,
so no conclusions extend to men's or unisex garments, or to fashion cultures
under-represented in English publishing. (C.2)

**Quality and completeness.** The keyword list was generated by an LLM, which
risks hallucinated terms and a bias towards well-documented Western garments
(MO §3.2). A stratified sample of 72 rows was rated by three annotators: agreement
that terms unambiguously refer to clothing was high (Gwet's AC1 0.871), and all 61
annotated terms are in the list used (MO §3.3). Agreement on cultural prominence
was only moderate (AC1 0.469), so even experts disagree on what was prominent. The
modelling sample also excludes rows where the target is undefined (MO §4.5). Most
are years before a term entered use or after 2019, but 760 are terms that
disappear within five years, which are cases of direct interest to a reseller. A
minimum history requirement removes 24 keywords whose median first appearance is
1921, against 1900 for those kept. (A.2, C.2)

**Generalisation.** Findings are unlikely to transfer beyond English-language
women's fashion in books, or to the period after 2019, when fashion discourse
moved largely to social media. Because regenerating the keyword list does not
reproduce it, a different list from the same procedure could also give somewhat
different results.

### 2.2 Ethical awareness and legal compliance

**Personal data.** The corpus contains aggregate word counts and no information
about individuals, so the General Data Protection Regulation (GDPR) does not
apply to it. The only personal data in the project are the annotators' names.
Each annotator agreed to take part and to be named in project documents, which
provides consent as the lawful basis (GDPR, Art. 6(1)(a)), and their ratings
contain no other personal information. (A.1, A.3, C.4)

**Licensing and data access.** The Google Books Ngram data are released under a
Creative Commons Attribution 3.0 licence, which permits reuse and redistribution
with attribution. The scraped frequencies are committed to the repository so that
the analysis can be reproduced, and are attributed to Google Books Ngram (Michel
et al., 2011). Only aggregate counts are used, never the text of the books.
Requests to the Ngram Viewer were made once, spaced 1.2 seconds apart (MO §3.1).

**Generative AI.** An LLM generated the keyword list, and GenAI assisted with code
and with language editing of the documentation. The keyword list proved not
reproducible: the same model and settings later produced degenerate output, so the
validated original list is committed instead (MO §3.2). Code assistance introduced
errors that survived until inspected line by line, including a leakage problem in
the evaluation. All AI-assisted code was reviewed and tested, and GenAI use is
documented in the repository. (C.5)

**Regulation if deployed.** A pricing aid for consumer resellers would not fall
under the high-risk categories of the EU AI Act (Regulation (EU) 2024/1689), which
cover areas such as employment, credit and access to essential services. The main
legal exposure would lie in consumer protection: a platform presenting a weak
forecast as reliable advice to consumers could amount to a misleading practice
under the Unfair Commercial Practices Directive (Directive 2005/29/EC).

### 2.3 Bias identification and mitigation

Bias can enter at four points. **Data**: the class, language and recency biases
above. **Modelling**: Ridge systematically under-predicts, because it
extrapolates from lifecycle and position features whose values shift between
training and test years (MO §7.2). **Evaluation**: part of the shared corpus
movement survives the correction, most clearly in the 1995 fold where XGBoost
gains most, and several design choices were tested on the same folds that are
reported (MO §5.2). **Modeller**: I expected to find a 20-year cycle, which could
bias feature design and interpretation. Table 2 summarises the mitigation.

*Table 2. Issues, mitigation and outcome.*

| Issue | Mitigation | Outcome |
|---|---|---|
| Future information in the evaluation | Walk-forward validation with a five-year embargo; correction fitted per fold (MO §5.1) | Apparent performance fell substantially once leakage was removed |
| Shared corpus movement | Correction applied separately to each fold and checked against ten unrelated control words (MO §5.2) | Mostly removed; a residual remains in the 1995 fold |
| Hallucinated or ambiguous keywords | Stratified validation by three annotators | High agreement that sampled terms refer to clothing, moderate on prominence |
| Expectation of a cycle | Feature groups declared before results; cycle check validated on simulated series (MO §6.3) | Cyclicality appeared in 9.4% of terms; reported as a negative result |
| Disparity across terms | Error measured per keyword and by subgroup | Measured, not mitigated |
| Class and language bias in the corpus | Scope limited and stated | Not mitigable within this source |

**Disparities across terms.** Fairness across groups of people (D.2) does not
apply, since the model makes no predictions about people. The closest analogue is
whether errors differ systematically across kinds of term, so per-keyword error
was compared across subgroups. Error falls sharply with how common a term is
(Spearman ρ = −0.84 between XGBoost error and mean log frequency): the rarest third
of terms has a median error of 0.43, against 0.12 for the most common third.
Terms assigned to 1980 to 2019 have a median error of 0.30, against 0.16 for 1900
to 1939. The relative gain over the baseline is spread more evenly, and is largest
for rare terms, where XGBoost beats the baseline for 89% of terms against 56% for
common ones. A reseller dealing in rare or recent garments would still receive the
least reliable guidance, which is where uncertainty is greatest.

### 2.4 Transparency and explainability

**Reproducibility.** All settings are centralised, each stage is a separate Make
target, and `make all` followed by `make experiments` reproduces every result from
the committed data. The exception is keyword generation, which depends on a hosted
model that does not behave consistently. (C.5)

**Transparency of the models.** Ridge is transparent by construction, and
splitting its predictions by feature group explains its failure: the lifecycle
and position features push its forecasts below the training mean in every fold
(MO §7.2). This agrees with the ablation, where removing the position group brings
Ridge level with the baseline. XGBoost is less transparent. Its behaviour is
explained globally by removing each of the six feature groups, declared before
results were seen: the lifecycle and position groups matter significantly, the
cyclicality group does not (MO §7.5). Attribution to single features is not
reported, since 35 feature pairs correlate above 0.99 and credit between them
would be arbitrary (MO §4.2). Individual forecasts are not explained; group-level
SHAP values (Lundberg & Lee, 2017) would be needed before any user-facing use, so
that a seller could see why a term is forecast to rise. (D.4)

**Metric choice.** Mean absolute error is the primary metric, since the target has
long tails that squared error would let dominate. Directional accuracy is reported
against the actual share of rising terms rather than 50%, because an earlier
configuration appeared to perform well only because most terms happened to rise.
(D.3)

*Table 3. Model card summary (after Mitchell et al., 2019).*

| | |
|---|---|
| Intended use | Research on whether book frequencies carry forecasting signal for fashion terms |
| Out of scope | Pricing individual items; men's or non-English fashion; any decision about people |
| Data | 183 women's fashion terms, Google Books English 2019, 1900 to 2019 |
| Performance | XGBoost MAE 0.272 against 0.297 for the historical mean; direction no better than the majority rate |
| Limitations | Weak signal; errors 3.6 times larger for rare terms; disappearances excluded; no cycle found |

---

## 3. Personal stance

The mitigation strategies worked where the problem was methodological, and did not
where it was about the data itself. Removing leakage and correcting for the shared
corpus component made the evaluation honest, and I am confident the reported
numbers are not inflated by future information, apart from a residual in one fold.
But no mitigation could change what the corpus measures or whom it represents, and
the construct validity checks support the signal only for timing, with a delay of
about 20 years.

Weighed against this, the scientific gain is real but small. The linear model is
worse than predicting the historical average in every fold. XGBoost improves on
that average by 7.9%, in five of six folds and for 72% of terms. Neither model
predicts the direction of change better than the base rate, while for a reseller
direction is the more useful question: whether to hold an item or sell it now.

**My judgement is that this model should not be implemented in its current form.**
A pricing tool built on it would give non-professional sellers a confident-looking
signal that is only modestly better than an average, measures written discourse
rather than demand, and is least reliable for rare and recent garments. The people
it is meant to help are the ones least able to recognise these limits, so a tool
that looks authoritative without being reliable could make their pricing worse. Two
further risks follow from deployment at scale. If many sellers follow the same
signal, prices could converge on it regardless of a garment's condition or demand.
And the same forecasts could serve fashion producers in accelerating trend cycles,
which would work against the circularity the project set out to support.

That does not make the research without value. A negative result is informative:
it shows that the recurrence documented in fashion imagery is not easily recovered
from book frequencies, and that much of the apparent signal in corpus data is
shared movement rather than term-specific change. Both are useful to researchers
working with Ngram data or building multimodal forecasting systems.

For a version of this work to become desirable, each stakeholder would need to act.
Researchers would need to show that written frequency tracks fashion behaviour, by
comparing it against sales or resale data, and test the signal as one input among
several. Platforms would need to present forecasts with their uncertainty, keep
sellers in control of the final price, exclude terms where error is highest, and
monitor accuracy over time so the model can be retrained or switched off when it
drifts. Regulators already provide the relevant safeguard through consumer
protection law, provided platforms disclose that suggestions are estimates. Until
then, the most responsible use of this work is as evidence about the limits of
historical text as a proxy for fashion: feasible as research, but not yet
desirable as a product.

---

## References

Directive 2005/29/EC of the European Parliament and of the Council of 11 May 2005
concerning unfair business-to-consumer commercial practices in the internal market.
(2005). *Official Journal of the European Union*, L 149, 22–39.

Dissanayake, K. (2026). Fashion re-commerce: A state-of-the-art review and future
research agenda. *International Journal of Retail & Distribution Management*, 1–21.

DrivenData. (n.d.). *Deon: An ethics checklist for data scientists*.
<https://deon.drivendata.org>

Ferraro, C., Sands, S., & Brace-Govan, J. (2016). The role of fashionability in
second-hand shopping motivations. *Journal of Retailing and Consumer Services*,
*32*, 262–268.

Finnish Commerce Federation. (2023, September 21). *Finland is one of the world's
leading second-hand markets*.

Klooster, A., Corona, B., Henry, M., & Shen, L. (2024). Do we save the environment
by buying second-hand clothes? The environmental impacts of second-hand textile
fashion and the influence of consumer choices. *Journal of Circular Economy*,
*2*(1).

Kuwahara, K. (2026). *When sellers are uncertain about quality* (arXiv:2601.04942).
arXiv.

Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model
predictions. In *Advances in Neural Information Processing Systems* (Vol. 30).

Michel, J.-B., Shen, Y. K., Aiden, A. P., Veres, A., Gray, M. K., The Google Books
Team, Pickett, J. P., Hoiberg, D., Clancy, D., Norvig, P., Orwant, J., Pinker, S.,
Nowak, M. A., & Aiden, E. L. (2011). Quantitative analysis of culture using
millions of digitized books. *Science*, *331*(6014), 176–182.

Mitchell, M., Wu, S., Zaldivar, A., Barnes, P., Vasserman, L., Hutchinson, B.,
Spitzer, E., Raji, I. D., & Gebru, T. (2019). Model cards for model reporting. In
*Proceedings of the Conference on Fairness, Accountability, and Transparency*
(pp. 220–229). ACM. <https://doi.org/10.1145/3287560.3287596>

Pechenick, E. A., Danforth, C. M., & Dodds, P. S. (2015). Characterizing the
Google Books corpus: Strong limits to inferences of socio-cultural and linguistic
evolution. *PLoS ONE*, *10*(10), e0137041.

Regulation (EU) 2016/679 of the European Parliament and of the Council of 27 April
2016 (General Data Protection Regulation). (2016). *Official Journal of the
European Union*, L 119, 1–88.

Regulation (EU) 2024/1689 of the European Parliament and of the Council of 13 June
2024 laying down harmonised rules on artificial intelligence (Artificial
Intelligence Act). (2024). *Official Journal of the European Union*, L 2024/1689.

Statista. (2024). *Second-hand e-commerce: Statistics and facts*.
