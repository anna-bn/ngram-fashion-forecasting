all: clean prep

prep: scripts/prep_data.sh
	./$<

clean:
	rm -rf data

help:
	@echo "make prep  - Run data preparation"
	@echo "make clean - Remove data files"
	@echo "make all   - Clean + Prep"
