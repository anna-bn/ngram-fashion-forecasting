.DEFAULT_GOAL := help

prep: scripts/prep_data.sh
	./$

scrape:
	PYTHONPATH=src python scripts/scrape_ngrams.py

features:
	PYTHONPATH=src python scripts/build_features.py

test:
	pytest -v

clean-cache:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	
help:
	@echo "make scrape   - Scrape Google Books Ngram frequencies"
	@echo "make features - Build the feature table"
	@echo "make prep     - Run data preparation"

.PHONY: prep scrape features help