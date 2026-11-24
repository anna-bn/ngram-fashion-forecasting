# Literature Review

**Forecasting Fashion Macro-Trend Trajectories: A regression study using
longitudinal Google Books corpus frequency signals**

Anna Aioola Busari Nasiru

Student number: 2161613<br>
Data Science & Society<br>
Department of Cognitive Science and Artificial Intelligence<br>
Tilburg University<br>
880509-M-12, Final Project / Data Science in Action<br>
Dr. Javad Pourmostafa R. Sh.<br>
29 Sept 2026<br>
992 words<br>

---

## 1. Problem statement

Secondhand fashion has become the strongest circular solution for textiles, so aligning pricing strategies with customer expectations to enhance engagement and sales performance is more crucial than ever (Dissanayake, 2026). Because most secondhand purchases are driven by fashionability (Ferraro et al., 2016), a garment's trend trajectory is a valuable metric for pricing strategies, which non-professional sellers have little access to (Kuwahara, 2026). Existing fashion forecasting models rely on transactional datasets that are sparse before the 2010s (Hou et al., 2024), restricting analysis to short horizons, even though fashion trends are theorised to follow multi-decade cycles (Zajdela et al., 2026). This research aims to address this by implementing machine learning techniques on word frequencies from the Google Books corpus as a longitudinal proxy for cultural relevance (Michel et al., 2011).

The main research question asks:

> To what extent can word frequency signals extracted from the Google Books corpus forecast the relative cultural prominence of fashion terms at a five-year horizon?

Three sub-questions:

- **RQ1.** How does the length of the historical input window affect predictive
  performance?
- **RQ2.** How does a linear baseline (Ridge regression) compare to a tree-based
  approach (XGBoost)?
- **RQ3.** To what extent is the 20-year cycle found in images of women's clothing
  (Zajdela et al., 2026) present in lexical frequency data, and how much predictive
  value does it add?

---

## 2. Literature review

Consumer-to-consumer re-commerce websites have become a crucial part of the secondhand market, allowing ordinary consumers to resell personal items without the challenges associated with traditional business models (Brand et al., 2023; Reike et al., 2023; Wirtz et al., 2019). However, since sellers are typically non-professionals, assessing the value of goods becomes difficult due to a lack of expertise about the goods they sell, which directly impacts pricing strategies and market efficiency (Kuwahara, 2026; Liu et al., 2024). And while existing research on seller uncertainty tends to focus on product quality and condition, a similar form of uncertainty arguably comes from the challenge of estimating how a garment's cultural relevance will develop over time.

Moreover, the use of data-driven methods in the fashion industry is becoming increasingly important. Separate studies on fashion sales performance and trend forecasting have shown that multimodal approaches combining visual, textual, temporal and external signals outperform single-modality models (Avogaro et al., 2025; Jain & Singh, 2025). Beyond the choice of input signals, the functional form of the model matters. Mall et al. (2019) fit street-imagery trends as a combined linear and cyclical function. Over a 26-week horizon this reduces mean absolute error from 0.0365 for a linear fit alone to 0.0145, showing that modelling recurrence improves forecasting, though at a timescale their three-year window confines to seasonal variation. Hsiao and Grauman (2021) forecast visual styles 20 years ahead using a century of vintage photographs, finding that the trend's own history is insufficient at that horizon: averaged over four body regions, autoregression has a mean squared error of 0.098, barely below the 0.099 of a mean baseline, while adding topics mined from 100 million news articles reduces the error to 0.080. Notably, the cyclical model of Mall et al. (2019) could not be fitted to this century-scale data, which Hsiao and Grauman (2021) attribute to a lack of cyclicality in the series, though their time points are spaced four to five years apart.

Whether a style's trajectory is itself cyclical over long periods therefore remains an open question, despite a well-established theoretical basis for fashion cyclicality. Laver's Law, dating back to 1937, is among the first to view fashion as a recurring process: early adoption, peak saturation, decline, and rejection (Potts & Reeves-DeArmond, 2014). More recently, Zajdela et al. (2026) provide the first quantitative evidence of this phenomenon, applying a mathematical model to approximately 37,000 images of women's clothing spanning from 1869 to the present. The study finds that fashion is indeed cyclical, with trends coming back roughly every 20 years, though it is also stated that this cycle has become less clearly defined since the 1980s, as a wider range of styles tend to appear simultaneously. Behavioural studies support this, finding that nostalgic associations improve product evaluations even without personal experience of the period (Weingarten & Wei, 2023).

A gap therefore emerges between theory and method. While fashion is theorised to operate on multi-decade cycles, the inputs available to forecasting models span only a few years (Hou et al., 2024). On top of that, the literature on cyclicality establishes that trends recur in past data, but Zajdela et al. (2026) do not test whether that recurrence carries predictive value, and the forecasting evidence covers only seasonal cycles (Mall et al., 2019).

Closing this gap requires a signal with greater temporal depth than the data traditionally used for these tasks can offer. The Google Books Ngram Viewer corpus, comprised of over 40 million digitised texts, tracks normalised word frequencies from 1500 to 2022. It has been used across management concepts, linguistics and cultural studies (Madsen & Slåtten, 2022; Michel et al., 2011). Its primary strength is its temporal depth, allowing for historical analysis and the discovery of hidden patterns only observable at a macro level (Jurić, 2022; Ophir, 2016). Nonetheless, it has several limitations worth acknowledging. Relevant to this task, the dataset does not consider word ambiguity, has a publication lag of several years relative to actual trend peaks, and reflects cultural embeddedness rather than consumer behaviour (Kumar & Sahu, 2010; Pechenick et al., 2015).

These properties make the corpus an imperfect but unique proxy for cultural relevance, and one that, to the best of the author's knowledge, has yet to be used for this task. This study therefore tests whether a lexical signal carries forecasting information over a period long enough to contain multiple hypothesised cycles, sampled densely enough to characterise their shape, which no existing dataset in this literature provides. The outcome is informative in either direction. A positive result identifies a new input for multimodal forecasting; a negative one establishes that recurrence documented in visual data is not recoverable from this lexical signal.

---

## References

Avogaro, A., Capogrosso, L., Toaiari, A., Fummi, F., & Cristani, M. (2025). *New fashion products performance forecasting: A survey on evolutions, models and emerging trends* (arXiv:2501.10324). arXiv.

Brand, S., Jacobs, B., & Taljaard-Swart, H. (2023). I rent, swap or buy second-hand: Comparing antecedents for online collaborative clothing consumption models. *International Journal of Fashion Design, Technology and Education*, *16*(3), 275–287.

Dissanayake, K. (2026). Fashion re-commerce: A state-of-the-art review and future research agenda. *International Journal of Retail & Distribution Management*, 1–21.

Ferraro, C., Sands, S., & Brace-Govan, J. (2016). The role of fashionability in second-hand shopping motivations. *Journal of Retailing and Consumer Services*, *32*, 262–268.

Hou, Y., Li, J., He, Z., Yan, A., Chen, X., & McAuley, J. (2024). *Bridging language and items for retrieval and recommendation* (arXiv:2403.03952). arXiv.

Hsiao, W.-L., & Grauman, K. (2021). From culture to clothing: Discovering the world events behind a century of fashion images. In *Proceedings of the IEEE/CVF International Conference on Computer Vision* (pp. 1046–1055).

Jain, V., & Singh, R. (2025). Predicting fashion trends using machine learning and social media analytics. *Shodh Manjusha: An International Multidisciplinary Journal*, *2*(2), 169–180. <https://doi.org/10.70388/sm250151>

Jurić, T. (2022). Using digital humanities for understanding COVID-19: Lessons from digital history about earlier coronavirus pandemic. *medRxiv*, 2022–02.

Kumar, N., & Sahu, M. (2010). The evolution of marketing history: A peek through Google Ngram Viewer. *Asian Journal of Management Research*, *1*, 415–426.

Kuwahara, K. (2026). *When sellers are uncertain about quality* (arXiv:2601.04942). arXiv.

Liu, S., Liu, C., & Lang, C. (2024). Consumer engagement in fashion circularity in China: Exploring consumer online fashion resale through the lens of social practice theory. *Sustainability*, *16*(11), 4733.

Ma, Y., Ding, Y., Yang, X., Liao, L., Wong, W. K., & Chua, T.-S. (2020). Knowledge enhanced neural fashion trend forecasting. In *Proceedings of the 2020 International Conference on Multimedia Retrieval* (pp. 82–90).

Madsen, D. Ø., & Slåtten, K. (2022). The possibilities and limitations of using Google Books Ngram Viewer in research on management fashions. *Societies*, *12*(6), 171.

Mall, U., Matzen, K., Hariharan, B., Snavely, N., & Bala, K. (2019). GeoStyle: Discovering fashion trends and events. In *Proceedings of the IEEE/CVF International Conference on Computer Vision* (pp. 411–420).

Michel, J.-B., Shen, Y. K., Aiden, A. P., Veres, A., Gray, M. K., The Google Books Team, Pickett, J. P., Hoiberg, D., Clancy, D., Norvig, P., Orwant, J., Pinker, S., Nowak, M. A., & Aiden, E. L. (2011). Quantitative analysis of culture using millions of digitized books. *Science*, *331*(6014), 176–182.

Ophir, S. (2016). Big data for the humanities using Google Ngrams: Discovering hidden patterns of conceptual trends. *First Monday*.

Pechenick, E. A., Danforth, C. M., & Dodds, P. S. (2015). Characterizing the Google Books corpus: Strong limits to inferences of socio-cultural and linguistic evolution. *PLoS ONE*, *10*(10), e0137041.

Potts, N., & Reeves-DeArmond, G. (2014). *Re-evaluation of Laver's law in the context of fashion trend revival*.

Reike, D., Hekkert, M. P., & Negro, S. O. (2023). Understanding circular economy transitions: The case of circular textiles. *Business Strategy and the Environment*, *32*(3), 1032–1058.

Weingarten, E., & Wei, Z. (2023). Nostalgia and consumer behavior. *Current Opinion in Psychology*, *49*, 101555.

Wirtz, J., So, K. K. F., Mody, M. A., Liu, S. Q., & Chun, H. H. (2019). Platforms in the peer-to-peer sharing economy. *Journal of Service Management*, *30*(4), 452–483.

Zajdela, E. R., Abrams, D. M., Caticha, A., White, J., & Kohlberg, E. (2026, March 17). *Back in fashion: Modeling the cyclical dynamics of trends* [Conference presentation]. APS Global Physics Summit 2026, Denver, CO, United States.
