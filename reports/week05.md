# 📅 Week 5: Data ingestion & classification

## 🛠️ 1. What I Built

- **Summary**: A four-stage pipeline that downloads book listings from books.toscrape.com, parses the titles out of the saved HTML, cleans them, stores them in SQLite, and trains a classifier to predict genre from the title. Each stage is a separate script with its own Makefile target, and `make all` runs the whole thing in order. I kept this separate from my thesis pipeline by putting it in `rmd/` with its own Makefile, so the exercise targets don't shadow my own.
- **Key Tools Used**: requests, BeautifulSoup, pandas, SQLite, scikit-learn, Make
- **Artifact Location**: `rmd/fetch_data.py`, `rmd/scrape_books.py`, `rmd/clean_books.py`, `rmd/classify.py`, `rmd/Makefile`
- **How to Run**:
  - [`pip install -e ".[dev]"` ] Installation steps (if needed)
  - [ `make -f rmd/Makefile all` ] Run command(s)
  - [ three timestamped HTML files in `rmd/data/raw/`, 53 books in `rmd/data/processed/books_clean.csv`, and an accuracy score written to `rmd/logs/metrics.csv` ] Expected output

## 🔍 2. My Exploration

- **What I Investigated Further**: I refactored the four procedural scripts into classes (`Fetcher`, `Scraper`, `Cleaner`, `Classifier`), which the workbook suggested as a next step. The refactor was prompted by something I ran into: when I ran `make all` a second time, the fetcher downloaded a fresh copy of each page, so every title ended up in the dataset twice. Accuracy jumped from 0.545 to 1.000, because the same titles were in both the training and test sets. In the class version I added `drop_duplicates()` to the `Cleaner`, so the pipeline gives the same answer no matter how many times it is run.
- **Where to look**: `rmd/pipeline.py`

## 🤖 3. Use of GenAI
- **What I Asked It To Do**: Starting the week 5 workbook I had concerns about overwriting existing work, because I using scraping for my own project, so I asked GenAI to list all exercises that could potentially be a problem for my existing work. I also asked it to adapt the workbook's scripts to a different folder, to debug an import error that broke `import requests`, and to help me write the class-based refactor for the further exploration section.
- **What I Got and Did With It**: It adapted the four workbook scripts to run from `rmd/` and flagged that the workbook's Makefile block would have overwritten my own `scrape` target, so I used a separate Makefile instead. It diagnosed an error where my `rmd/tokenize.py` was shadowing Python's standard library `tokenize`, which broke `import requests` through a chain of imports I would not have traced on my own. The fix was to run scripts with `python -m` from the repo root. It also spotted that my perfect 1.000 accuracy was data leakage from duplicate titles, which I verified by clearing the raw files and rerunning. I took its class refactor and ran it to confirm the deduplication actually held.
- **Risks or Misuses You Noticed**: I did not use GenAI for any major tasks this week so everything went pretty smooth. 

### AI–Reproducibility Connection

- How did your GenAI use (or non-use) affect the reproducibility of your work
  this week?
  It helped me build a pipeline that reproduces end to end in one command: four stages, each with its own Makefile target, and `make -f rmd/Makefile all` running them in order. It also caught the thing that would have broken reproducibility, which was duplicate data inflating my accuracy to a perfect 1.000. Fixing that with `drop_duplicates()` in the Cleaner means the pipeline now gives the same answer however many times it runs, which it did not before.
- Would the generated code need extra documentation or verification before
  someone else could rely on it?
  Yes, because the paths in the scripts are hardcoded relative to the repo root, so they only work if you run them from there.

### This Week's Trade-off

- **Efficiency vs. learning**: Again, like most weeks, it saved me a lot of time when it came to debugging and figuring out what the issue was anytime I got an error. Being able to understand what the fix should be when getting an error is a very valuable skill which is hard to develop if you constantly ask AI to solve it, but its difficult not to take the easy path when I know it will take me triple the time to figure it out. 
- **If you chose not to use GenAI for something**: Instead of blindly running all the code from the workbooks, I decided to create seperate paths to avoid overwriting. This saved me from a lot of trouble. 

### Responsible Use

- What did you do to make sure you *understood* the output rather than just
  used it? 
  I went through all the outputs carefully and asked the GenAI to explain further anytime I did not understand something. 
- What principle were you following when you decided that was enough?
  I don't want to have random copy-pasted files in my notebooks, but code that at least on a general level I can understand.


## 💬 4. Reflection

- How did this week's work support reproducibility or deployment?
  The pipeline runs end to end with one command, each stage writes its output to disk, and the raw HTML is saved locally so the source changing won't silently change my results. The seed is fixed at 42 so the train/test split is the same every run.
- What was most confusing, or most interesting? 
  The most interesting thing was the data leakage. It was a good reminder of how easy it is to introduce leakage without noticing, and that a suspiciously good score is a reason to go looking for a problem rather than something to be pleased about.
- If someone else opened your repo today, what would help them use this part?
  For my project, not much changed this week, so the main thing someone would open is the Week 5 exercise pipeline in `rmd/`. A short README in `rmd/` would help explain what the pipeline does and how to run it, especially since the scripts must be run from the repo root using `python -m rmd.fetch_data` rather than `python rmd/fetch_data.py`.