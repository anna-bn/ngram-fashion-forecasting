import pandas as pd
import requests
import streamlit as st

API = "http://localhost:8000"

st.title("Book Genre Classifier")
st.write("Predicts whether a book title belongs to mystery, poetry or science.")

books = pd.read_csv("rmd/data/processed/books_clean.csv")

# Sidebar: sample inputs
st.sidebar.header("Try a sample")
samples = books.groupby("label").head(2)["title"].tolist()
for s in samples:
    if st.sidebar.button(s, key=s):
        st.session_state["txt"] = s

st.sidebar.header("Model")
metrics = pd.read_csv("rmd/logs/metrics.csv")
st.sidebar.write(f"Test accuracy: {metrics['accuracy'][0]:.3f}")
st.sidebar.write("Trained on 53 book titles, so predictions are often wrong.")

txt = st.text_area("Enter a book title:", key="txt")

if st.button("Predict"):
    if not txt.strip():
        st.warning("Enter a title first.")
    else:
        r = requests.post(f"{API}/predict", json={"text": txt})
        st.write("Prediction:", r.json()["prediction"])

# Example predictions from the dataset
st.subheader("Example predictions")
if st.button("Run on 6 titles from the dataset"):
    rows = []
    for _, row in books.groupby("label").head(2).iterrows():
        r = requests.post(f"{API}/predict", json={"text": row["title"]})
        rows.append({
            "title": row["title"],
            "actual": row["label"],
            "predicted": r.json()["prediction"],
        })
    result = pd.DataFrame(rows)
    result["correct"] = result["actual"] == result["predicted"]
    st.dataframe(result)
