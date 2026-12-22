# Running the project on Windows

Use **Command Prompt** unless you prefer PowerShell. Replace `<project-folder>` with the real folder path. Commands below assume `py` works, as in the provided Python installation screenshot.

## 1. Open the folder in Command Prompt

Open Start, type **Command Prompt**, press Enter. Then run:

```cmd
cd /d "<project-folder>"
```

For this project in the current workspace, the command is:

```cmd
cd /d "C:\Users\surji\.codex\.chatgpt-projects\g-p-6b2a539245088191b1ca41773aabb5da"
```

Success: the prompt begins with the project folder path. Error “The system cannot find the path”: check the spelling and quotes.

## 2. Check Python

Run:

```cmd
py --version
py -m pip --version
```

Success: Python and pip version lines appear. Your screenshot showed Python 3.15.2. If `py` is not recognized, repair/install Python from python.org and enable the Python launcher; open a new Command Prompt after installation.

## 3. Check Git

```cmd
git --version
```

Success: a version appears. If not recognized, install Git for Windows, select its command-line PATH option, then open a new Command Prompt.

## 4. Create a virtual environment

From the project folder:

```cmd
py -m venv .venv
```

Success: `.venv` appears in the folder. If creation fails, confirm write access and that `py --version` works.

## 5. Activate it

```cmd
.venv\Scripts\activate
```

Success: `(.venv)` appears at the left of the prompt. If PowerShell policy errors arise, use Command Prompt for these instructions. To leave the environment later, type `deactivate`.

## 6. Install dependencies

```cmd
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```

Success: pip reports packages installed or already satisfied. If a network or certificate error appears, check internet access or your organization's package proxy and retry.

## 7. Get an OpenAI API key

Sign in at the OpenAI API platform, create an API key in the API key settings, and copy it once into a secure place. API access and billing are separate from ChatGPT subscriptions. Check current API pricing and account limits before scanning.

## 8. Configure `.env`

In Command Prompt:

```cmd
copy .env.example .env
notepad .env
```

Replace the empty value with your key, for example `OPENAI_API_KEY=...`, save, and close Notepad. Do not share `.env` or commit it. If the app says the key is missing, check that the file is named `.env` (not `.env.txt`) in the project root.

## 9. Edit prompts

Run the app and open **Prompt explorer → Manage prompts**. Edit, add, or remove rows, then click **Save prompts**. Each prompt needs a unique ID, text, supported intent, journey stage, topic, market, brand-specific value, and optional competitor association. You can also edit `prompts.csv` in a spreadsheet editor; save it as CSV UTF-8. Duplicate IDs/text or unsupported intents are reported.

## 10. Configure competitors

Open `config.json` in Notepad or a code editor. Add or edit entries under `competitors`, with a name, aliases and domains. Update `source_mappings` when you know a cited domain's category. Keep JSON commas and quotes intact. Invalid JSON prevents the app from loading; use a JSON validator if needed.

## 11. Run demo mode

```cmd
py -m streamlit run app.py
```

In the sidebar choose **Demo fixture**. A browser should open on a local address, usually `http://localhost:8501`. A prominent synthetic-data warning is shown. Demo rows are artificial illustrations and are not current brand research. If the browser does not open, copy the local URL printed in Command Prompt.

## 12. Run a live scan

In the sidebar select **Run live scan**, choose the number of prompts and enter a run ID. Click **Start / resume scan**. One request is made per selected prompt, with retries for transient failures. Reuse the run ID to resume completed prompts. A fresh ID makes a separate run. Check your API budget first; web-search calls and model tokens are billable. No live scan is run by default.

## 13. Launch the dashboard

The command in step 11 launches the dashboard. To stop it, click the Command Prompt window and press `Ctrl+C`. If port 8501 is busy, Streamlit will print another local address; use that address.

## 14. Export reports

Open **Export**, click **Generate report files**, or use **Download results CSV**. Files are saved under `reports/demo` or `reports/live`. Share only data you have reviewed; live raw response data stays local and is excluded from Git.

## 15. Run tests

With the virtual environment active:

```cmd
py -m pytest
```

Success: pytest ends with a passed count and no failures. If pytest is not found, repeat the dependency installation in step 6.

## 16. Deactivate

```cmd
deactivate
```

Success: the `(.venv)` prefix disappears.

## 17. Prepare a GitHub upload

Check what Git sees:

```cmd
git status
```

Initialize the local repository once, then make a commit:

```cmd
git init
git add app.py scanner.py analyzer.py opportunity_engine.py source_classifier.py report_generator.py prompt_manager.py config.py config.json prompts.csv requirements.txt pyproject.toml .env.example .gitignore README.md RUNNING_THE_PROJECT.md LICENSE docs tests data\demo
git status
git commit -m "Build GEO citation intelligence portfolio app"
```

Confirm `.env`, `data/raw`, and `data/runs.sqlite3` are not staged. Create an empty public GitHub repository in your account only after reviewing it. Then replace `<your-repository-url>` below:

```cmd
git remote add origin <your-repository-url>
git branch -M main
git push -u origin main
```

GitHub may ask you to sign in through its credential manager. If authentication fails, follow GitHub's current Git for Windows authentication instructions. Never paste a token into a shared chat or commit it.
