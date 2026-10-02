get-data:
	python -m rmd.fetch_data

books-scrape:
	python -m rmd.scrape_books

books-clean:
	python -m rmd.clean_books

books-train:
	python -m rmd.classify

all: get-data books-scrape books-clean books-train

.PHONY: get-data books-scrape books-clean books-train all