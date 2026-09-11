.DEFAULT_GOAL := help

prep: scripts/prep_data.sh
	./$

scrape:
	PYTHONPATH=src python scripts/scrape_ngrams.py

features:
	PYTHONPATH=src python scripts/build_features.py

help:
	@echo "make scrape   - Scrape Google Books Ngram frequencies"
	@echo "make features - Build the feature table"
	@echo "make prep     - Run data preparation"

.PHONY: prep scrape features help