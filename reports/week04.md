# 📅 Week 4: Environments & Docker

## 🛠️ 1. What I Built

- **Summary**: This week, I added a Dockerfile that installs the package using `pyproject.toml` and runs the pipeline through Make. I also added a keyword generation target to the Makefile and reorganized it for easier navigation. Additionally, I exported my Conda environment to `environment.yml`, updated the root and data READMEs, and added an R script to analyze the annotator results.
- **Key Tools Used**: Docker, conda, Make, pyproject.toml, Git, R
- **Artifact Location**: 
    * [Dockerfile](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/main/Dockerfile?ref_type=heads)
    * [Makefile](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/main/Makefile?ref_type=heads)
    * [scripts/annotation_agreement.R](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/main/scripts/annotation_agreement.R?ref_type=heads)
    * [README.md](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/d9c6f73a2aea1621e483ec6e0e0a175c34a98e3c/README.md)
    * [data/README.md](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/d9c6f73a2aea1621e483ec6e0e0a175c34a98e3c/data/README.md)
    * [rmd/environment.yml](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/d9c6f73a2aea1621e483ec6e0e0a175c34a98e3c/rmd/environment.yml)
- **How to Run**:
    * Installation: Run `make install`.
    * Commands: Run `make all` to execute the `prep`, `scrape`, and `features` stages. Alternatively, build and run the Docker image using `docker build -t u276920`. followed by `docker run u276920`.
    * Expected output: The pipeline runs end-to-end and generates the feature table. All five tests pass when running `make test`.

## 🔍 2. My Exploration

- **What I Investigated Further**: This week, I installed and ran Overleaf locally using Docker. The setup was fairly simple and very handy. However, I learned that I need to keep the Docker application running whenever I want to use it, otherwise Overleaf will not work.

## 🤖 3. Use of GenAI
- **What I Asked It To Do**: 
    * Explain Docker in simple terms, especially the difference between an image and a container and why Docker is useful when Conda already isolates packages.
    * Help write the all and install targets in the Makefile, configure dependencies and tools in `pyproject.toml`, and create an R script to calculate inter-annotator agreement.
    * Debug a few environment and Makefile issues.
- **What I Got and Did With It**:
    * Reviewed and adjusted the Makefile, `pyproject.toml`, and R script to fit my project structure.
    * Identified that an active virtual environment was taking priority over Conda on my PATH.
    * Fixed a Makefile issue where ./$@ was used instead of ./$<, then ran make prep to confirm the script worked.
- **Risks or Misuses You Noticed**:
    * It incorrectly suggested my tests were broken because a file was missing from a directory listing, when the actual issue was that pytest was not installed in the active environment.
    * It generated a Dockerfile without asking, which could have overwritten my existing file if I had copied it without checking.

### AI–Reproducibility Connection
GenAI helped me build a more reproducible pipeline in less time. I added a Dockerfile that installs the project using `pyproject.toml` and runs the pipeline through `make all`. The Makefile targets execute the prep, scraping, and feature engineering steps in order, while `environment.yml` records the Conda environment and its package versions. Together, these make it easier for someone else to set up the project and run the pipeline without having to figure out the dependencies or execution order themselves.

Although I have reviewed and tested the code in my repository to the best of my ability, it may still contain mistakes that I have overlooked due to my limited programming experience. Therefore, the code would benefit from further review and testing before others rely on it.

### This Week's Trade-off

- **Efficiency vs. learning**: As I explained last week, it really helped me produce code that would otherwise take me a very long time to finish, however I do understand that it would benefit my programming skills a lot if I did it by hand but that's a compromise I am willing to make. 

### Responsible Use
I went through each line and made sure to understand what it did (for more complex code, this is something I struggle with but I notice that I am getting better at least grasping the concept as the weeks pass), and whenever I did not understand I asked the GenAI to explain what it did until I completely understood. This is one way I found bugs or things that didn't make sense in the GenAI's output. 
  
As long as I feel like the repo is my work and GenAI is a tool I use for convinience and learning, I think I am being responsible. At the moment there are still some sections in my src directory that I need to go over but other than that I feel comfortable with calling this repo my work. 

## 💬 4. Reflection
The Dockerfile made my repo deployable because it can now run from any machine that has Docker and not just my conda setup. Also my repo relies now more on `pyproject.toml` rather than `enviroment.yml` making it more reproducible. 

The most confusing part this week was that everytime I run a script I got a `ModuleNotFound` error for the most basic modules, which for sure I had installed before. After lots of trial and error, I realized that a venv was shadowing conda on PATH. But the most interesting and useful was the further exploration, where I installed Overleaf. This will definetely save me a lot of time and frustration.  
  
Someone opening my repository would benefit from reading the root README.md for a general introduction, followed by data/README.md, which explains how to retrieve the data, as this process is fairly complicated without a guide.

## 🧭 5. Your Position, So Far
My workflow right now is fairly simple and GenAI is incorporated in most of it. I have created a chat specifically for the Capstone Project in Claude, so it has the necessary context for me to get the most out of it. Whenever I want to work on something new, like building a module, I describe my task, what I want it to include and ask it to create a first draft. Before anything I try to run it and more often than not I need to ask it multiple times to fix certain parts of the code before it is able to run. Then I go over the entire file and evaluate what aligns with my project and what does not. I go line by line trying to understand everything and whenever something does not make sense, or I simply do not understand what a code does I ask the GenAI to explain. When I am unsure about its reasoning, I google the specific problem and try to get answers through Python documentation, W3Schools, GeeksforGeeks or other online forms. Very rarely I use YouTube for more complex concepts. 

There is a clear pattern between the tasks I hand over to GenAI versus what I like to handle myself with minor GenAI input. Contents that people refer to for navigation and comprehension purposes in my project, such as Docstrings and READMEs, are tasks I conduct myself. This allows me to have full control over the user’s experience while going through my project and it is something I have the necessary skills to do by myself, for the most part. But I still find GenAI handy when it comes to Markdown code for tables and headings which I am not familiar with.  

However, a huge portion of my project is technical, and these are the tasks I prefer to hand over to GenAI because I am not fully comfortable nor capable of carrying them out myself without assistance. Unfortunately, this comes with its consequences. A specific moment this was made apparent to me, was when I was deciding on which features to engineer. I asked the GenAI to give me a full list of recommendations that I could engineer with what I had. I was short on time, so I quickly went over the list and after adjusting it slightly I asked it to build the script to produce them. After a few days, when I had more time to analyze the list and understand what each feature did, I realized that with the current setup there would be data leakage. Because I was using one of the latest models that were hyped to be very accurate, I was shocked that it made such a huge mistake.  From then on, I never trusted any of its outputs again and now I assume that all code it writes for me is flawed. And that is the part I currently struggle the most with, as I often have moments that I do not understand the code due to its complexity. I always try to ask it to simplify it for me whenever possible but that is unfortunately not always an option. 