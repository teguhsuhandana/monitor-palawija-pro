"""Chili Monitor Pro - backend (FastAPI).
Jalankan lokal: uvicorn main:app --reload
"""
import json
import threading
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE = Path(__file__).parent
DATA_FILE = BASE / "data.json"
TZ = ZoneInfo("Asia/Jakarta")
MAX_LOGS = 200
LOCK = threading.Lock()

app = FastAPI(title="Chili Monitor Pro")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")


def today() -> date:
    """Tanggal hari ini menurut WIB. Dipisah agar mudah diuji (backtest)."""
    return datetime.now(TZ).date()


def default_data():
    return {
        "plant": {"name": "Cabai Rawit Merah", "planted": "2026-11-23", "healthy": 24, "total": 25},
        "schedules": [
            {"id": 1, "name": "Tabur / Kocor NPK 16-16-16", "note": "Melingkar di sekitar perakaran pagi hari", "every_days": 7, "last": "2026-12-28"},
            {"id": 2, "name": "Semprot Gandasil B & Mikro", "note": "Semprot bawah daun agar bunga kuat dan tidak rontok", "every_days": 3, "last": "2026-12-20"},
        ],
        "logs": [],
    }


def load():
    with LOCK:
        if DATA_FILE.exists():
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        d = default_data()
        _write(d)
        return d


def save(d):
    with LOCK:
        _write(d)


def _write(d):
    tmp = DATA_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(DATA_FILE)  # penulisan atomik: file tidak rusak jika mati di tengah


class NewSchedule(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    note: str = Field(default="", max_length=160)
    every_days: int = Field(default=7, ge=1, le=365)


class NewLog(BaseModel):
    text: str = Field(min_length=1, max_length=500)


@app.get("/")
def home():
    return FileResponse(BASE / "static" / "index.html")


@app.get("/favicon.ico")
def favicon():
    return RedirectResponse("/static/icon.svg")


@app.get("/api/dashboard")
def dashboard():
    d = load()
    t = today()
    planted = date.fromisoformat(d["plant"]["planted"])
    schedules = []
    for s in d["schedules"]:
        next_due = date.fromisoformat(s["last"]) + timedelta(days=s["every_days"])
        left = (next_due - t).days
        schedules.append({**s, "next_due": next_due.isoformat(), "days_left": left, "overdue": left < 0})
    return {
        "age_hst": (t - planted).days,
        "plant": d["plant"],
        "schedules": schedules,
        "due_count": sum(1 for s in schedules if s["days_left"] <= 0),
        "logs": d["logs"][-20:][::-1],
        "today": t.isoformat(),
    }


@app.post("/api/schedules/{sid}/done")
def mark_done(sid: int):
    d = load()
    for s in d["schedules"]:
        if s["id"] == sid:
            s["last"] = today().isoformat()
            save(d)
            return {"ok": True}
    raise HTTPException(404, "Jadwal tidak ditemukan")


@app.post("/api/schedules")
def add_schedule(body: NewSchedule):
    d = load()
    new_id = max([s["id"] for s in d["schedules"]] + [0]) + 1
    d["schedules"].append({"id": new_id, "name": body.name.strip(), "note": body.note.strip(),
                           "every_days": body.every_days, "last": today().isoformat()})
    save(d)
    return {"ok": True, "id": new_id}


@app.delete("/api/schedules/{sid}")
def delete_schedule(sid: int):
    d = load()
    before = len(d["schedules"])
    d["schedules"] = [s for s in d["schedules"] if s["id"] != sid]
    if len(d["schedules"]) == before:
        raise HTTPException(404, "Jadwal tidak ditemukan")
    save(d)
    return {"ok": True}


@app.post("/api/logs")
def add_log(body: NewLog):
    d = load()
    d["logs"].append({"date": today().isoformat(), "text": body.text.strip()})
    d["logs"] = d["logs"][-MAX_LOGS:]
    save(d)
    return {"ok": True}
