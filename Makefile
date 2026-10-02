.DEFAULT_GOAL := help

all: features models

# Pipeline
keywords:
	PYTHONPATH=src python scripts/generate_keywords.py

scrape:
	PYTHONPATH=src python scripts/scrape_ngrams.py

features:
	PYTHONPATH=src python scripts/build_features.py

models:
	PYTHONPATH=src python scripts/run_models.py

# Deployment
api:
	uvicorn deployment.api:app --reload --port 8000

ui:
	streamlit run deployment/app.py

# Project
install:
	pip install -e ".[dev]"

test:
	pytest -v

clean-cache:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +

# Coursework
prep: scripts/prep_data.sh
	./$<

help:
	@echo "make all         - Build features and run models"
	@echo "make keywords    - Generate fashion keywords (needs GROQ_API_KEY)"
	@echo "make scrape      - Scrape Google Books Ngram frequencies"
	@echo "make features    - Build the feature table"
	@echo "make models      - Run the models"
	@echo "make api         - Start the FastAPI service on port 8000"
	@echo "make ui          - Start the Streamlit app"
	@echo "make install     - Install the package and dev tools"
	@echo "make test        - Run the test suite"
	@echo "make clean-cache - Remove __pycache__ and .pytest_cache"
	@echo "make prep        - Run data preparation"

.PHONY: all keywords scrape features models api ui install test clean-cache prep help