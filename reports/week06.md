# 📅 Week 6: Web deployment & model serving

## 🛠️ 1. What I Built

- **Summary**: I put the week 5 classifier behind a web service. The classifier and vectorizer are now saved to `models/` as pickles instead of being retrained on every request, a FastAPI service loads them once at startup and exposes a `/predict` endpoint that takes a book title and returns a genre, plus a `/health` endpoint to check the service is up. On top of that there is a Streamlit page where you can type a title and get a prediction back, with the model's test accuracy shown in the sidebar so it is clear the predictions are often wrong. I also added `api` and `ui` targets to the Makefile so neither command has to be remembered.
- **Key Tools Used**: FastAPI, uvicorn, Streamlit, joblib, scikit-learn, Make, curl
- **Artifact Location**: `deployment/api.py`, `deployment/app.py`, `rmd/classify.py` (model saving), `Makefile`, `rmd/README.md`, `docs/streamlit-app.png`
- **How to Run**:
  - [`pip install -e ".[dev]"`] Installation steps (if needed)
  - [Train and save the model: `python -m rmd.classify` Start the API: `make api`, then in a second terminal `make ui`] Run command(s)
  - [`curl http://localhost:8000/health` returns `{"status":"RMD-OK"}`, and the Streamlit page at `http://localhost:8501` returns a genre for any title you enter] Expected output

## 🔍 2. My Exploration
- **What I Investigated Further**: I went further with the Streamlit app, adding sample titles in the sidebar that fill the text box when clicked, and a button that runs the model over six titles from the dataset and shows actual against predicted in a table. 
- **Where to look**: `deployment/app.py` `docs/streamlit-app.png`

## 🤖 3. Use of GenAI
- **What I Asked It To Do**: I asked for help working through the week 6 workbook the same way as last week, with the workbook's code adapted to my own folder structure so nothing would clash with my project. I also asked it to extend the Streamlit app beyond what the workbook required, and for help clearing the ruff errors that showed up once ruff was actually installed.
- **What I Got and Did With It**: It flagged that the workbook contradicts itself, telling you to put the API in `deployment/` but then writing `uvicorn src.api:app` in the commands, and gave me the corrected path. It also spotted that the workbook's Dockerfile copies `src` and `models` but never `deployment`, so the API file would not have been in the image at all. For ruff I took its suggestion to raise the line length. I wrote the extended Streamlit app from its draft and ran it to check the sample buttons and the example predictions table actually worked.
- **Risks or Misuses You Noticed**: It kept guessing why the ruff errors kept occuring. Although not a major risk, its guesswork something to keep in mind. 

### AI–Reproducibility Connection
- How did your GenAI use (or non-use) affect the reproducibility of your work
  this week?
  It helped me get the service to a point where someone else can actually run it. The model is saved to a file instead of being retrained every time, both commands have their own Makefile target, and the steps are written down in a README. Before this week the only way to see the classifier do anything was to run the training script and read the terminal output.
- Would the generated code need extra documentation or verification before
  someone else could rely on it?
  Some of it. The service needs the model file to exist before it will start, and that file is not in the repo, so anyone cloning it has to train the model first. The app also needs the data files from last week's pipeline. I wrote the steps in the README in the right order, but if someone skips one they just get an error that does not explain what went wrong.

### This Week's Trade-off
- **Efficiency vs. learning**: GenAI saved me a lot of time this week as I had never used FastAPI or Streamlit before. I did not have to spend hours looking at documentation to implement them in my repo, which saved me a lot of time but cost me a learning opportunity.
- **If you chose not to use GenAI for something**: This week I did not work on the pipeline of my Capstone project so there weren't any decisions that had to be made, which is when I usually handle myself.

### Responsible Use
- What did you do to make sure you *understood* the output rather than just
  used it?
  I asked GenAI to explain the changes it had to make in the notebook in order to not overwrite any of my existing files, to make sure it didn't include or exlude anything beyond of what I asked it. 
- What principle were you following when you decided that was enough?
  I thought this was enough because of the simplicity of the task (basically following the notebook and making slight changes to adjust to my needs).

## 💬 4. Reflection
- How did this week's work support reproducibility or deployment?
  This is the first week where the work is deployment rather than reproducibility. The model is saved once and loaded by the service instead of being retrained on every request, which is both faster and means the thing being served is a fixed artefact rather than something that could change between runs. The two commands to start it are Makefile targets.
- What was most confusing, or most interesting?
  The most interesting part this week was seeing how the model classified the book titles I fed it. When it got something wrong, the mistake often made sense from the wording. For example it classified "The Silent Patient", a psychological thriller, as science, probably because of the word "patient". The model is only looking at individual words with no sense of what the title is about, so a single word that appears often in science titles is enough to pull the whole prediction that way.
- If someone else opened your repo today, what would help them use this part?
  The README in `rmd/` has the commands in the right order, which is what they would need. The bigger issue is that the thing being served is the book classifier from the exercise, not my own model, so someone opening the repo would see a demo that has nothing to do with my thesis. That is because my pipeline never saves the model it fits, which I only noticed this week and should fix soon.