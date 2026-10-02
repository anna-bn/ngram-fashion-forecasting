import glob
import os

import pandas as pd
from bs4 import BeautifulSoup

all_books = []

# go through all downloaded HTML files
for filepath in glob.glob("rmd/data/raw/*.html"):
    label = os.path.basename(filepath).split("-")[0]  # filenames start with genre

    with open(filepath, "r", encoding="utf-8") as f:
        html = f.read()

    soup = BeautifulSoup(html, "html.parser")
    titles = [a["title"] for a in soup.find_all("a") if a.get("title")]

    for t in titles:
        all_books.append({"title": t, "label": label})

# save processed dataset
os.makedirs("rmd/data/processed", exist_ok=True)
df = pd.DataFrame(all_books)
df.to_csv("rmd/data/processed/books.csv", index=False)

print(f"Saved {len(df)} books into rmd/data/processed/books.csv")
