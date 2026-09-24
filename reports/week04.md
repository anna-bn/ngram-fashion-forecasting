# 📅 Week 4: Environments & Docker

## 🛠️ 1. What I Built

- **Summary**: This week I added a Dockerfile that installs the package from pyproject.toml and runs the pipeline through make. I also extended the Makefile with a keyword generation target and cleaned it for easier navigation. In addition, I exported my conda environment to environment.yml. Finally, I worked on the root and READMEs, and added the R script which I used to analyze the annotator results. 
- **Key Tools Used**: Docker, conda, Make, pyproject.toml, Git, R
- **Artifact Location**: Dockerfile, Makefile, scripts/annotation_agreement.R, README.md, data/README.md
- **How to Run**:
  - [ `make install` ] Installation steps (if needed)
  - [ `make all`, which chains prep, scrape and features 
       Docker: `docker build -t u276920 .` then `docker run u276920`] Run command(s)
  - [the pipeline runs end to end and writes the feature table; `make test` passes 5 tests ] Expected output

## 🔍 2. My Exploration

- **What I Investigated Further**: This week I installed and run overleaf locally using Docker, which was fairly simple but very handy. 

## 🤖 3. Use of GenAI
- **What I Asked It To Do**: This week I asked the GenAI to explain what Docker is and what it's used for in simple terms, because the explanations I found online still didn't make it clear for me. I asked specifically how an image differs from a container, and why Docker is needed when conda already isolates packages. I also asked for help writing code: the all and install in the Makefile, the dependency and tool configuration in pyproject.toml, and an R script for the inter-annotator agreement. Finally, it helped me debug a few environment problems.
- **What I Got and Did With It**: I read through and adjusted the Makefile and pyproject.toml to match my own project structure. I did the same with the R script. It spotted that an active venv was shadowing conda on my PATH, and that my prep Makefile target used ./$ instead of ./$<. I applied the fix and tested it with make prep to confirm the script actually ran.
- **Risks or Misuses You Noticed**: It told me my tests were broken because a file was missing from a directory listing, while pytest simply wasn't installed in the environment I was in. It also wrote me a Dockerfile without asking, and if I pasted it without questioning it would have overwritten mine.

### AI–Reproducibility Connection
- How did your GenAI use (or non-use) affect the reproducibility of your work
  this week?
  It helped me build a more reproducible pipeline in a timely manner, through the Dockerfile that installs the project from pyproject.toml and runs everything through make all, Makefile targets that chain the prep, scrape and feature steps in order, and an environment.yml capturing the exact package versions. Together these mean someone else can clone the repo and run the pipeline without having to work out what to install or in what order.
- Would the generated code need extra documentation or verification before
  someone else could rely on it?
  Anything on my repo has been veriefied and tested to the best of my abilities, however as an inexperienced programmer I might have not noticed certain mistakes, so it's worth re-checking.

### This Week's Trade-off

- **Efficiency vs. learning**: did GenAI save you time this week? If so, what
  might you have learned by doing it by hand?
  As I explained last week, it really helped me produce code that would otherwise take me a very long time to finish, however I do understand that it would benefit my programming skills a lot if I did it by hand but that's a compromise I am willing to make. 

### Responsible Use

- What did you do to make sure you *understood* the output rather than just
  used it?
  I went through each line and made sure to understand what it did (for more complex code, this is something I struggle with but I notice that I am getting better at least grasping the concept as the weeks pass), and whenever I did not understand I asked the GenAI to explain what it did until I completely understood. This is one way I found bugs or things that didn't make sense in the GenAI's output. 
- What principle were you following when you decided that was enough?
  As long as I feel like the repo is my work and GenAI is a tool I use for convinience and learning, I think I am being responsible. At the moment there are still some sections in my src directory that I need to go over but other than that I feel comfortable with calling this repo my work. 

## 💬 4. Reflection

- How did this week's work support reproducibility or deployment?
  The Dockerfile made my repo deployable because it can now run from any machine that has Docker and not just my conda setup. Also my repo relies now more on pyproject.toml rather than enviroment.yml making it more reproducible. 
- What was most confusing, or most interesting?
  The most confusing part this week was that everytime I run a script I got a ModuleNotFound error for the most basic modules, which for sure I had installed before. After lots of trial and error, I realized that a venv was shadowing conda on PATH. But the most interesting and useful was the further exploration, where I installed Overleaf. This will definetely save me a lot of time and frustration.  
- If someone else opened your repo today, what would help them use this part?
  Firstly my root README for a general introduction and then the data/README because my data is fairly complicated to retrieve without a guide. 

## 🧭 5. Your Position, So Far

My workflow right now is fairly simple and GenAI is incorporated in most of it. I have created a chat specifically for the Capstone Project in Claude, so it has the necessary context for me to get the most out of it. Whenever I want to work on something new, like building a module, I describe my task, what I want it to include and ask it to create a first draft. Before anything I try to run it and more often than not I need to ask it multiple times to fix certain parts of the code before it is able to run. Then I go over the entire file and evaluate what aligns with my project and what does not. I go line by line trying to understand everything and whenever something does not make sense, or I simply do not understand what a code does I ask the GenAI to explain. When I am unsure about its reasoning, I google the specific problem and try to get answers through Python documentation, W3Schools, GeeksforGeeks or other online forms. Very rarely I use YouTube for more complex concepts. 

There is a clear pattern between the tasks I hand over to GenAI versus what I like to handle myself with minor GenAI input. Contents that people refer to for navigation and comprehension purposes in my project, such as Docstrings and READMEs, are tasks I conduct myself. This allows me to have full control over the user’s experience while going through my project and it is something I have the necessary skills to do by myself, for the most part. But I still find GenAI handy when it comes to Markdown code for tables and headings which I am not familiar with.  

However, a huge portion of my project is technical, and these are the tasks I prefer to hand over to GenAI because I am not fully comfortable nor capable of carrying them out myself without assistance. Unfortunately, this comes with its consequences. A specific moment this was made apparent to me, was when I was deciding on which features to engineer. I asked the GenAI to give me a full list of recommendations that I could engineer with what I had. I was short on time, so I quickly went over the list and after adjusting it slightly I asked it to build the script to produce them. After a few days, when I had more time to analyze the list and understand what each feature did, I realized that with the current setup there would be data leakage. Because I was using one of the latest models that were hyped to be very accurate, I was shocked that it made such a huge mistake.  From then on, I never trusted any of its outputs again and now I assume that all code it writes for me is flawed. And that is the part I currently struggle the most with, as I often have moments that I do not understand the code due to its complexity. I always try to ask it to simplify it for me whenever possible but that is unfortunately not always an option. 
