# Course exercises

Week 5 and 6 workbook exercises. Separate from the thesis project in the repo root.

## Pipeline

Run from the repo root:

```bash
make -f rmd/Makefile all
```

Scripts must be run with `python -m rmd.<name>` rather than `python rmd/<name>.py`,
because `rmd/tokenize.py` shadows Python's built-in `tokenize` module.

## API and app

Train and save the model:

```bash
python -m rmd.classify
```

Start the API, and leave it running:

```bash
make api
```

Check it is up, and try a prediction:

```bash
curl http://localhost:8000/health
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"text": "the grand design"}'
```

Then start the page in a second terminal:

```bash
make ui
```

![Streamlit app](../docs/streamlit-app.png)