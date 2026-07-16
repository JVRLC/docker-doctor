"""Docker Doctor REST API."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from doctor import __version__
from doctor.analyzer import analyze
from doctor.database import get_database
from doctor.report import build_report, run_doctor
from doctor.search import search
from doctor.utils import DATA_DIR

app = FastAPI(title="Docker Doctor", version=__version__)

WEB_INDEX = DATA_DIR.parent / "web" / "templates" / "index.html"


class AnalyzeRequest(BaseModel):
    log: str


@app.get("/")
def index() -> FileResponse:
    """Serve the web interface if present."""
    if WEB_INDEX.exists():
        return FileResponse(WEB_INDEX)
    raise HTTPException(404, "web interface not found")


@app.get("/errors")
def list_errors(category: str | None = None) -> list[dict]:
    db = get_database()
    entries = db.by_category(category) if category else db.entries
    return [e.__dict__ for e in entries]


@app.get("/errors/{code}")
def get_error(code: str) -> dict:
    entry = get_database().get(code)
    if not entry:
        raise HTTPException(404, f"no entry for '{code}'")
    return entry.__dict__


@app.get("/search")
def search_errors(q: str, limit: int = 10) -> list[dict]:
    return [
        {"score": round(score, 1), **entry.__dict__}
        for entry, score in search(q, limit=limit)
    ]


@app.post("/analyze")
def analyze_log(req: AnalyzeRequest) -> list[dict]:
    return [
        {
            "code": d.entry.code,
            "title": d.entry.title,
            "category": d.entry.category,
            "confidence": round(d.confidence, 2),
            "matched_on": d.matched_on,
            "commands": d.entry.commands,
            "solutions": d.entry.solutions,
        }
        for d in analyze(req.log)
    ]


@app.get("/doctor")
def doctor() -> list[dict]:
    return [f.__dict__ for f in run_doctor()]


@app.get("/report")
def report() -> dict:
    return build_report()