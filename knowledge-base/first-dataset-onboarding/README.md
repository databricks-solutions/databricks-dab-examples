# First Dataset Onboarding

A Databricks App that walks a new user through a short onboarding sequence and ends with a prompt they paste into their coding agent (Claude Code, Cursor, Codex, and others). The agent follows [prompt.md](prompt.md): it signs in to Databricks and the user's cloud through the browser, finds the data, creates the first Unity Catalog table, and runs a first query.

The sequence asks one question per screen: workspace, dataset name, where the data lives, its path, and what to do next. It ends with the prompt and a Copy button, plus a link that opens Genie with "Describe the data in <table>" filled in, ready to send.

## What's in the bundle

| File | Purpose |
|---|---|
| `app.py` | FastAPI server. Serves the page, `/prompt.md`, and `/api/feedback`, which writes feedback to the app log. |
| `index.html` | The onboarding sequence. |
| `prompt.md` | The instructions the coding agent follows. |
| `resources/app.yml` | The app resource. |
| `tests/` | Tests for the server. |

## What is Open in Databricks?

Open in Databricks is a one-click deployment flow for bundles hosted in a public GitHub repo. A user clicks the button and lands in a workspace with the bundle imported and ready, with no CLI and no local setup. The platform runs `databricks bundle deploy` for them.

> No Databricks account? The button walks you through a free trial signup, then deploys into your new workspace.

## Deploy

### One-click: Open in Databricks

[![Open in Databricks](https://www.databricks.com/open-in-databricks.png)](https://login.databricks.com/signin?destination_url=%2Fopen%3Fp%3DeyJhY3Rpb24iOiJpbXBvcnRkYWIiLCJwYXlsb2FkIjp7ImdpdFVybCI6Imh0dHBzOi8vZ2l0aHViLmNvbS9kYXRhYnJpY2tzLXNvbHV0aW9ucy9kYXRhYnJpY2tzLWRhYi1leGFtcGxlcyIsInN1YmRpciI6Imtub3dsZWRnZS1iYXNlL2ZpcnN0LWRhdGFzZXQtb25ib2FyZGluZyJ9fQ%253D%253D&utm_source=github&utm_medium=readme&utm_campaign=databricks-dab-examples&utm_content=first-dataset-onboarding)

It clones this folder into your workspace, deploys the bundle and starts the app. When the deploy finishes, open the app from **Compute → Apps**. In a brand-new trial, the first deploy can fail with "Workspace ... does not exist" while the workspace finishes setting up; click **Retry** after a minute.

### CLI

```bash
databricks bundle validate
databricks bundle deploy
```

The first `bundle deploy` creates the app and starts it (`lifecycle.started: true`). Open it from **Compute → Apps**. To push code changes to an app that already exists, run `databricks bundle run first_dataset_onboarding`.

## Local development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest httpx
PROMPT_URL=inline uvicorn app:app --reload   # open http://127.0.0.1:8000
pytest tests
```

## How the prompt reaches the agent

Copy prompt copies a short prompt that points at `prompt_url`. By default that's the raw GitHub URL of [prompt.md](prompt.md) at a fixed commit, which any agent can read without signing in. Because the commit is fixed, a deployed app's instructions don't change when `main` does. When you change `prompt.md`, point `prompt_url` in `databricks.yml` at the new commit. To host the instructions elsewhere, deploy with `--var prompt_url=<url>`. Set it to `inline` and the app copies the full instructions bundled with it instead.

## What the instructions cover

For Amazon S3 and Google Cloud Storage, the first table is an external table that reads the bucket live, so new files show up without reloading. For Azure Data Lake Storage, the agent copies the file into a volume, and the table is a copy.

| Cloud | First table | How it was tested |
|---|---|---|
| Amazon S3 | Live external table | A fresh Claude Code session given only the app's prompt created the IAM role, storage credential, external location and external table, and a file added later showed up in the next query. |
| Google Cloud Storage | Live external table | The same steps, run directly against a test bucket. |
| Azure Data Lake Storage | Copy in a volume | The app's prompt, pasted into Claude Code. A live connection isn't covered yet. |

Some AWS accounts can't be connected live because their organization doesn't let outside accounts assume roles in them; AWS "New Project" sandbox accounts are one example. Databricks' credential check then reports that the direct `STS:AssumeRole` check failed. The agent says so and copies the file into a volume instead.

## Notes

- The logo is a stand-in sparkle. Swap the `LOGO` SVG in `index.html` for your own.
- Add `?workspace=<workspace-url>` to the app URL to set the workspace the sequence suggests. Add `?reset=1` to start over.

## Disclaimer

Please note the code in this project is provided for your exploration only, and are not formally supported by Databricks with Service Level Agreements (SLAs). They are provided AS-IS and we do not make any guarantees of any kind. Please do not submit a support ticket relating to any issues arising from the use of these projects. The source in this project is provided subject to the Databricks License. All included or referenced third party libraries are subject to the licenses set forth below.

Any issues discovered through the use of this project should be filed as GitHub Issues on the Repo. They will be reviewed as time permits, but there are no formal SLAs for support.
