# 📅 Week 2: Bash, Make & Ruff

## 🛠️ 1. What I Built

- **Summary**: This week I worked on making keyword generation for my database reproducible. Although I wanted to use the llama model, I ended up using qwen, also an open-weights model. 
- **Key Tools Used**: Groq API, Qwen3.8-27B
- **Artifact Location**: 
1) keyword generation -> https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/main/notebooks/placeholder.ipynb?ref_type=heads
2) Annotator guidelines -> https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/main/notebooks/Fashion%20Keyword%20Annotation%20Guidelines.docx?ref_type=heads
- **How to Run**:
  - [1. Creat API key via https://console.groq.com/home 2. Paste in file the keyword generation file 3. Run script ] Installation steps
  - [Run all parts in notebook] Run command(s)
  - [2 files: keywords_raw_1900_2019.csv and annotation_sheet_template.csv under .\data  ] Expected output

## 🔍 2. My Exploration

- **What I Investigated Further**: I tried merging a branch with the main tree using my computer's terminal. However, I found it quite confusing so I ended up doing it via VScode. 

## 🤖 3. Use of GenAI
- **What I Asked It To Do**: Running Bash Script Tutorial
https://gemini.google.com/app/f3aafa9c3d9c74ae

User prompt: im following instructions for this tutorial. did I do it correctly? and where am I supposed to put this command:chmod +x scripts/prep_data.sh ./scripts/prep_data.sh
Response: Your script contents inside nano are written correctly.
Those commands (chmod ... and ./scripts/...) do not go inside the text file. They are Bash commands that you run in your regular terminal shell prompt after saving and exiting nano.


1Save and exit nano
Inside the editor

Press Ctrl + O (WriteOut), then press Enter / Return to confirm saving to scripts/prep_data.sh.
Press Ctrl + X to exit the editor.
Verification: You should see your standard command prompt reappear (ending in $ or %).

2Make the script executable
In the terminal prompt

Type or paste the following command and press Enter:
chmod +x scripts/prep_data.sh


Verification: The command will complete silently without showing any error messages.

3Run the script
In the terminal prompt

Execute the script with:
./scripts/prep_data.sh


Verification: You should see the terminal download the dataset and print the output lines ending with [INFO] Done!.

User prompt: this is expected output: [INFO] Preparing data... [INFO] Downloaded sample dataset: data/iris.csv [INFO] Added one synthetic row. [REPORT] Dataset now has 151 rows. [INFO] Done! but mine has 152 rows. is that very bad?
Response: No, it is not bad at all, and it is very easy to fix.
This happens because you ran ./scripts/prep_data.sh more than once, or the synthetic row was appended twice.
The original iris.csv file has 150 rows (plus a header line, making it 151 lines, or 150 data lines). Your script uses >> (echo "custom,..." >> $RAW_FILE), which appends to the end of the file rather than overwriting it. Every time the script runs, it adds another synthetic row:
Run 1: 151 rows
Run 2: 152 rows
Run 3: 153 rows
To reset the file and get the expected 151 rows, remove the downloaded file and run the script once:


1Delete the current CSV
Terminal

Remove the existing dataset so the script can start fresh:
rm data/iris.csv


Verification: The command completes silently without errors.

2Re-run the script
Terminal

Execute the script one time:
./scripts/prep_data.sh


Verification: The terminal should print [REPORT] Dataset now has 151 rows..

User prompt: (base) annasmac@macbookair my_project % git status fatal: not a git repository (or any of the parent directories): .git (base) annasmac@macbookair my_project % 
Response: This error means Git has not been initialized in your my_project folder yet.
To turn this folder into a Git repository, initialize Git and check the status again:


1Initialize Git repository
In my_project directory

Run the initialization command:
git init


Verification: The terminal will output Initialized empty Git repository in .../my_project/.git/.

2Check repository status
Terminal

Run status again:
git status


Verification: Instead of an error, you will see your branch name (e.g., On branch main or On branch master) and an untracked files list containing scripts/ and data/.

User prompt: (base) annasmac@macbookair my_project % git clone https://gitlab.uvt.nl/u276920/test-project Cloning into 'test-project'... warning: redirecting to https://gitlab.uvt.nl/u276920/test-project.git/ remote: Enumerating objects: 3, done. remote: Total 3 (delta 0), reused 0 (delta 0), pack-reused 3 (from 1) Receiving objects: 100% (3/3), done. (base) annasmac@macbookair my_project % cd repo cd: no such file or directory: repo (base) annasmac@macbookair my_project % 
Response: The cloned folder was named test-project, not repo. The tutorial instructions likely used repo as a placeholder name.
Enter the newly cloned directory with:
cd test-project


Once inside, check its status to verify:
git status


Your prompt will switch to (base) annasmac@macbookair test-project %, confirming you are inside the cloned repository.

User prompt: so I shouldn't run the following given I have data in the folder data?:🤔 Why data/ contents do not get committed Last practical, we added the contents of data/ to .gitignore. The prep_data.sh script gives you the dataset including it’s source and confirmation the step can be rerun. Most importantly: data might be sensitive and will make your repository very big and slow. ⛩️ Having no raw data committed is one of the gate criteria. If you need (sample) data elsewhere (eg for tests), make sure it’s i) indeed a sample, ii) it’s in another directory. Stage a file: prepare changes to be committed: Bash echo "Hello git" > hello.txtgit add hello.txt
Response: You can safely run those commands. Running echo "Hello git" > hello.txt and git add hello.txt only affects the file hello.txt—it will not commit your data.
Here is why:
Explicit Staging: git add hello.txt names one specific file. It tells Git to stage only hello.txt, leaving the data/ folder untouched.
The Rule Explained: The warning from your practical means do not commit raw datasets into Git (e.g., avoid running git add data/ or committing large/sensitive files). Because your prep_data.sh script downloads the dataset automatically, anyone who clones the repo can just run the script to get the data.
The .gitignore Safety Net: As long as data/ is listed in your .gitignore file, Git will ignore it anyway, even if you accidentally run broader commands like git add ..
To run the commands properly, enter them as two separate lines in your terminal:
echo "Hello git" > hello.txt
git add hello.txt


Verify that only hello.txt is prepared for commit:
git status


You should see hello.txt listed in green under "Changes to be committed," and nothing from data/.

User prompt: (base) annasmac@macbookair test-project % prep: scripts/prep_data.sh         ./$< zsh: parse error near `\n' (base) annasmac@macbookair test-project % 
Response: Those two lines belong inside a file named Makefile, not directly in your terminal prompt.
The terminal shell (zsh) doesn't understand prep: scripts/prep_data.sh or $<, which is why it returned a syntax parse error.


1Create or open the Makefile
Terminal

Open the Makefile using nano:
nano Makefile



2Add the target rule
Inside nano

Paste the target definition into the file:
prep: scripts/prep_data.sh
	./$<


Important: The indentation before ./$< must be a real Tab character, not spaces. Make will throw a missing separator error if spaces are used.
Save and exit:
Press Ctrl + O, then hit Enter to save.
Press Ctrl + X to exit nano.

3Run the Make command
Terminal

Now execute the target through Make:
make prep


Verification: Make will look at scripts/prep_data.sh and execute ./scripts/prep_data.sh.

User prompt: is this correct:(base) annasmac@macbookair test-project % make prep make: *** No rule to make target `scripts/prep_data.sh', needed by `prep'.  Stop. (base) annasmac@macbookair test-project % 
Response: This is an error. make cannot find the file scripts/prep_data.sh inside your current directory (test-project).
This happened because you originally created scripts/prep_data.sh inside the my_project directory. When you ran git clone ... test-project and cd test-project, you entered a new, separate folder that doesn't contain the scripts/ folder yet.
To fix this, copy the scripts/ folder from my_project into test-project:


1Copy the scripts directory over
Terminal

Run this command from inside test-project:
cp -r ../scripts .


Verification: Run ls scripts/ to confirm that prep_data.sh is listed.

2Ensure executable permissions
Terminal

Make sure the copied script has execution rights:
chmod +x scripts/prep_data.sh



3Run Make again
Terminal

Execute your make target:
make prep


Verification: Make will find the dependency and run ./scripts/prep_data.sh, printing the dataset preparation messages.

User prompt: is this correct:zsh: parse error near `\n' (base) annasmac@macbookair test-project % nano Makefile (base) annasmac@macbookair test-project % make prep make: *** No rule to make target `scripts/prep_data.sh', needed by `prep'.  Stop. (base) annasmac@macbookair test-project % cp -r ../scripts . (base) annasmac@macbookair test-project % chmod +x scripts/prep_data.sh (base) annasmac@macbookair test-project % make prep                     ./scripts/prep_data.sh [INFO] Preparing data directory structure...   % Total    % Received % Xferd  Average Speed  Time    Time    Time   Current 	                             Dload  Upload  Total   Spent   Left   Speed 100   3716 100   3716   0      0  17471      0                              0 [INFO] Downloaded sample dataset: data/iris.csv [INFO] Added one synthetic row. [REPORT] Dataset now has      152 rows. [INFO] Done! (base) annasmac@macbookair test-project % 
Response: The Makefile and your commands worked properly: Make found scripts/prep_data.sh, executed ./scripts/prep_data.sh, downloaded the data, and finished with [INFO] Done!.
The only minor discrepancy is the row count reporting 152 rows instead of the expected 151 rows.
When you copied ../scripts earlier, if ../data was also present or if data/iris.csv already had the synthetic row appended before running make prep, the script appended another line on top of it.
If your practical requires the clean target count of 151 rows, reset the dataset and rerun make:
rm -f data/iris.csv
make prep


Verification: It should download fresh data and print [REPORT] Dataset now has 151 rows..

User prompt: how: A common practice is to add a clean rule that removes generated files. clean: rm -r data ​ Run with: make clean
Response: To add the clean rule, edit your existing Makefile using nano:


1Open the Makefile
Terminal

Run:
nano Makefile



2Add the clean rule
Inside nano

Move the cursor to the bottom of the file (below your prep rule) and add:
clean:
	rm -rf data


Important: The line indented under clean: must start with a Tab character, not spaces. Using rm -rf (adding -f) is also good practice because it avoids throwing an error if the data folder doesn't exist yet.
Save and exit:
Press Ctrl + O, then Enter to save.
Press Ctrl + X to exit nano.

3Run make clean
Terminal

Remove the generated data folder by running:
make clean


Verification: Run ls to verify that the data/ folder is gone.
Now you can run make clean anytime you want to wipe generated artifacts, followed by make prep to regenerate the dataset from scratch.

User prompt: so now I have this? prep: scripts/prep_data.sh         ./$< clean:           rm -rf data
Response: Yes, exactly. Your Makefile should look just like that:
prep: scripts/prep_data.sh
	./$<

clean:
	rm -rf data


Make sure the empty space at the start of ./$< and rm -rf data is a single Tab keypress and not spaces.
You can now test the complete cycle in your terminal:
make clean
make prep


Because make clean deletes the old data directory, running make prep immediately afterward will fetch a fresh copy and output the exact expected count of 151 rows.

User prompt: do add this as well:all: clean prep
Response: Open your Makefile with nano Makefile and place all: clean prep at the very top of the file.
By default, when someone types just make without specifying a target, Make automatically executes the first rule it encounters. Placing all at the top ensures make runs the full sequence (clean, then prep).
Here is what your final Makefile should look like:
all: clean prep

prep: scripts/prep_data.sh
	./$<

clean:
	rm -rf data


(Remember to ensure the recipe lines under prep: and clean: use a Tab character for indentation).
Save with Ctrl + O, press Enter, then exit with Ctrl + X.
Now you can test it by simply running:
make


Make will automatically run clean first, wipe the data/ folder, and then run prep to give you a clean download with exactly 151 rows.

User prompt: correct?:(base) annasmac@macbookair test-project % make prep   # runs data preparation make clean  # deletes data folder make all    # runs clean, then prep make help   # shows instructions ./scripts/prep_data.sh [INFO] Preparing data directory structure...   % Total    % Received % Xferd  Average Speed  Time    Time    Time   Current 	                             Dload  Upload  Total   Spent   Left   Speed 100   3716 100   3716   0      0  85145      0                              0 [INFO] Downloaded sample dataset: data/iris.csv [INFO] Added one synthetic row. [REPORT] Dataset now has      152 rows. [INFO] Done! make: *** No rule to make target `#'.  Stop. rm -rf data make: *** No rule to make target `#'.  Stop. rm -rf data ./scripts/prep_data.sh [INFO] Preparing data directory structure...   % Total    % Received % Xferd  Average Speed  Time    Time    Time   Current 	                             Dload  Upload  Total   Spent   Left   Speed 100   3716 100   3716   0      0 101.0k      0                              0 [INFO] Downloaded sample dataset: data/iris.csv [INFO] Added one synthetic row. [REPORT] Dataset now has      152 rows. [INFO] Done! make: *** No rule to make target `#'.  Stop. make prep  - Run data preparation make clean - Remove data files make all   - Clean + Prep make: *** No rule to make target `#'.  Stop. (base) annasmac@macbookair test-project % 
Response: Not quite. You copied a block of explanatory lines all at once into your terminal, including the comments (# ...), which caused two issues:
The # error: In zsh, when you paste comments directly without interactive comments enabled, the terminal treats # as an argument to make, so make complains: No rule to make target '#'. Stop.
The 152 rows issue: Because make prep ran first before make clean, it appended another synthetic row onto the existing file, keeping the count at 152 instead of resetting cleanly to 151.
The tutorial intended those lines as individual examples of what commands you can run, not a single block to paste all together.
Run them individually one at a time (without the # comments):
make clean


(Wipes the data/ folder)
make prep


(Runs data preparation fresh — this will now show exactly 151 rows)
make all


(Cleans first, then runs prep)
make help


(Displays the help instructions)

User prompt: from this: Let’s intentionally write some “bad” code: import os, sysdef add(a,b): return a+b x= 1+2print("The sum:", add(x,5) ) ​ Save this as example.py. 🧽 Step 4 – Run Ruff Run Ruff in your terminal: Bash ruff check example.py I get:(base) annasmac@macbookair test-project % ruff check example.py E902 No such file or directory (os error 2) --> example.py:1:1 Found 1 error. (base) annasmac@macbookair test-project % 
Response: The error E902 No such file or directory means the file example.py does not exist yet in your current directory (test-project).
You need to create and save example.py first before running Ruff on it.


1Create and open example.py
Terminal

Open the file in nano:
nano example.py



2Paste the bad code
Inside nano

Paste the following code into the editor:
import os, sys
def add(a,b): return a+b

x=  1+2
print("The sum:", add(x,5) )


Save and exit:
Press Ctrl + O, then hit Enter to save.
Press Ctrl + X to exit nano.

3Run Ruff check
Terminal

Now run Ruff to inspect the file:
ruff check example.py


Verification: Ruff will find formatting and unused import issues (such as unused os and sys) instead of complaining that the file is missing.

User prompt: no but I want to do it the way its done in the tutorial so via vscode
Response:

1Open the test-project folder in VS Code
Terminal

From your terminal inside test-project, run:
code .


Verification: VS Code will launch with test-project open in the Explorer sidebar. (If your terminal says command not found: code, simply launch VS Code normally from your Applications/Dock and go to File > Open Folder... and select test-project.)

2Create and save example.py
Inside VS Code

In the VS Code file explorer on the left, click the New File icon (or go to File > New File).
Name the file example.py.
Paste the code into the editor:
import os, sys
def add(a,b): return a+b

x=  1+2
print("The sum:", add(x,5) )


Save the file by pressing Cmd + S.
Verification: The solid dot next to example.py in the top tab will disappear, indicating the file is saved.

3Run Ruff check
VS Code Terminal or macOS Terminal

Run Ruff in your terminal (either the VS Code built-in terminal opened with `Ctrl + `` or your regular macOS Terminal):
ruff check example.py


*Verification:* Ruff will now detect the code issues (like unused imports `os` and `sys`) instead of giving the `E902` file missing error.



User prompt: how Try adding a [tool.ruff] section to your pyproject.toml Explore what changes when you configure Ruff inside the TOML instead of running with CLI flags Think about: Why is it beneficial to keep Ruff settings inside the project itself?
Response:

1Create pyproject.toml
Inside VS Code

In the VS Code file explorer (left sidebar), click the New File icon.
Name the file exactly: pyproject.toml.

2Add Ruff configuration
Inside VS Code

Paste the following standard configuration into pyproject.toml:
[tool.ruff]
# Set the maximum line length
line-length = 88

# Target Python version
target-version = "py311"

[tool.ruff.lint]
# Enable specific rule sets:
# E / W: pycodestyle errors and warnings
# F: Pyflakes (detects unused imports, undefined variables)
# I: isort (sorts imports automatically)
select = ["E", "F", "I"]

# Rules to ignore (if any)
ignore = []


Save the file with Cmd + S.

3Run Ruff without extra flags
Terminal

Run Ruff in your terminal:
ruff check example.py


Verification: Ruff automatically picks up the rules configured under [tool.ruff.lint] (like checking for unsorted imports with I) without needing flags like --select E,F,I typed in the command line.
What Changes Between TOML Configuration vs. CLI Flags
CLI Flags (ruff check --select E,F,I example.py): Ephemeral and manual. Every developer must remember and type the exact arguments every time they run the command.
pyproject.toml Configuration: Persistent and automated. Running a simple ruff check . applies the exact line length, rule selections, and ignore directives configured in the file.
Why Keeping Ruff Settings Inside the Project Is Beneficial
Reproducibility Across Environments: Everyone working on the repository—as well as automated CI/CD pipelines (like GitLab CI or GitHub Actions)—runs the exact same linters and formatting rules without configuration drift.
Editor Integration: IDEs like VS Code read pyproject.toml directly. The Ruff extension formats files and underlines errors on save automatically based on these rules.
Zero Command Clutter: Developers and automation workflows do not need long, error-prone terminal commands; commands stay clean (ruff check ., ruff format .).
Single Source of Truth: pyproject.toml centralizes configuration for Python packaging, dependencies, build tools, and linters in one standard location.

User prompt: what does ruff do?
Response: Ruff is an extremely fast, modern Python linter and code formatter written in Rust. It serves as an all-in-one replacement for multiple traditional Python tools like Flake8, Black, isort, and Bandit.
Its primary jobs include:
Linting (ruff check): Scans your Python code without running it to catch syntax errors, unused imports, undefined variables, styling violations (PEP 8), security vulnerabilities, and bad practices.
Auto-Fixing (ruff check --fix): Automatically repairs safe issues it flags, such as removing unused imports, fixing broken syntax, or standardizing syntax idioms.
Code Formatting (ruff format): Restructures whitespace, indentation, quotes, and line wrapping to enforce a consistent, uniform layout across your repository (built as a drop-in, 10–100x faster replacement for black).
Import Sorting: Automatically organizes, groups, and sorts Python import statements alphabetically and logically (replacing isort).
Because it is compiled in Rust, Ruff typically runs 10 to 100 times faster than older Python-based linters, providing near-instant feedback in your terminal, IDE, or CI/CD pipelines.

User prompt: explain:Explore what changes when you configure Ruff inside the TOML instead of running with CLI flags Think about: Why is it beneficial to keep Ruff settings inside the project itself?
Response: What Changes: TOML vs. CLI Flags
When you run Ruff from the command-line interface (CLI) using flags, you have to specify your rules and parameters every single time:
# Running with CLI flags
ruff check --select E,F,I --line-length 88 --target-version py311 example.py


When you move those settings into pyproject.toml, Ruff automatically reads the configuration file as its default behavior.
# Running with pyproject.toml configured
ruff check example.py


The concrete differences this causes:
Command Simplification: The CLI command collapses from a long string of flags down to just ruff check or ruff format.
State Persistence: Flags vanish the moment your terminal session ends. TOML settings persist in the repository across reboots, new shells, and different machines.
Scope Application: CLI flags only apply to the specific files or folders passed into that command execution. A pyproject.toml file applies globally across the entire repository root and all subdirectories by default.
Tool Discovery: Other developer tools (like the VS Code Ruff extension, pre-commit hooks, and CI/CD pipelines) cannot read the shell flags you typed into your terminal, but they automatically parse pyproject.toml.
Why Keeping Settings Inside the Project Itself Is Beneficial
1. Reproducibility Across Environments If two developers work on the same code without a config file, one might run ruff check --select E,F while another runs ruff check --select ALL. They will see different errors and constantly fight over formatting styles. Placing settings inside pyproject.toml ensures that every collaborator and every machine checks code against the exact same standards.
2. CI/CD and Automation Alignment In production or team workflows, continuous integration pipelines (such as GitLab CI or GitHub Actions) run linters automatically on pull requests. Because the pipeline runs in a separate virtual container, having the configuration committed in the repository guarantees the automated runner evaluates code identically to how you evaluated it locally before pushing.
3. Version Control and History Because pyproject.toml is tracked by Git, code style choices become part of the project's commit history. If the team decides to adjust line length from 88 to 100 characters or enable a new rule set, that decision is documented in a commit message and pull request, making team standards explicit and auditable.
4. Zero-Friction Onboarding A new teammate or grader only needs to clone the repository and run ruff check. They do not need to read a README detailing ten different terminal flags to type, nor do they risk misconfiguring their environment.
5. Python Ecosystem Standardization Under PEP 518 and PEP 621, pyproject.toml is the universal configuration standard for modern Python projects. Instead of cluttering your root directory with separate files like .flake8, setup.cfg, .isort.cfg, and tox.ini, Ruff consolidates everything into a single, structured file.

Using Llama in VS Code
https://gemini.google.com/app/1fab7e0d157fba06

User prompt: but can u do it like this cause I already have a data folder:import os import pandas as pd os.makedirs("../data", exist_ok=True) unique_df = pd.DataFrame({"keyword": unique_keywords}) unique_df.to_csv("../data/unique_keywords_1900_2019.csv", index=False)
Response: Yes, that is the exact right way to do it.
If your notebook is running inside a subfolder (like notebooks/ or src/), ../data steps up one level to your project root where your existing data folder lives.
Because exist_ok=True is set, Python will not overwrite, wipe, or recreate your existing folder—it simply verifies that the folder is there before saving.
Apply that same ../data relative path to both your unique_df and your validation_sheet:
import os
import pandas as pd

# Safe check: verifies the root data folder without touching existing files
os.makedirs("../data", exist_ok=True)

# 1. Save the 213 unique keywords
unique_df = pd.DataFrame({"keyword": unique_keywords})
unique_df.to_csv("../data/unique_keywords_1900_2019.csv", index=False)

# 2. Save the 72-item human validation sample
validation_sheet.to_csv("../data/human_validation_sample.csv", index=False)

try:
    validation_sheet.to_excel("../data/human_validation_sample.xlsx", index=False)
    print("Files successfully saved to project root /data folder!")
except ModuleNotFoundError:
    print("Saved .csv successfully. (Run `pip install openpyxl` if you also need the .xlsx file)")


Both files will now land inside your existing root data/ directory alongside your other project assets.

User prompt: where do I change the column names of the validation sheet?
Response: You change them directly in the cell where you build validation_sheet, before saving it to CSV/Excel.
There are two parts you can customize:
1. Change the Annotation / Question Columns
To change the blank columns your annotators fill out, simply rename the string keys inside the brackets:
validation_sheet = validation_sample[["decade", "keyword"]].copy()

# ---> CHANGE YOUR CUSTOM ANNOTATION COLUMN NAMES HERE <---
validation_sheet["valid_garment_1_0"] = ""          # was: is_valid_garment_product
validation_sheet["accurate_for_decade_1_0"] = ""    # was: is_historically_accurate
validation_sheet["prominent_trend_1_0"] = ""        # was: was_culturally_prominent
validation_sheet["annotator_notes"] = ""            # was: notes_or_anachronism_era


2. Change the Base Columns (decade, keyword)
If you also want to rename the original metadata columns (for example, to make them title case or more formal for human reviewers), use .rename():
# Rename existing columns
validation_sheet = validation_sheet.rename(columns={
    "decade": "Decade_Period",
    "keyword": "Fashion_Keyword"
})


Full Example in Place
import os
import pandas as pd

# 1. Take the base sample
validation_sheet = validation_sample[["decade", "keyword"]].copy()

# 2. Rename original columns (optional)
validation_sheet = validation_sheet.rename(columns={
    "decade": "Decade",
    "keyword": "Keyword"
})

# 3. Add your custom evaluation columns with your chosen names
validation_sheet["Is_Garment"] = ""
validation_sheet["Historical_Accuracy"] = ""
validation_sheet["Cultural_Prominence"] = ""
validation_sheet["Notes"] = ""

# 4. Save to your existing root /data folder
os.makedirs("../data", exist_ok=True)
validation_sheet.to_csv("../data/human_validation_sample.csv", index=False)
validation_sheet.to_excel("../data/human_validation_sample.xlsx", index=False)

print("Columns in exported sheet:", validation_sheet.columns.tolist())



User prompt: no in original code
Response: Depending on which "original code" you are referring to, here is exactly where the column names live and how to change them:
1. If you mean the Sampling Cell you ran (Cell 43 / 45)
In the cell where validation_sheet is created, the column names are defined on these exact assignment lines:
# In your original sampling cell:
validation_sheet = validation_sample[["decade", "keyword"]].copy()

# ---> CHANGE THE COLUMN NAMES RIGHT HERE INSIDE THE QUOTES <---
validation_sheet["is_valid_garment_product"] = ""   # <-- Edit this name
validation_sheet["is_historically_accurate"] = ""    # <-- Edit this name
validation_sheet["was_culturally_prominent"] = ""    # <-- Edit this name
validation_sheet["notes_or_anachronism_era"] = ""    # <-- Edit this name

validation_sheet.to_csv("../data/human_validation_sample.csv", index=False)


Change the strings inside the quotes (e.g. validation_sheet["garment_check"] = ""), and that becomes the header in the exported file.
2. If you mean the initial LLM Function (generate_fashion_keywords)
If you want the base columns (like bringing back category so annotators see it, or renaming keyword) to come directly from the generator:
In the prompt:
Output Format:
Return ONLY raw CSV content with three columns: id,category,keyword


At the bottom of generate_fashion_keywords: Currently it does:
return df[["id", "keyword"]]

If you want category included in your master table and validation sheet:
return df[["id", "category", "keyword"]]


3. If you mean the 12-Decade Loop
Where the decade column is named:
# Inside your for loop:
df_decade.insert(0, "decade", decade_label)  # <-- "decade" is the column name here


If you change it to df_decade.insert(0, "Decade_Period", decade_label), then master_df and validation_sample will use "Decade_Period" instead of "decade".

User prompt: change so that this also saves in the data file:decade_dfs = {} master_list = [] for start_year in range(1900, 2020, 10): end_year = start_year + 9 decade_label = f"{start_year}-{end_year}" print(f"Generating {decade_label}...") df_decade = generate_fashion_keywords(start_year, end_year) df_decade.insert(0, "decade", decade_label) decade_dfs[decade_label] = df_decade master_list.append(df_decade) time.sleep(2) master_df = pd.concat(master_list, ignore_index=True) master_df.to_csv("keywords_master_1900_2019.csv", index=False) print("\nDone! Master table shape:", master_df.shape)
Response: import os
import time
import pandas as pd

# Verify the root data folder exists
os.makedirs("../data", exist_ok=True)

decade_dfs = {}
master_list = []

for start_year in range(1900, 2020, 10):
    end_year = start_year + 9
    decade_label = f"{start_year}-{end_year}"
    
    print(f"Generating {decade_label}...")
    
    df_decade = generate_fashion_keywords(start_year, end_year)
    df_decade.insert(0, "decade", decade_label)
    
    # Save individual decade CSV inside the data folder
    df_decade.to_csv(f"../data/keywords_{decade_label}.csv", index=False)
    
    decade_dfs[decade_label] = df_decade
    master_list.append(df_decade)
    
    time.sleep(2)

# Combine and save master table inside the data folder
master_df = pd.concat(master_list, ignore_index=True)
master_df.to_csv("../data/keywords_master_1900_2019.csv", index=False)

print("\nDone! Master table shape:", master_df.shape)
print("Saved to ../data/keywords_master_1900_2019.csv and individual decade files.")


What changed:
Added os.makedirs("../data", exist_ok=True) at the top so Python confirms the directory path before executing.
Added df_decade.to_csv(f"../data/keywords_{decade_label}.csv", index=False) inside the loop so each decade is saved individually to disk as it finishes.
Updated the master file output path to ../data/keywords_master_1900_2019.csv.

User prompt: actually I dont need the individual decade files
Response: import os
import time
import pandas as pd

# Verify the root data folder exists
os.makedirs("../data", exist_ok=True)

decade_dfs = {}
master_list = []

for start_year in range(1900, 2020, 10):
    end_year = start_year + 9
    decade_label = f"{start_year}-{end_year}"
    
    print(f"Generating {decade_label}...")
    
    df_decade = generate_fashion_keywords(start_year, end_year)
    df_decade.insert(0, "decade", decade_label)
    
    decade_dfs[decade_label] = df_decade
    master_list.append(df_decade)
    
    time.sleep(2)

# Combine and save only the master table to disk
master_df = pd.concat(master_list, ignore_index=True)
master_df.to_csv("../data/keywords_master_1900_2019.csv", index=False)

print("\nDone! Master table shape:", master_df.shape)
print("Saved to ../data/keywords_master_1900_2019.csv")



User prompt: changed it a bit:os.makedirs("../data", exist_ok=True) decade_dfs = {} raw_list = [] for start_year in range(1900, 2020, 10): end_year = start_year + 9 decade_label = f"{start_year}-{end_year}" print(f"Generating {decade_label}...") df_decade = generate_fashion_keywords(start_year, end_year) df_decade.insert(0, "decade", decade_label) decade_dfs[decade_label] = df_decade raw_list.append(df_decade) time.sleep(2) raw_df = pd.concat(raw_list, ignore_index=True) raw_df.to_csv("../data/keywords_raw_1900_2019.csv", index=False) print("Data shape:", raw_df.shape)
Response: Naming it raw_df and saving as keywords_raw_1900_2019.csv is much better data science practice—it explicitly documents that this is the uncurated, direct generation output before any technical cleaning, validation sampling, or Ngram querying.
The loop syntax, path handling, and indexing logic are completely solid.
Now you can feed raw_df directly into your stratified sampling code for the human annotators:
# 1. Technical hygiene on the raw output
clean_df = raw_df.copy()
clean_df["keyword"] = clean_df["keyword"].astype(str).str.strip().str.lower()
clean_df = clean_df.drop_duplicates(subset=["decade", "keyword"])

# 2. Stratified random sample (6 per decade = 72 items)
SAMPLE_SIZE = 6
RANDOM_SEED = 42

validation_sample = (
    clean_df.groupby("decade")
    .sample(n=SAMPLE_SIZE, random_state=RANDOM_SEED)
    .reset_index(drop=True)
)

# 3. Export validation sheet to the same ../data directory
validation_sheet = validation_sample[["decade", "keyword"]].copy()
validation_sheet["is_valid_garment"] = ""
validation_sheet["is_period_accurate"] = ""
validation_sheet["is_prominent_trend"] = ""
validation_sheet["annotator_notes"] = ""

validation_sheet.to_csv("../data/human_validation_sample.csv", index=False)
print(f"Exported {len(validation_sheet)} items to ../data/human_validation_sample.csv")



User prompt: give me better file names for the annotator list
Response: Here are better naming conventions depending on whether you are prioritizing thesis archiving, multi-annotator tracking, or pipeline order:
1. Academic & Thesis-Standard (Self-Documenting)
These clearly communicate the dataset contents, sampling method, and size for reproduction in an appendix or thesis repository:
fashion_keywords_validation_sample_n72.xlsx
keyword_historical_validation_stratified.csv
llm_fashion_lexicon_evaluation_sample.xlsx
2. Multi-Annotator Setup (Practical Workflow)
If two independent annotators are reviewing the exact same 72 items to calculate inter-annotator agreement (Cohen’s κ), name the files by annotator ID to keep raw submissions distinct:
Blank master: annotation_sheet_template_n72.xlsx
Annotator 1: annotation_task_reviewer_A.xlsx
Annotator 2: annotation_task_reviewer_B.xlsx
Reconciliation / Gold Standard: annotation_adjudicated_master.xlsx
3. Pipeline Step-Indexed (Cleanest for Your Project Directory)
If you want your data/ folder sorted sequentially in the terminal or file explorer:
01_keywords_raw_1900_2019.csv
02_validation_sample_stratified_n72.xlsx
03_annotator_scores_consolidated.csv
04_ngram_timeseries_matrix.csv
Recommendation
For sending to your reviewers and storing in your project directory, go with:
data/annotation_task_reviewer_A.xlsx (for the actual file sent)
and data/02_validation_sample_stratified_n72.csv (for the script export)
The n72 immediately tells anyone reading the filename the exact sample size without needing to open the sheet.

User prompt: write clear instructions for the annotators. need to be as clear and simple as possible.
Response: Fashion Keyword Annotation Guidelines
Overview
You will evaluate 72 fashion terms spanning 12 decades (1900–2019). For each row, you will assess whether the keyword is a valid garment and whether it matches the assigned decade.
Please enter 1 (Yes) or 0 (No) for Columns C, D, and E.
Column Definitions
1. is_valid_garment (Column C)
Is this term a finished, tangible wearable item (clothing, outerwear, footwear, hat, bag, or wearable accessory)?
Enter 1 if: It is a completed wearable product (e.g., hobble skirt, oxford shoe, tea gown, feather boa).
Enter 0 if: It is a raw textile/fabric (crepe, chiffon, tweed), a hairstyle (bob cut), a beauty trend (smoky eye), a body shape (hourglass figure), or a non-wearable object.
2. is_period_accurate (Column D)
Did this garment exist and see documented wear during the specified decade?
Enter 1 if: The item was worn during that decade (even if it originated earlier or persisted later).
Enter 0 if: It is an anachronism—either not yet invented (e.g., bikini in the 1920s) or completely obsolete before that decade began (e.g., Victorian bustle in the 1930s).
3. is_prominent_trend (Column E)
Was this item a notable fashion trend, silhouette marker, or cultural staple of that era?
Enter 1 if: It is strongly associated with the period’s style or saw a marked surge in adoption (e.g., mini skirt in the 1960s, power suit in the 1980s).
Enter 0 if: It is an unchanging, flat utilitarian staple with no stylistic cycle (e.g., plain socks, apron, work handkerchief), or was too obscure to be considered a trend.
4. annotator_notes (Column F)
Mandatory if you score any column 0: Briefly state why (e.g., "Raw fabric, not a garment", "1950s style, not 1920s", "Men's military wear").
Optional if all columns are 1: Leave blank.
Scoring Examples

Decade
Keyword
is_valid_garment
is_period_accurate
is_prominent_trend
annotator_notes
1920–1929
cloche hat
1
1
1
(Leave blank)
1900–1909
crepe
0
1
1
Raw textile, not a finished garment.
1910–1919
slingback shoe
1
0
0
Anachronism; emerged in the late 1930s.
1980–1989
plain apron
1
1
0
Basic domestic workwear, not a fashion trend.
1960–1969
beehive
0
1
1
Hairstyle, not wearable clothing.

Annotation Rules
Work Independently: Do not discuss the items with other evaluators until all sheets are collected.
Search When Uncertain: If you do not recognize a historical term, search primary archive collections (e.g., Metropolitan Museum Costume Institute, V&A Archive, or Vogue Archive) before scoring.
Save Format: Save your completed file under your name (e.g., annotation_task_annotator_1.xlsx).

User prompt: for the first column I have is_unambigious also im going to let them type yes/no, think its more clear for humans. also make instructions much shorter
Response: Fashion Keyword Annotation Guidelines
Evaluate each keyword against its assigned decade. For Columns C, D, and E, type Yes or No.
Column Guide
is_unambiguous (Column C)
Does the term clearly refer to clothing/fashion without major non-fashion meanings?
Yes: Unmistakably clothing/accessories (tea gown, hobble skirt, oxford shoe).
No: Ambiguous with food, tools, transportation, or raw textiles (crepe, train, fan, muff, canvas).
is_period_accurate (Column D)
Was this garment actually worn during this specific decade?
Yes: Documented wear during the period.
No: Anachronism—invented decades later or long obsolete (bikini in 1910; bustle in 1950).
is_prominent_trend (Column E)
Was it a culturally notable fashion trend or signature silhouette?
Yes: Notable style trend or period marker (cloche hat in the 1920s; power suit in the 1980s).
No: Unchanging generic basic (plain apron, work socks) or too obscure to be a trend.
annotator_notes (Column F)
Leave blank if all answers are Yes. If any answer is No, write a brief reason (e.g., "Food/fabric ambiguity", "1950s trend, not 1910s").
Quick Examples

Decade
Keyword
is_unambiguous
is_period_accurate
is_prominent_trend
annotator_notes
1920–1929
cloche hat
Yes
Yes
Yes


1900–1909
crepe
No
Yes
Yes
Ambiguous with food and paper
1910–1919
slingback shoe
Yes
No
No
Emerged late 1930s
1980–1989
plain socks
Yes
Yes
No
Static basic, not a fashion trend

Instructions for Submission
Score independently without discussing terms with others.
If unfamiliar with a historical term, a quick search in the Met Costume Institute or V&A Archive is encouraged.
Save your file as validation_annotator_[YourName].xlsx.

User prompt: please add a reliable reference(s)
Response: Fashion Keyword Annotation Guidelines
Evaluate each keyword against its assigned decade. For Columns C, D, and E, type Yes or No.
Column Guide
is_unambiguous (Column C)
Does the term clearly refer to clothing/fashion without major non-fashion meanings?
Yes: Unmistakably clothing/accessories (tea gown, hobble skirt, oxford shoe).
No: Ambiguous with food, tools, transportation, or raw textiles (crepe, train, fan, muff, canvas).
is_period_accurate (Column D)
Was this garment actually worn during this specific decade?
Yes: Documented wear during the period.
No: Anachronism—invented decades later or long obsolete (bikini in 1910; bustle in 1950).
is_prominent_trend (Column E)
Was it a culturally notable fashion trend or signature silhouette?
Yes: Notable style trend or period marker (cloche hat in the 1920s; power suit in the 1980s).
No: Unchanging generic basic (plain socks, apron) or too obscure to be a trend.
annotator_notes (Column F)
Leave blank if all answers are Yes. If any answer is No, write a brief reason (e.g., "Food/fabric ambiguity", "1950s trend, not 1910s").
Quick Examples

Decade
Keyword
is_unambiguous
is_period_accurate
is_prominent_trend
annotator_notes
1920–1929
cloche hat
Yes
Yes
Yes


1900–1909
crepe
No
Yes
Yes
Ambiguous with food and paper
1910–1919
slingback shoe
Yes
No
No
Emerged late 1930s
1980–1989
plain socks
Yes
Yes
No
Static basic, not a fashion trend

Recommended Reference Sources
If you are uncertain about a term's date of introduction, historical definition, or prominence, consult these standard academic references:
1. Digital Museum Collections & Archives (Fastest Lookup)
The Metropolitan Museum of Art – Costume Institute Collection: metmuseum.org/art/collection/search
Search garment terms to see dated, museum-accessioned historical garments.
Victoria and Albert Museum (V&A) Fashion Collection: collections.vam.ac.uk
Excellent for British and European primary terminology from 1900 to the present.
The Museum at FIT (Fashion Institute of Technology): fashionmuseum.fitnyc.edu
Strong archive for mid- to late-20th-century designer trends and ready-to-wear silhouettes.
2. Authoritative Lexicons & Dictionaries
Cumming, V., Cunnington, C. W., & Cunnington, P. E. The Dictionary of Fashion History. Bloomsbury Academic.
The academic standard for definitive historical garment terminology and dates of first appearance.
Tortora, P. G., & Marcketti, S. B. Survey of Historic Costume. Fairchild Books / Bloomsbury.
Standard university reference organized by decade-specific fashion silhouettes.
Oxford English Dictionary (OED Online): oed.com
Use to check the earliest recorded printed citation date and ensure the word is not primarily polysemous.
Submission Checklist
Complete all rows independently without discussing with other reviewers.
Save your finished file as validation_annotator_[YourName].xlsx.

- **What I Got and Did With It**: I used Gemini to go through this week's notebook and to help me create my reproducible keyword generation script. It was useful especially because I am not familiar with KPIs. 
- **Risks or Misuses You Noticed**: I kept getting errors not because the code was bad but because extracting GenAI output through an API is a challenging task, and most models are not free. So, it was more about tweaking the code to find the right open-weight model to extract the output from. Which is why I switched from the llama model to qwen. 

### AI–Reproducibility Connection

The use of GenAI significantly improved the reproducibility of my work this week because it helped me create a neat pipeline to generate a part of my database. This pipeline can easily be adopted by any person who would like to reproduce my work. 

## 💬 4. Reflection
The course reproducibility and deployment did not have the biggest impact on my work this week because I focused more on building one part of my database. Although it was interesting to go through the terminal tutorial, I will continue using VScode for all operations because that allows for a more natural way of working. It's much easier to understand what I am doing and so I think that helps in making less mistakes. 

If someone opened my repository today, they would come across a very interesting part of my project, because it involves prompting an AI. I made sure to reduce the randomness by setting the temperature of the model to zero, ensuring consistent results each time. I do need to add a README file to explain that the user must generate their API key to run the code, otherwise I can imagine that it would take unncessary amount of time to figure out how to make it work. 
