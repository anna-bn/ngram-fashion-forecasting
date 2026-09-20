.DEFAULT_GOAL := help

all: prep scrape features

prep: scripts/prep_data.sh
	./$

scrape:
	PYTHONPATH=src python scripts/scrape_ngrams.py

features:
	PYTHONPATH=src python scripts/build_features.py

install:
	pip install -e ".[dev]"

test:
	pytest -v

clean-cache:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +

help:
	@echo "make all         - Run the full pipeline"
	@echo "make prep        - Run data preparation"
	@echo "make scrape      - Scrape Google Books Ngram frequencies"
	@echo "make features    - Build the feature table"
	@echo "make install     - Install the package and dev tools"
	@echo "make test        - Run the test suite"
	@echo "make clean-cache - Remove __pycache__ and .pytest_cache"

.PHONY: all prep scrape features install test clean-cache help