# Day 11: Publish on GitHub Pages

What I built: ...

What it printed: ...

What I learned: ...

![output](output_day11.png)

> How: open Day 11 in your ByteClass classroom and do its 5 steps, all in the browser. Fill the 3 lines above. Upload your screenshot as output_day11.png (that exact name) so the picture line shows it.

---
<details><summary>Only if you use a laptop with Git (not needed in the browser)</summary>

## Learn
- Build and audit on every push
- Deploy with GitHub Actions
- Your own address

## Steps
1. Open your repo folder. Laptop: open Git Bash (Windows) or Terminal (Mac / Linux) and run `cd cbc-internship-data-eng-ai-l9` then `git pull`. Colab: in a cell run `!git clone https://github.com/<your-username>/cbc-internship-data-eng-ai-l9.git` (first time only), then `%cd cbc-internship-data-eng-ai-l9` and `!git pull`; in Colab put `!` before every command below.
2. Make the folder: `mkdir -p day-11` (it is fine if it is already there).
3. Make the file `day-11/pages.py`: in VS Code press File > New File, paste the whole Script above, press Ctrl + S (Mac: Cmd + S) and save it as `day-11/pages.py`. Colab: start a new cell with the line `%%writefile day-11/pages.py`, paste the script under it and run the cell.
4. Run it from the repo folder: `python day-11/pages.py`. Colab: `!python day-11/pages.py`.
5. Read what it prints. No red error? Good. Take a screenshot of the output (Windows: Win + Shift + S, Mac: Cmd + Shift + 4) and save it as `output_day11.png`.
6. Open your Level 9 repo in Colab or VS Code and pull the latest files (`git pull`).
7. Open GitHub > Settings > Pages and set Source: GitHub Actions.
8. Finish `day-11/README.md`: 3 short lines (what you built, what it printed, one thing you learned) plus your answers to the steps above. Save the screenshot in the same folder as `output_day11.png` and add the line `![output](output_day11.png)`.
9. Save it on GitHub: `git add .` then `git commit -m "Day 11: Publish on GitHub Pages"` then `git push`. (No Git on this computer? On your repo page press Add file > Upload files, drop the files into the right folder and press Commit changes.)
10. Open https://github.com/<your-username>/cbc-internship-data-eng-ai-l9/tree/main/day-11 and check your files are there. Copy that address, paste it in the Day 11 box below and press Send. Day 12 opens at once.
11. Stuck? `ModuleNotFoundError` = run `pip install -r requirements.txt`. `python: command not found` = use `python3`. `No such file or directory` / `FileNotFoundError` = you are not in the repo folder: run `cd cbc-internship-data-eng-ai-l9` first. Still stuck: ask in the class Q&A with a screenshot.

## Task
Write .github/workflows/pages.yml and turn on GitHub Pages.

## Run
```
python day-11/pages.py
```

Put your work in this folder, push, and send the folder link in ByteClass.

</details>
