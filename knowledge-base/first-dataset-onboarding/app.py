import json
import os
import pathlib

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse

BASE = pathlib.Path(__file__).parent
INDEX = (BASE / "index.html").read_text()
PROMPT = (BASE / "prompt.md").read_text()

MAX_FEEDBACK_BYTES = 16 * 1024
# Answers safe to log with feedback. Organization and invite emails are personal data.
LOGGED_ANSWERS = ("use", "agent", "claude", "source", "goals", "nodata")

app = FastAPI()


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    return response


def workspace_host() -> str:
    host = os.environ.get("DATABRICKS_HOST", "")
    if host and not host.startswith("http"):
        host = "https://" + host
    return host.rstrip("/")


def public_prompt_url() -> str:
    """The public prompt.md URL, or "" to copy the full instructions ("inline")."""
    url = os.environ.get("PROMPT_URL", "").strip()
    return "" if url in ("", "inline") else url


@app.api_route("/", methods=["GET", "HEAD"], response_class=HTMLResponse)
def index(request: Request) -> str:
    cfg = {
        "email": request.headers.get("x-forwarded-email") or "you@company.com",
        "workspace": workspace_host(),
        "promptUrl": public_prompt_url(),
    }
    return INDEX.replace("__CFG__", json.dumps(cfg).replace("</", "<\\/"))


@app.api_route("/prompt.md", methods=["GET", "HEAD"])
def prompt() -> PlainTextResponse:
    return PlainTextResponse(PROMPT, media_type="text/markdown; charset=utf-8")


@app.post("/api/feedback")
async def feedback(request: Request):
    if int(request.headers.get("content-length") or 0) > MAX_FEEDBACK_BYTES:
        return JSONResponse({"ok": False, "error": "Feedback is too long."}, status_code=413)
    body = await request.body()
    if len(body) > MAX_FEEDBACK_BYTES:
        return JSONResponse({"ok": False, "error": "Feedback is too long."}, status_code=413)
    try:
        data = json.loads(body)
    except ValueError:
        return JSONResponse({"ok": False, "error": "Send feedback as JSON."}, status_code=400)
    if not isinstance(data, dict):
        return JSONResponse({"ok": False, "error": "Send feedback as a JSON object."}, status_code=400)
    answers = data.get("answers") if isinstance(data.get("answers"), dict) else {}
    record = {
        "text": str(data.get("text", ""))[:4000],
        "answers": {key: answers[key] for key in LOGGED_ANSWERS if key in answers},
    }
    print("FEEDBACK " + json.dumps(record), flush=True)
    return {"ok": True}
