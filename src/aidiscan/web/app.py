"""FastAPI application: landing page, scan API and email lead capture."""

from __future__ import annotations

import csv
import os
import re
from datetime import datetime, timezone
from importlib import resources
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field

from ..benchmark import BenchmarkStore
from ..copy import translate_report
from ..fetcher import Fetcher
from ..service import ScanError, scan_store

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

app = FastAPI(
    title="AI Discoverability Scanner",
    description="Free audit of how discoverable a store is to AI answer engines.",
)


class ScanRequest(BaseModel):
    url: str = Field(min_length=4, max_length=500)
    vertical: str = Field(default="general", max_length=40)


class LeadRequest(BaseModel):
    email: str = Field(max_length=200)
    url: str = Field(default="", max_length=500)
    score: float | None = None
    vertical: str = Field(default="general", max_length=40)


def _leads_path() -> Path:
    return Path(os.getenv("AIDISCAN_LEADS_FILE", "leads.csv"))


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    html = (
        resources.files("aidiscan.web")
        .joinpath("index.html")
        .read_text(encoding="utf-8")
    )
    return HTMLResponse(html)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/scan")
def run_scan_api(request: ScanRequest) -> JSONResponse:
    vertical = request.vertical.strip() or "general"
    try:
        with Fetcher() as fetcher:
            report = scan_store(
                fetcher, request.url, vertical=vertical, use_llm=False
            )
        report.benchmark = BenchmarkStore().compare(report)
        return JSONResponse(translate_report(report))
    except ScanError as exc:
        return JSONResponse(
            status_code=400, content={"error": str(exc)}
        )


@app.post("/api/lead")
def capture_lead(request: LeadRequest) -> JSONResponse:
    email = request.email.strip().lower()
    if not EMAIL_RE.match(email):
        return JSONResponse(
            status_code=400, content={"error": "Please enter a valid email address."}
        )

    path = _leads_path()
    is_new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if is_new:
            writer.writerow(
                ["timestamp_utc", "email", "store_url", "score", "vertical"]
            )
        writer.writerow(
            [
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
                email,
                request.url,
                request.score if request.score is not None else "",
                request.vertical,
            ]
        )
    return JSONResponse({"ok": True})
