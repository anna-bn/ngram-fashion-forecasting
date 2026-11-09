.DEFAULT_GOAL := help

all: results

# Pipeline
keywords:
	PYTHONPATH=src python scripts/generate_keywords.py

scrape:
	PYTHONPATH=src python scripts/scrape_ngrams.py

features:
	PYTHONPATH=src python scripts/build_features.py

split: features
	PYTHONPATH=src python scripts/run_split.py

train: split
	PYTHONPATH=src python scripts/run_train.py

predict: train
	PYTHONPATH=src python scripts/run_predict.py

results: predict
	PYTHONPATH=src python scripts/run_results.py

# Research questions (run after make all)
rq1:
	PYTHONPATH=src python scripts/run_rq1.py

rq2:
	PYTHONPATH=src python scripts/run_rq2.py

rq3:
	PYTHONPATH=src python scripts/run_rq3.py

experiments: rq1 rq2 rq3

# Project
install:
	pip install -e ".[dev]"

test:
	pytest -v

clean-cache:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +

help:
	@echo "make all         - Run the full pipeline through to results"
	@echo "make keywords    - Generate fashion keywords (needs GROQ_API_KEY)"
	@echo "make scrape      - Scrape Google Books Ngram frequencies"
	@echo "make features    - Build the feature table"
	@echo "make split       - Define the walk-forward folds"
	@echo "make train       - Fit the baseline model on each fold"
	@echo "make predict     - Predict on each fold's test rows"
	@echo "make results     - Results table and error plot"
	@echo "make experiments - RQ1 to RQ3 analyses (run after make all)"
	@echo "make install     - Install the package and dev tools"
	@echo "make test        - Run the test suite"
	@echo "make clean-cache - Remove __pycache__ and .pytest_cache"

.PHONY: all keywords scrape features split train predict results rq1 rq2 rq3 experiments install test clean-cache help