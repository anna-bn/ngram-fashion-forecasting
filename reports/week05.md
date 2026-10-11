# 📅 Week 5: Data ingestion & classification

## 🛠️ 1. What I Built
- **Summary**: I built a four-stage pipeline that downloads book listings from `books.toscrape.com`, extracts titles from the saved HTML, cleans the data, stores it in SQLite, and trains a classifier to predict genres from book titles. Each stage has its own script and Makefile target, while `make all` runs the entire pipeline in order. I kept the exercise separate from my capstone pipeline by placing everything in `rmd/` with its own Makefile, preventing conflicts with my existing targets.
- **Key Tools Used**: requests, BeautifulSoup, pandas, SQLite, scikit-learn, Make
- **Artifact Location**: 
    * [rmd/fetch_data.py](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/d9c6f73a2aea1621e483ec6e0e0a175c34a98e3c/rmd/fetch_data.py)
    * [rmd/scrape_books.py](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/d9c6f73a2aea1621e483ec6e0e0a175c34a98e3c/rmd/scrape_books.py)
    * [rmd/clean_books.py](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/d9c6f73a2aea1621e483ec6e0e0a175c34a98e3c/rmd/clean_books.py)
    * [rmd/classify.py](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/d9c6f73a2aea1621e483ec6e0e0a175c34a98e3c/rmd/classify.py)
    * [rmd/Makefile](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/d9c6f73a2aea1621e483ec6e0e0a175c34a98e3c/rmd/Makefile)
- **How to Run**:
    * Installation: Run `pip install -e ".[dev]"` from the repository root.
    * Commands: Run `make -f rmd/Makefile all`.
    * Expected output: Three timestamped HTML files in `rmd/data/raw/`, a cleaned dataset containing 53 books at `rmd/data/processed/books_clean.csv`, and a classification accuracy score saved to `rmd/logs/metrics.csv`.

## 🔍 2. My Exploration
- **What I Investigated Further**: I refactored the four procedural scripts into classes (`Fetcher`, `Scraper`, `Cleaner`, `Classifier`), which the workbook suggested as a next step. The refactor was prompted by something I ran into: when I ran `make all` a second time, the fetcher downloaded a fresh copy of each page, so every title ended up in the dataset twice. Accuracy jumped from 0.545 to 1.000, because the same titles were in both the training and test sets. In the class version I added `drop_duplicates()` to the `Cleaner`, so the pipeline gives the same answer no matter how many times it is run.
- **Where to look**: [rmd/pipeline.py](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/d9c6f73a2aea1621e483ec6e0e0a175c34a98e3c/rmd/pipeline.py)

## 🤖 3. Use of GenAI
- **What I Asked It To Do**: 
    * Review the Week 5 workbook exercises and identify anything that could overwrite or interfere with my existing capstone project.
    * Adapt the workbook scripts to work from the `rmd/` directory.
    * Debug an import error involving requests and help with the class-based refactor for the further exploration section.
- **What I Got and Did With It**:
    * Adapted the four workbook scripts and used a separate Makefile to avoid overwriting my existing scrape target.
    * Identified that `rmd/tokenize.py` was shadowing Python’s standard library tokenize module, causing import requests to fail. I fixed this by running scripts with `python -m` from the repository root.
    * Identified data leakage caused by duplicate titles behind my perfect accuracy score of 1.000, which I verified by clearing the raw files and rerunning the pipeline.
    * Applied the class-based refactor and tested it to confirm that deduplication worked correctly.
- **Risks or Misuses You Noticed**: 
    * I did not encounter any major issues with GenAI this week, but I still verified its suggestions by running the code and checking the results rather than assuming they were correct.

### AI–Reproducibility Connection
This week GenAI helped me build a pipeline that reproduces end-to-end in one command: four stages, each with its own Makefile target, and `make -f rmd/Makefile all` running them in order. It also caught the thing that would have broken reproducibility, which was duplicate data inflating my accuracy to a perfect 1.000. Fixing that with `drop_duplicates()` in the Cleaner means the pipeline now gives the same answer however many times it runs, which it did not before.

The generated code would need some additional documentation before someone else could rely on it, because the paths in the scripts are hardcoded relative to the repository root. This means the scripts only work when run from that directory, so the README should clearly explain where to run the commands from.

### This Week's Trade-off
- **Efficiency vs. learning**: Again, like most weeks, it saved me a lot of time when it came to debugging and figuring out what the issue was anytime I got an error. Being able to understand what the fix should be when getting an error is a very valuable skill which is hard to develop if you constantly ask AI to solve it, but its difficult not to take the easy path when I know it will take me triple the time to figure it out. 
- **If you chose not to use GenAI for something**: Instead of blindly running all the code from the workbooks, I decided to create seperate paths to avoid overwriting. This saved me from a lot of trouble. 

### Responsible Use
I made sure I understood the output by going through it carefully and asking GenAI for further explanations whenever something was unclear. My main principle was to avoid having random copy-pasted code in my repository. I wanted to make sure I understood the code at least on a general level before using it in my project.

## 💬 4. Reflection
This week’s work supported reproducibility by making the pipeline runnable end-to-end with a single command. Each stage saves its output to disk, and the raw HTML is stored locally so changes to the source website do not silently affect the results. I also fixed the random seed at 42 to keep the train/test split consistent across runs.

The most interesting part was discovering the data leakage I mentioned in section 3. It reminded me how easily leakage can occur without being noticed, and that a suspiciously good result should never been taken at face value. 

If someone opened my repository today, the main thing they would find is the Week 5 exercise pipeline in rmd/. Since my capstone project did not change much this week, adding a short README to `rmd/` would help explain what the pipeline does and how to run it. This is especially important because the scripts must be run from the repository root using commands such as `python -m rmd.fetch_data`, rather than `python rmd/fetch_data.py`.