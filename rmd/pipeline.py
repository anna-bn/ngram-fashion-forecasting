"""Class-based version of the week 5 pipeline."""
import glob
import os
import sqlite3
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split


class Fetcher:
    """Downloads category pages and saves them with a timestamp."""

    def __init__(self, genres: dict, raw_dir: str = "rmd/data/raw") -> None:
        self.genres = genres
        self.raw_dir = raw_dir

    def run(self) -> list[str]:
        os.makedirs(self.raw_dir, exist_ok=True)
        saved = []
        for label, url in self.genres.items():
            stamp = time.strftime("%Y%m%d-%H%M%S")
            path = f"{self.raw_dir}/{label}-{stamp}.html"
            resp = requests.get(url)
            with open(path, "wb") as f:
                f.write(resp.content)
            saved.append(path)
        return saved


class Scraper:
    """Parses titles out of saved HTML files."""

    def __init__(self, raw_dir: str = "rmd/data/raw") -> None:
        self.raw_dir = raw_dir

    def run(self) -> pd.DataFrame:
        books = []
        for path in glob.glob(f"{self.raw_dir}/*.html"):
            label = os.path.basename(path).split("-")[0]
            with open(path, encoding="utf-8") as f:
                soup = BeautifulSoup(f.read(), "html.parser")
            for a in soup.find_all("a"):
                if a.get("title"):
                    books.append({"title": a["title"], "label": label})
        return pd.DataFrame(books)


class Cleaner:
    """Normalizes titles and stores the result."""

    def __init__(self, db_file: str = "rmd/data/books.db") -> None:
        self.db_file = db_file

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["title"] = df["title"].str.lower().str.strip()
        df = df.drop_duplicates()
        conn = sqlite3.connect(self.db_file)
        df.to_sql("books", conn, if_exists="replace", index=False)
        conn.close()
        return df


class Classifier:
    """Trains and evaluates a genre classifier."""

    def __init__(self, seed: int = 42) -> None:
        self.seed = seed

    def run(self, df: pd.DataFrame) -> float:
        X_train, X_test, y_train, y_test = train_test_split(
            df["title"], df["label"],
            test_size=0.2, random_state=self.seed, stratify=df["label"],
        )
        vec = TfidfVectorizer()
        clf = LogisticRegression(max_iter=1000)
        clf.fit(vec.fit_transform(X_train), y_train)
        y_pred = clf.predict(vec.transform(X_test))
        print(classification_report(y_test, y_pred))
        return accuracy_score(y_test, y_pred)


if __name__ == "__main__":
    GENRES = {
        "mystery": "http://books.toscrape.com/catalogue/category/books/mystery_3/index.html",
        "poetry": "http://books.toscrape.com/catalogue/category/books/poetry_23/index.html",
        "science": "http://books.toscrape.com/catalogue/category/books/science_22/index.html",
    }
    Fetcher(GENRES).run()
    df = Cleaner().run(Scraper().run())
    print(f"Accuracy: {Classifier().run(df):.3f}")
