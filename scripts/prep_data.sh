#!/usr/bin/env bash

# Safety flags:
# -e: exit immediately on non-zero exit status
# -u: treat unset variables as an error
# -o pipefail: pipe returns status of the last command to exit with non-zero
set -euo pipefail

# 1. Directory Structure
echo "[INFO] Preparing data directory structure..."
mkdir -p data

# 2. Download Dataset
RAW_FILE="data/iris.csv"
curl -L -o "$RAW_FILE" https://raw.githubusercontent.com/uiuc-cse/data-fa14/gh-pages/data/iris.csv
echo "[INFO] Downloaded sample dataset: $RAW_FILE"

# 3. Add Custom Row
echo "custom,0.1,0.2,0.3,setosa" >> "$RAW_FILE"
echo "[INFO] Added one synthetic row."

# 4. Report Summary
LINES=$(wc -l < "$RAW_FILE")
echo "[REPORT] Dataset now has $LINES rows."
echo "[INFO] Done!"
