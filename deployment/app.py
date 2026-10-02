import pandas as pd
import requests
import streamlit as st

st.title("Book Genre Classifier")
st.write("Predicts whether a book title belongs to mystery, poetry or science.")

txt = st.text_area("Enter a book title:")

if st.button("Predict"):
    if not txt.strip():
        st.warning("Enter a title first.")
    else:
        r = requests.post("http://localhost:8000/predict", json={"text": txt})
        st.write("Prediction:", r.json()["prediction"])

st.sidebar.header("Model")
metrics = pd.read_csv("rmd/logs/metrics.csv")
st.sidebar.write(f"Test accuracy: {metrics['accuracy'][0]:.3f}")
st.sidebar.write("Trained on 53 book titles, so predictions are often wrong.")
