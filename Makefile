.DEFAULT_GOAL := help

all: results

# Pipeline
keywords:
	PYTHONPATH=src python scripts/generate_keywords.py

scrape: keywords
	PYTHONPATH=src python scripts/scrape_ngrams.py

features: scrape
	PYTHONPATH=src python scripts/build_features.py

split: features
	PYTHONPATH=src python scripts/run_split.py

train: split
	PYTHONPATH=src python scripts/run_train.py

predict: train
	PYTHONPATH=src python scripts/run_predict.py

results: predict
	PYTHONPATH=src python scripts/run_results.py

# Project
install:
	pip install -e ".[dev]"

test:
	pytest -v

clean-cache:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +

# RMD coursework
prep: scripts/prep_data.sh
	./$<

api:
	uvicorn deployment.api:app --reload --port 8000

ui:
	streamlit run deployment/app.py

help:
	@echo "make all         - Run the full pipeline through to results"
	@echo "make keywords    - Generate fashion keywords (needs GROQ_API_KEY)"
	@echo "make scrape      - Scrape Google Books Ngram frequencies"
	@echo "make features    - Build the feature table"
	@echo "make split       - Define the walk-forward folds"
	@echo "make train       - Fit the baseline model on each fold"
	@echo "make predict     - Predict on each fold's test rows"
	@echo "make results     - Results table and error plot"
	@echo "make api         - Start the FastAPI service on port 8000"
	@echo "make ui          - Start the Streamlit app"
	@echo "make install     - Install the package and dev tools"
	@echo "make test        - Run the test suite"
	@echo "make clean-cache - Remove __pycache__ and .pytest_cache"
	@echo "make prep        - Run data preparation"

.PHONY: all keywords scrape features split train predict results api ui install test clean-cache prep help