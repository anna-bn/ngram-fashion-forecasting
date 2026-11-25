# Literature Review

**Study:** Forecasting Fashion Macro-Trend Trajectories: A regression study using
longitudinal Google Books corpus frequency signals<br>
**Student:** Anna Aioola Busari Nasiru (2161613)<br>
**Supervisor:** dr. Javad Pourmostafa R. Sh.<br>
**Panel members:** dr. Willem van der Deijl-Kloeg, dr. Federico Zamberlan<br>
**Repository:** [https://gitlab.uvt.nl/capstone/2026-fall/u276920](https://gitlab.uvt.nl/capstone/2026-fall/u276920/-/tree/main)<br>
**Date:** 29 Sept 2026<br>
**Word count:** 800

---

## 1. Problem statement

Secondhand fashion has become the strongest circular solution for textiles, so aligning pricing strategies with customer expectations to enhance engagement and sales performance is more crucial than ever (Dissanayake, 2026). Because most secondhand purchases are driven by fashionability (Ferraro et al., 2016), a garment's trend trajectory is a valuable metric for pricing strategies, which non-professional sellers have little access to (Kuwahara, 2026). Existing fashion forecasting models rely on transactional datasets that are sparse before the 2010s (Hou et al., 2024), restricting analysis to short horizons, even though fashion trends are theorised to follow multi-decade cycles (Zajdela et al., 2026). This research aims to address this by implementing machine learning techniques on word frequencies from the Google Books corpus as a longitudinal proxy for cultural relevance (Michel et al., 2011):

> **Main RQ**: To what extent can word frequency signals extracted from the Google Books corpus forecast the relative cultural prominence of fashion terms at a five-year horizon?

- **RQ1.** How does the length of the historical input window affect predictive
  performance?
- **RQ2.** How does a linear baseline (Ridge regression) compare to a tree-based
  approach (XGBoost)?
- **RQ3.** To what extent is the 20-year cycle found in images of women's clothing
  (Zajdela et al., 2026) present in lexical frequency data, and how much predictive
  value does it add?

---

## 2. Literature review

Consumer-to-consumer re-commerce platforms have become central to secondhand markets, allowing individuals to resell personal items without traditional business constraints (Brand et al., 2023; Reike et al., 2023; Wirtz et al., 2019). However, non-professional sellers often lack the expertise to assess item value, affecting pricing and market efficiency (Kuwahara, 2026; Liu et al., 2024). And while existing research on seller uncertainty tends to focus on product quality and condition, a similar form of uncertainty arguably comes from the challenge of estimating how a garment's cultural relevance will develop over time.

Data-driven methods are becoming increasingly important in fashion forecasting. Studies show that multimodal models combining visual, textual, temporal and external signals outperform single-modality approaches (Avogaro et al., 2025; Jain & Singh, 2025). Model structure also matters. Mall et al. (2019) combined linear and cyclical functions to model street-imagery trends, reducing MAE from 0.0365 to 0.0145 over 26 weeks. However, their three-year window limits findings to seasonal cycles. Hsiao and Grauman (2021) forecast visual styles 20 years ahead using a century of vintage photographs. Autoregression barely outperformed the historical mean (MSE 0.098 vs. 0.099), while adding topics from 100 million news articles reduced it to 0.080. Their observations, however, were spaced four to five years apart, and Mall et al.’s cyclical model could not be fitted to century-scale data.

Whether styles follow long-term cycles therefore remains an open question, despite strong theoretical foundations. Laver’s Law (1937) first described fashion as a recurring process of adoption, peak saturation, decline and rejection (Potts & Reeves-DeArmond, 2014). More recently, Zajdela et al. (2026) provided the first quantitative evidence, analysing approximately 37,000 images of women’s clothing from 1869 onwards. They found that trends recur roughly every 20 years, although these cycles have become less distinct since the 1980s as more styles coexist. Behavioural studies further support this, showing that nostalgic associations improve product evaluations even without personal experience of the period (Weingarten & Wei, 2023).

A gap therefore remains between theory and method. Although fashion is theorised to follow multi-decade cycles, forecasting models rely on inputs spanning only a few years (Hou et al., 2024). Furthermore, while research establishes that trends recur in historical data, Zajdela et al. (2026) do not test their predictive value, and existing forecasting evidence is limited to seasonal cycles (Mall et al., 2019).

Closing this gap requires a signal with greater temporal depth than traditionally used in forecasting. The Google Books Ngram corpus, comprising over 40 million digitised texts, tracks normalised word frequencies from 1500 to 2022 and has been used in management, linguistics and cultural studies (Madsen & Slåtten, 2022; Michel et al., 2011). Its temporal depth enables historical analysis and the discovery of patterns only observable at a macro level (Jurić, 2022; Ophir, 2016). However, it has limitations, including word ambiguity, a publication lag of several years relative to actual trend peaks, and its use as only a proxy for cultural embeddedness (Kumar & Sahu, 2010; Pechenick et al., 2015).

These properties make the corpus an imperfect but unique input that, to the author’s knowledge, has not yet been used for this task. This study therefore tests whether lexical signals can support forecasting over a period long enough to capture multiple hypothesised cycles, with sufficient temporal resolution to characterise their shape, which existing datasets in this literature do not provide. Either outcome is informative. A positive result identifies a new input for multimodal forecasting, while a negative one suggests that recurrence observed in visual data may not be captured by lexical signals.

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
