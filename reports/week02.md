# 📅 Week 2: Bash, Make & Ruff

## 🛠️ 1. What I Built

- **Summary**: This week, I worked on making keyword generation for my database reproducible. Although I initially wanted to use Llama, I switched to Qwen, another open-weight model, accessed through the Groq API.
- **Key Tools Used**: Groq API, Qwen3.8-27B, Jupyter Notebook, ruff
- **Artifact Location**: 
    1. [⁠Keyword generation notebook](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/a62418a1a6fc5e505bb2b110d8d0cdf4eb07287e/notebooks/placeholder.ipynb)
    2. [⁠Fashion keyword annotation guidelines](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/2cc0fb816ab4100be392f301c2819e4b6a9a3334/notebooks/Fashion%20Keyword%20Annotation%20Guidelines.docx)
- **How to Run**:
    * Installation: Create a Groq API key at https://console.groq.com/home and add it to the keyword generation notebook.
    * Commands: Run all cells in the notebook in order.
    * Expected output: Two files generated under `data/`: `keywords_raw_1900_2019.csv` and `annotation_sheet_template.csv`.

## 🔍 2. My Exploration

- **What I Investigated Further**: I explored how to configure Ruff in `pyproject.toml` by adding a `[tool.ruff]` section. Keeping Ruff settings in the project makes them consistent and reproducible, as everyone working on the project can use the same rules without having to specify them manually through command-line flags.
- **Where to look**: [pyproject.toml](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/f5cf1f7a60a3a3286dd0b5e9ca66eeeeabbebbbd/pyproject.toml)

## 🤖 3. Use of GenAI
- **What I Asked It To Do**: 
    * Explain Bash scripts, Makefiles, and Ruff while following practical tutorials.
    * Troubleshoot terminal errors and help configure reproducible data-generation scripts.
    * Improve my fashion keyword generation pipeline, including saving datasets and preparing a human validation sheet for annotators.
- **What I Got and Did With It**:
    * Followed step-by-step instructions to create and run Bash scripts, configure Makefiles, and use Git.
    * Explored project-level configuration through `pyproject.toml`.
    * Developed a reproducible keyword-generation pipeline using an open-weight LLM through an API, saving raw keywords and preparing an annotation sheet with clear guidelines and references.
    * Understand unfamiliar tools and troubleshoot errors.
- **Risks or Misuses You Noticed**: 
    * Some errors resulted from my unfamiliarity with terminal commands, file paths, and Git rather than faulty code.
    * Running scripts repeatedly sometimes duplicated generated data.
    * AI suggestions occasionally made assumptions about my setup or gave overly confident explanations, so I needed to check the instructions against my actual files and outputs.

### AI–Reproducibility Connection
The use of GenAI significantly improved the reproducibility of my work this week because it helped me create a neat pipeline to generate a part of my database. This pipeline can easily be adopted by any person who would like to reproduce my work. However, the generated duplicates mentioned in the previous section highlighted the importance of including proper clean-up steps to ensure consistent and reproducible results.

## 💬 4. Reflection
The Reproducibility and Deployment course did not have the biggest impact on my work this week because I focused more on building one part of my database. Although I found the terminal tutorial interesting, I will continue using VS Code for most operations because it offers a more natural way of working. I find it easier to understand what I am doing, which I think helps me make fewer mistakes.

If someone opened my repository today, they would find an interesting part of my project that involves prompting an AI model. I reduced randomness by setting the model’s temperature to zero to make the generated results more consistent. I still need to add a `README.md` file explaining that users must generate their own API key to run the code. Without these instructions, it could take unnecessary time to figure out how to get everything working.