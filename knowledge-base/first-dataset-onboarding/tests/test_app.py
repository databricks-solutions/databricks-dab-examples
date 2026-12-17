import pathlib
import sys

from fastapi.testclient import TestClient

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import app as server  # noqa: E402

client = TestClient(server.app)


def test_page_escapes_the_signed_in_email():
    r = client.get("/", headers={"x-forwarded-email": "</script><script>alert(1)</script>"})
    assert r.status_code == 200
    cfg = r.text.split("window.CFG = ", 1)[1].split(";</script>", 1)[0]
    assert "</script>" not in cfg
    assert "<\\/script>" in cfg


def test_head_works_for_health_checks():
    assert client.head("/").status_code == 200


def test_prompt_md_is_served_as_markdown():
    r = client.get("/prompt.md")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/markdown")


def test_security_headers():
    r = client.get("/")
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["referrer-policy"] == "same-origin"


def test_feedback_rejects_bad_input():
    json_header = {"content-type": "application/json"}
    assert client.post("/api/feedback", content=b"not json", headers=json_header).status_code == 400
    assert client.post("/api/feedback", json=[1]).status_code == 400
    too_long = b'{"text": "' + b"a" * (17 * 1024) + b'"}'
    assert client.post("/api/feedback", content=too_long, headers=json_header).status_code == 413


def test_feedback_log_drops_personal_answers(capsys):
    answers = {"org": "me@example.com", "invite": "a@example.com", "agent": "Claude"}
    r = client.post("/api/feedback", json={"text": "stopped at step 4", "answers": answers})
    assert r.json() == {"ok": True}
    logged = capsys.readouterr().out
    assert "me@example.com" not in logged and "a@example.com" not in logged
    assert "Claude" in logged


def test_inline_prompt_url(monkeypatch):
    monkeypatch.setenv("PROMPT_URL", "inline")
    assert server.public_prompt_url() == ""
    monkeypatch.setenv("PROMPT_URL", "https://example.com/prompt.md")
    assert server.public_prompt_url() == "https://example.com/prompt.md"
