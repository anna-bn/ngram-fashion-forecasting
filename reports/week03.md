# 📅 Week 3: Testing, debugging & OOP

## 🛠️ 1. What I Built

- **Summary**: I restructured my thesis pipeline from Jupyter notebooks into an installable Python package. The pipeline now runs in three stages: keyword generation, Google Books Ngram scraping, and feature engineering.
- **Key Tools Used**: Requests, Groq API, pytest, Ruff, Make, Git
- **Artifact Location**:
    * [src/fashion_trends/config.py](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/main/src/fashion_trends/config.py?ref_type=heads)
    * [src/fashion_trends/keyword_generation.py](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/main/src/fashion_trends/keyword_generation.py?ref_type=heads)
    * [src/fashion_trends/ngram_scraping.py](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/main/src/fashion_trends/ngram_scraping.py?ref_type=heads)
    * [src/fashion_trends/feature_engineering.py](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/main/src/fashion_trends/feature_engineering.py?ref_type=heads)
- **How to Run**:
    * Installation: Run `pip install -e`. from the repository root, then set GROQ_API_KEY to your API key for keyword generation.
    * Commands: Run `make keywords`, then `make scrape`, followed by `make features`.
    * Expected output: `make features` reports the number of rows dropped at each filtering stage and the target distribution, then saves the processed dataset to `data/master_features.csv`. Each stage skips work when its output already exists, making reruns safe and preventing the completed annotation sheet from being overwritten.

## 🔍 2. My Exploration

- **What I Investigated Further**: I rewrote my tests using pytest's `parametrize`. Instead of writing a separate test function for every input, or putting several checks inside one function, I wrote each test once and gave it a list of inputs to run through. The useful part is that pytest treats every input as its own test, so if one fails the others still run and I can see exactly which input broke rather than just that something did. Writing it also showed me what I was not testing: all my cases are either normal text or empty text, and nothing covers the `lowercase=False` setting.
- **Where to look**: [tests/test_cleaner.py](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/22314eff0c57812e10c189f59ee1a1a7ae661510/tests/test_cleaner.py)

## 🤖 3. Use of GenAI
- **What I Asked It To Do**: 
    * Restructure my notebook code into Python package modules.
    * Make the pipeline more reproducible by organizing code into functions and moving shared constants into config.py.
- **What I Got and Did With It**: 
    * Rewrote most docstrings and comments in my own words.
    * Removed redundant code and simplified several functions.
    * Removed unnecessary checkpointing from the scraper, which originally rewrote the entire CSV around 300 times per run, even though scraping takes less than ten minutes.
- **Risks or Misuses You Noticed**: 
    * The generated code was often more defensive than necessary, making it more complicated than it needed to be.
    * I had to repeatedly simplify the code and remove unnecessary complexity.

### AI–Reproducibility Connection
This week’s AI use improved reproducibility significantly. The pipeline is now an installable package with a shared configuration file, fixed settings (`temperature=0` and a fixed random seed), and safeguards against accidentally overwriting existing files.

However, the generated keyword list still depends on the LLM setup. My keywords were generated using `qwen/qwen3.8-27b` at `temperature=0`, and a stratified sample was checked by human annotators. Using a different model or different settings could produce a different keyword list, meaning the original annotations would no longer apply.

### This Week's Trade-off
GenAI saved substantial time on work where I would have learned in mostly convention, package structure, logic and Makefile targets. Writing it myself would likely have made me a better programmer, but it would take me an unrealistic amount of time to finish. 

## 💬 4. Reflection
The pipeline now reproduces end-to-end from two commands, with dependencies mentioned in `pyproject.toml` and nothing hardcoded. The most confusing part was an import failure cause by the `tokenize.py` exercise, which was resolved by moving the file to a different directory (`rmd/tokenize.py`). The most interesting part was that I was able to execute an entire pipeline using only two commands. 

If someone opened my repo today I would advice to go through `src/fashion_trends/config.py`, because its a great overview of a lot of my design choices. 