# 📅 Week 1: Git & project scaffold

## 🛠️ 1. What I Built

- **Summary**: This week I worked through notebook 1, mostly during practical 1. 
- **Key Tools Used**: GitLab
- **Artifact Location**: https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/5e50754aba414881bec62a4f4211542cca1f34c7/README2.md
- **How to Run**:
  - [ ] Installation steps (if needed)
  - [stage, commit, push] Run command(s)
  - [visible on GitLab] Expected output

## 🔍 2. My Exploration

- **What I Investigated Further**:  I finished exploring Git on my own by looking at the buddy feature and editing the README2.md file. 
- **Where to look** the README2.md file.

## 🤖 3. Use of GenAI
- **What I Asked It To Do**:
Opening Repo In VS Code
=======================

You:
what does this mean:Open your repo in VS Code.


ChatGPT:
It means:
Open your project/repository folder in Visual Studio Code (VS Code).
If you have a GitHub repository, for example:

Download/clone the repo to your computer.
Open VS Code.
Go to File → Open Folder…
Select the folder containing your repo.
You should then see your project files in the left sidebar.

Alternatively, if you're already in the repo folder in your terminal, you can run:
code .

The . means “open the current folder.”
So when someone says “Open your repo in VS Code,” they basically mean “open the folder containing your project/Git repository in VS Code so you can work on the files.”


You:
i get this but i have multiple readme files and im scared to edit the wrong one, does it mean to create a new one:Open your repo in VS Code.Edit README.md → add:


ChatGPT:
No — it does not mean you should create a new one.
It means you should edit the existing README.md file in the repository.
If you have multiple README files, the important thing is which folder they're located in. Usually:

your-repo/README.md ← probably this one
your-repo/some-folder/README.md ← likely documentation specifically for that subfolder
your-repo/another-folder/README.md ← another component's README

How to make sure you're editing the right one
In VS Code, look at the Explorer (left sidebar). Find the README that is directly inside the main/root folder of your repo.
It should look roughly like:
MY-REPO/
├── README.md        ← edit this one
├── src/
├── data/
├── notebooks/
└── ...

If you're unsure, don't edit anything yet. Send me a screenshot of your VS Code file explorer (the left sidebar), and I can tell you exactly which README.md they mean.


You:
i cant find "sync changes":Open Source Control (left sidebar).Stage the file (+).Commit message:Add fun fact section to README​Click Sync Changes (arrows in bottom-left).VS Code will ask to publish the branch, click Yes.


ChatGPT:
That's okay! “Sync Changes” may not appear depending on how your Git/GitHub setup is configured. Don't click around randomly yet.
In VS Code, look at the bottom-left corner. You may see something like:

main or another branch name
↑ / ↓ arrows
“Publish Branch”
“Sync Changes”

If you see “Publish Branch”
That's actually what the instructions are referring to in your case. Click Publish Branch, then choose GitHub if it asks where to publish.
If you don't see either
Open Source Control again (the branching icon on the left) and check after you've committed the change.
The sequence should be:
1. Edit README → save↓2. Source Control → click + next to README.md↓3. Enter: Add fun fact section to README↓4. Click Commit (✓)↓5. Then look at the bottom-left → “Publish Branch” or “Sync Changes”
If you want, send me a screenshot of your VS Code window, especially the bottom-left and Source Control panel, and I'll tell you exactly what to click.


You:
cant fin 2nd:Go to your repo on GitLab.You’ll see a banner: “You pushed to fun-fact”.Click on “Create merge request,” describe your change, and create a pull request.


ChatGPT:
Ah, that instruction is mixing GitHub terminology with GitLab terminology.
If you're using GitLab, you won't necessarily see “Create pull request.” GitLab calls it a Merge Request (MR).
After you successfully push your fun-fact branch:

Go to your repository on GitLab in your browser.
You should see a notification/banner saying something like “fun-fact was pushed” or “Create merge request.”
Click Create merge request.
Check that the branches are something like:
Source: fun-fact
Target: main


Add a title, e.g.:Add fun fact section to README
Add a short description if required.
Click Create merge request.

If you DON'T see the banner
That's totally fine. In GitLab, go to:
Your repo → Code → Merge requests → New merge request
Then select:
Source branch: fun-factTarget branch: main
and create it.
Important: Don't create a new branch again if you already created fun-fact. You want to create the merge request from the existing fun-fact branch into main.


You:
how:git checkout -b feature/add-cliEach buddy edits a different line in README.md.Open a PR, request review, approve & merge.Celebrate first PR badge.


ChatGPT:
This is basically asking you to create a new Git branch, make a small change to the README, and then merge it through a Pull/Merge Request.
Since you're using GitLab, here's exactly what to do.
1. Open your repo in VS Code
Open the terminal in VS Code:
Terminal → New Terminal
Make sure you're inside your repository folder.
2. Create the branch
Run:
git checkout -b feature/add-cli

This creates a new branch called feature/add-cli and switches you onto it.
You can check with:
git branch

You should see:
* feature/add-cli
  main

The * shows the branch you're currently on.
3. Edit your assigned line in README.md
Your instructions say:

Each buddy edits a different line in README.md.

So don't create another README. Open the existing root README.md and change only the line you've been assigned.
Save it.
4. Commit your change
In the VS Code terminal:
git add README.md
git commit -m "Add CLI feature"

5. Push the branch to GitLab
Run:
git push -u origin feature/add-cli

Now your branch should appear on GitLab.
6. Create the Merge Request
Go to your repository on GitLab.
You should hopefully get a banner saying something like:

feature/add-cli was pushed

Click Create merge request.
If you don't see the banner:
GitLab repo → Merge requests → New merge request
Select:
Source: feature/add-cliTarget: main
Then click Create merge request.
7. Request your buddy to review it
In the Merge Request, add your buddy as a reviewer (or assignee, depending on what your course instructions require).
They review your change and approve it.
8. Merge it
Once approved, click Merge.
🎉 That's your first proper GitLab Merge Request!
One important thing: Since your earlier instructions mentioned fun-fact, don't confuse that branch with this one. feature/add-cli is a new branch specifically for this exercise, so you're supposed to create it with the command above.


You:
after step 6 i clicked approved


ChatGPT:
Yes, that's fine! 😊 If you clicked “Approve” on the Merge Request, you've completed the review/approval part.
But there is one more step:
Now click Merge
On the Merge Request page, look for a button like “Merge” / “Merge merge request.”
The intended flow is:
Create Merge Request → Review → Approve → Merge
So if you approved it yourself, you may still need to merge the request.
After merging, GitLab should show that the MR was successfully merged, and the feature/add-cli branch may be marked for deletion.
If you send me a screenshot of the page you're currently on, I can tell you exactly what to click next.


You:
but i didnt do what this wanted or yes?:Buddy “feature branch”git checkout -b feature/add-cliEach buddy edits a different line in README.md.Open a PR, request review, approve & merge.Celebrate first PR badge.


ChatGPT:
Not necessarily. If you only clicked Approve, you did the review part, but you need to check whether you actually did the whole exercise.
The instructions wanted all of these steps:

✅ Create a branch called feature/add-cli
git checkout -b feature/add-cli


✅ Edit a different line in README.md from your buddy.

✅ Commit the change.

✅ Push feature/add-cli to GitLab.

✅ Open a Merge Request from feature/add-cli → main.

✅ Request a buddy to review it.

✅ Approve the Merge Request.

⬜ Merge the Merge Request.


The key question
If you didn't run:
git checkout -b feature/add-cli

and didn't make a README change on that branch, then no, you haven't completed what the instruction wanted.
But don't worry — you can still do it. ❤️
If you tell me what you did immediately before clicking “Approve” (or send me a screenshot of the GitLab Merge Request), I can tell you whether you've already done some of these steps and what you need to do next.


You:
how do i link something in vscode?:Link to the file(s), commit(s) or folders  in your GitLab repo. An artifact is anything you made: code, tests, docs,  a diagram, a data card.


ChatGPT:
If they say “Link to the file(s), commit(s) or folders in your GitLab repo”, they usually mean you need to provide the GitLab web URL to the thing you made. You don't actually “link” it inside VS Code.
If you need to link a file

Make sure the file is committed and pushed to GitLab.
Open your repository on GitLab in your browser.
Navigate to the file.
Copy the URL from the browser.

For example, if you made README.md, the link might look like:
https://gitlab.com/your-username/your-repo/-/blob/main/README.md

You would paste that link wherever your assignment asks for the artifact.
If they specifically want a commit
Go to:
GitLab → Your project → Code → Commits
Find your commit and copy its URL.
It will look something like:
https://gitlab.com/your-username/your-repo/-/commit/abc123...

If they want a folder
Go to the folder in GitLab and copy the browser URL.

Important: If the instructions say “Link to the file(s), commit(s) or folders in your GitLab repo,” they probably want the GitLab links, not VS Code links.
If you show me the full assignment/instructions where this sentence appears, I can tell you exactly what you should link.
- **What I Got and Did With It**: Primary questions were on where to find certain buttons so followed instructions. Given the simplicity of the questions all instructions were correct as I was able to navigate Git.  
- **Risks or Misuses You Noticed**: No. 


## 💬 4. Reflection
This week I got a better understanding of how Git can be used to organize your work for other people to understand it but also to keep track of it yourself. This is a foundational week as Git is the primary tool to allow for reproducibility and deployment. The most confusing part was creating the private and public key and connecting that to GitLab. But what I found most intersting is how my local VScode connects to GitLab, especially the "to-do" list part. However, I did not add any meaningful changes since most of it was just me exploring and trying to understand it. 