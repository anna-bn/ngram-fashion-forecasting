import os

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

# 1. load data (from CSV or SQLite)
# Option a: CSV
df = pd.read_csv("rmd/data/processed/books_clean.csv")

# option B: SQLite
# conn = sqlite3.connect("rmd/data/books.db")
# df = pd.read_sql("SELECT * FROM books;", conn)
# conn.close()

print(f"Loaded {len(df)} rows for classification")

# 2. train/test split
X_train, X_test, y_train, y_test = train_test_split(
    df["title"], df["label"], test_size=0.2, random_state=42, stratify=df["label"]
)

# 3. vectorize text
vec = TfidfVectorizer()
X_train_vec = vec.fit_transform(X_train)
X_test_vec = vec.transform(X_test)

# 4. train model
clf = LogisticRegression(max_iter=1000)
# clf = MultinomialNB()   # Try Naive Bayes too
clf.fit(X_train_vec, y_train)

# 5. evaluate
y_pred = clf.predict(X_test_vec)
acc = accuracy_score(y_test, y_pred)
print(f"Accuracy: {acc:.3f}")

print("Classification Report:")
print(classification_report(y_test, y_pred))

# 6. save metrics
os.makedirs("rmd/logs", exist_ok=True)
pd.DataFrame([{"accuracy": acc}]).to_csv("rmd/logs/metrics.csv", index=False)
print("Metrics saved to rmd/logs/metrics.csv")

# 7. save model + vectorizer
os.makedirs("models", exist_ok=True)

joblib.dump(clf, "models/model.pkl")
joblib.dump(vec, "models/vectorizer.pkl")

print("Model and vectorizer saved in 'models/'")
