# dataExtractorPro

Small project that extracts text from documents using Amazon Textract and post-processes it with an LLM. This repository includes a tiny Gradio launcher (`gradio_app.py`) that runs `main.py` on a filename you provide and displays the final result in the UI while printing logs to the terminal.

Files of interest
- `main.py` — core processing pipeline. Use `python main.py <filename>` to run from the command line.
- `gradio_app.py` — Gradio UI. Enter a filename and press Submit; the app prints logs to the terminal and returns the final output in the textbox.
- `textract_client.py` — helper functions used by `main.py` to interact with Textract.
- `myenv/` — optional local virtual environment (ignored by git via `.gitignore`).

Quick start (macOS / zsh)

1. (Optional) Activate the included virtualenv:

```bash
source myenv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the Gradio UI:

```bash
python gradio_app.py
```

4. Open the URL printed by Gradio in your browser. Enter the filename (e.g., `form3.pdf`) and press Submit.

Behavior and logging
- The Gradio app launches `main.py` as a subprocess with unbuffered output so log lines printed by `main.py` are emitted immediately. Those lines are printed to the terminal where you launched `gradio_app.py` so you can watch progress live.
- The Gradio textbox shows only the final output (JSON) returned by `main.py` when processing completes.
- If you prefer to see logs inside the browser UI instead, we can change the app to stream into the page instead of the terminal.

AWS credentials and security
- `main.py` calls AWS Textract. Provide credentials by one of the standard methods (environment variables, `~/.aws/credentials`, or an EC2/Container IAM role). Do NOT commit credentials to the repo; `.gitignore` already excludes common credential files and `myenv`.

Troubleshooting
- If `gradio` isn't installed, install from `requirements.txt`.
- If you see errors related to AWS access, confirm your credentials and region.

Extending the UI
- Add a file upload component to `gradio_app.py` to accept local files and (optionally) upload them to S3 before running.
- Add options to pass additional command-line arguments to `main.py` (e.g., flags).
# Gradio launcher for main.py

This small script launches a Gradio UI that accepts a filename (relative to the project root) and runs `main.py` with that filename as an argument. The combined stdout/stderr from running `main.py` is shown in the UI.

Files:

- `gradio_app.py` - the Gradio UI launcher. Run it with your project's Python (recommended via the included `myenv`).
- `requirements.txt` - lists `gradio`.

Quick start (macOS, zsh):

1. Activate the virtualenv (if you want to use `myenv`):

```bash
source myenv/bin/activate
```

2. Install requirements:

```bash
pip install -r requirements.txt
```

3. Run the Gradio app:

```bash
python gradio_app.py
```

Then open the local URL printed by Gradio in your browser, enter a filename, and press Submit.

Notes:

- `gradio_app.py` uses the same Python executable that runs the script to execute `main.py` so your activated virtualenv is respected.
- If your `main.py` expects different command-line arguments, you can adapt `gradio_app.py` accordingly.
