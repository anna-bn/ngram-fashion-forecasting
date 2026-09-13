# 📅 Week 3: Testing, debugging & OOP

## 🛠️ 1. What I Built

- **Summary**: I restructured my thesis pipeline from jupyter notebooks into an installable Python package. The pipeline now runs in three stages: keyword generation, Ngram scraping, and feature engineering.
- **Key Tools Used**: requests, Groq API, pytest, ruff, Make, Git
- **Artifact Location**: src/fashion_trends/config.py —> global project settings and thresholds
src/fashion_trends/keyword_generation.py 
src/fashion_trends/ngram_scraping.py 
src/fashion_trends/feature_engineering.py 
- **How to Run**:
  - [ pip install -e . from the repo root, then export GROQ_API_KEY="..." (for keyword generation) ] Installation steps (if needed)
  - [ make scrape, then make features ] Run command(s)
  - [ make features prints how many rows were dropped at each filter stage and the target distribution, and writes data/master_features.csv. Each stage skips work whose output already exists, so re-running is safe and will not overwrite the completed annotation sheet. ] Expected output

## 🔍 2. My Exploration

- **What I Investigated Further**: I added my own Makefile targets (make scrape, make features) so each pipeline stage runs with a single command.
- **Where to look** (optional): Makefile

## 🤖 3. Use of GenAI
- **What I Asked It To Do**: I used AI to restructure my notebook code into package modules, making my pipeline reproducible through functions and by moving constants into the shared config.py file.
- **What I Got and Did With It**: : I rewrote most of the docstrings and comments in my own words, removed redundant code, and simplified several functions (for instance, the scraper originally checkpointed after every keyword, rewriting the entire CSV around 300 times per run so I removed it since the scrape completes in under ten minutes)
- **Risks or Misuses You Noticed**: The produced code was overly defensive making it more complicated than it had to be. So although there were no major issues, this was something I had to fix repeatedly.

### AI–Reproducibility Connection
This week's AI use improved reproducibility significantly. The pipeline is now an installable package with a single config file, deterministic settings (temperature=0, fixed random seed), and guards to ensure no existing files are overwritten by accident. 
* Would the generated code need extra documentation or verification before someone else could rely on it?
The keyword list is itself LLM output, and its validity does not transfer across setups. My keywords were generated with a specific model (qwen/qwen3.8-27b) at temperature=0, and then a stratified sample was checked by human annotators. Anyone re-running this with a different model or different settings would produce a different keyword set, and the original annotation would no longer apply to it. The annotation step would have to be repeated before the resulting data could be trusted.

### This Week's Trade-off
GenAI saved substantial time on work where I would have learned mostly convention, package structure, retry logic, Makefile targets. Writing it myself would likely have made me a better programmer, but it would take me an unrealistic amount of time to finish. 

## 💬 4. Reflection
The pipeline now reproduces end to end from two commands, with dependencies mentioned in pyproject.toml and nothing hardcoded. The most confusing part was an import failure cause by the tokenizer.py exercise, which was resolved by moving the file to a different directory. The most interesting part was that I was able to execute an entire pipeline using only two commands. 

If someone opened my repo today I would advice to go through src/fashion_trends/config.py, because its a great overview of a lot of my design choices. 