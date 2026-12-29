"""Monitor Palawija Pro API: FastAPI + Neon PostgreSQL + Neon Auth."""
import os
import logging
from datetime import date, datetime, timedelta
from functools import lru_cache
from typing import Optional
from zoneinfo import ZoneInfo

import jwt
import psycopg
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from jwt import PyJWKClient
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

BASE = __import__("pathlib").Path(__file__).parent
TZ = ZoneInfo("Asia/Jakarta")

def local_today():
    return datetime.now(TZ).date()
DATABASE_URL = os.getenv("DATABASE_URL", "")
NEON_AUTH_URL = os.getenv("NEON_AUTH_URL", os.getenv("NEON_AUTH_BASE_URL", "")).rstrip("/")
NEON_AUTH_JWKS_URL = os.getenv("NEON_AUTH_JWKS_URL", "")
app = FastAPI(title="Monitor Palawija Pro", version="3.0.0")
logger = logging.getLogger("monitor_palawija.database")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")


def db():
    if not DATABASE_URL:
        raise HTTPException(503, "Database belum dikonfigurasi. Isi DATABASE_URL pada pengaturan server.")
    try:
        with psycopg.connect(DATABASE_URL, row_factory=dict_row, connect_timeout=8) as conn:
            yield conn
    except HTTPException:
        raise
    except Exception as exc:
        # Log the exception on the server for diagnosis; never expose connection details to the browser.
        logger.exception("Database connection failed (exception_type=%s)", type(exc).__name__)
        raise HTTPException(503, "Database sedang tidak dapat dihubungi.") from exc


@lru_cache(maxsize=1)
def jwks_client():
    if not NEON_AUTH_JWKS_URL:
        raise HTTPException(503, "Neon Auth belum dikonfigurasi pada server.")
    return PyJWKClient(NEON_AUTH_JWKS_URL, cache_keys=True)


def current_user(authorization: Optional[str] = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Silakan masuk terlebih dahulu.")
    token = authorization[7:].strip()
    try:
        key = jwks_client().get_signing_key_from_jwt(token).key
        claims = jwt.decode(token, key, algorithms=["EdDSA", "ES256", "RS256"],
                            options={"verify_aud": False, "verify_iss": False})
        uid = claims.get("sub") or claims.get("userId")
        if not uid:
            raise ValueError("Token tidak memiliki identitas pengguna.")
        return {"id": uid, "email": claims.get("email", "")}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(401, "Sesi login tidak valid atau sudah kedaluwarsa.") from exc


class PlantIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    crop_type: str = Field(default="Cabai Rawit Merah", min_length=1, max_length=80)
    planted_on: date
    location: str = Field(default="", max_length=200)
    area_m2: Optional[float] = Field(default=None, ge=0)
    total: int = Field(default=0, ge=0)
    healthy: int = Field(default=0, ge=0)
    notes: str = Field(default="", max_length=2000)


class ScheduleIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    category: str = Field(default="pemupukan", max_length=40)
    note: str = Field(default="", max_length=500)
    every_days: int = Field(default=7, ge=1, le=365)
    last_done: Optional[date] = None


class LogIn(BaseModel):
    category: str = Field(default="catatan", max_length=40)
    title: str = Field(default="Catatan kebun", min_length=1, max_length=120)
    text: str = Field(min_length=1, max_length=2000)
    log_date: Optional[date] = None


class ObservationIn(BaseModel):
    observed_on: Optional[date] = None
    healthy: int = Field(ge=0)
    total: int = Field(ge=0)
    height_cm: Optional[float] = Field(default=None, ge=0)
    flowering: bool = False
    fruiting: bool = False
    notes: str = Field(default="", max_length=2000)


def owned_plant(conn, plant_id, user_id):
    row = conn.execute("SELECT * FROM palawija_plants WHERE id=%s AND owner_id=%s", (plant_id, user_id)).fetchone()
    if not row:
        raise HTTPException(404, "Kebun tidak ditemukan.")
    return row


@app.get("/")
def home():
    return FileResponse(BASE / "static" / "index.html")


@app.get("/favicon.ico")
def favicon():
    return RedirectResponse("/static/icon.svg")


@app.get("/api/health")
def health():
    return {"ok": True, "service": "Monitor Palawija Pro"}


@app.get("/api/config")
def public_config():
    return {"auth_url": NEON_AUTH_URL, "app_name": "Monitor Palawija Pro"}


@app.get("/api/me")
def me(user=Depends(current_user)):
    return user


@app.get("/api/dashboard")
def dashboard(user=Depends(current_user), conn=Depends(db)):
    plants = conn.execute(
        "SELECT p.* FROM palawija_plants p WHERE owner_id=%s ORDER BY created_at DESC",
        (user["id"],)).fetchall()
    result = []
    today = local_today()
    for p in plants:
        p["age_hst"] = (today - p["planted_on"]).days
        schedules = conn.execute("SELECT * FROM palawija_schedules WHERE plant_id=%s AND owner_id=%s ORDER BY name",
                                 (p["id"], user["id"])).fetchall()
        for s in schedules:
            due = s["last_done"] + timedelta(days=s["every_days"])
            s["next_due"] = due.isoformat()
            s["days_left"] = (due - today).days
            s["overdue"] = s["days_left"] < 0
            s["last_done"] = s["last_done"].isoformat()
        logs = conn.execute("SELECT * FROM palawija_logs WHERE plant_id=%s AND owner_id=%s ORDER BY log_date DESC, created_at DESC LIMIT 30",
                            (p["id"], user["id"])).fetchall()
        observations = conn.execute("SELECT * FROM palawija_observations WHERE plant_id=%s AND owner_id=%s ORDER BY observed_on DESC, created_at DESC LIMIT 12",
                                     (p["id"], user["id"])).fetchall()
        for item in logs:
            item["log_date"] = item["log_date"].isoformat()
        for item in observations:
            item["observed_on"] = item["observed_on"].isoformat()
        p["planted_on"] = p["planted_on"].isoformat()
        p["schedules"] = schedules
        p["logs"] = logs
        p["observations"] = observations
        p["due_count"] = sum(1 for s in schedules if s["days_left"] <= 0)
        result.append(p)
    return {"plants": result, "today": today.isoformat(), "user": user}


@app.post("/api/plants")
def create_plant(body: PlantIn, user=Depends(current_user), conn=Depends(db)):
    if body.healthy > body.total:
        raise HTTPException(422, "Jumlah tanaman sehat tidak boleh melebihi jumlah tanaman.")
    row = conn.execute(
        """INSERT INTO palawija_plants(owner_id,name,crop_type,planted_on,location,area_m2,healthy,total,notes)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *""",
        (user["id"], body.name.strip(), body.crop_type.strip(), body.planted_on, body.location.strip(),
         body.area_m2, body.healthy, body.total, body.notes.strip())).fetchone()
    return {"ok": True, "plant": row}


@app.patch("/api/plants/{plant_id}")
def update_plant(plant_id: str, body: PlantIn, user=Depends(current_user), conn=Depends(db)):
    owned_plant(conn, plant_id, user["id"])
    if body.healthy > body.total:
        raise HTTPException(422, "Jumlah tanaman sehat tidak boleh melebihi jumlah tanaman.")
    row = conn.execute(
        """UPDATE palawija_plants SET name=%s,crop_type=%s,planted_on=%s,location=%s,area_m2=%s,
           healthy=%s,total=%s,notes=%s,updated_at=now() WHERE id=%s AND owner_id=%s RETURNING *""",
        (body.name.strip(), body.crop_type.strip(), body.planted_on, body.location.strip(), body.area_m2,
         body.healthy, body.total, body.notes.strip(), plant_id, user["id"])).fetchone()
    return {"ok": True, "plant": row}


@app.delete("/api/plants/{plant_id}")
def delete_plant(plant_id: str, user=Depends(current_user), conn=Depends(db)):
    owned_plant(conn, plant_id, user["id"])
    conn.execute("DELETE FROM palawija_plants WHERE id=%s AND owner_id=%s", (plant_id, user["id"]))
    return {"ok": True}


@app.post("/api/plants/{plant_id}/schedules")
def add_schedule(plant_id: str, body: ScheduleIn, user=Depends(current_user), conn=Depends(db)):
    owned_plant(conn, plant_id, user["id"])
    row = conn.execute(
        """INSERT INTO palawija_schedules(plant_id,owner_id,name,category,note,every_days,last_done)
           VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING *""",
        (plant_id, user["id"], body.name.strip(), body.category, body.note.strip(), body.every_days,
         body.last_done or local_today())).fetchone()
    return {"ok": True, "schedule": row}


@app.post("/api/schedules/{schedule_id}/done")
def mark_schedule_done(schedule_id: str, user=Depends(current_user), conn=Depends(db)):
    row = conn.execute(
        "UPDATE palawija_schedules SET last_done=%s WHERE id=%s AND owner_id=%s RETURNING id",
        (local_today(), schedule_id, user["id"])).fetchone()
    if not row:
        raise HTTPException(404, "Jadwal tidak ditemukan.")
    return {"ok": True}


@app.delete("/api/schedules/{schedule_id}")
def delete_schedule(schedule_id: str, user=Depends(current_user), conn=Depends(db)):
    row = conn.execute("DELETE FROM palawija_schedules WHERE id=%s AND owner_id=%s RETURNING id",
                       (schedule_id, user["id"])).fetchone()
    if not row:
        raise HTTPException(404, "Jadwal tidak ditemukan.")
    return {"ok": True}


@app.post("/api/plants/{plant_id}/logs")
def add_log(plant_id: str, body: LogIn, user=Depends(current_user), conn=Depends(db)):
    owned_plant(conn, plant_id, user["id"])
    row = conn.execute(
        "INSERT INTO palawija_logs(plant_id,owner_id,category,title,text,log_date) VALUES (%s,%s,%s,%s,%s,%s) RETURNING *",
        (plant_id, user["id"], body.category, body.title.strip(), body.text.strip(), body.log_date or local_today())).fetchone()
    return {"ok": True, "log": row}


@app.post("/api/plants/{plant_id}/observations")
def add_observation(plant_id: str, body: ObservationIn, user=Depends(current_user), conn=Depends(db)):
    owned_plant(conn, plant_id, user["id"])
    if body.healthy > body.total:
        raise HTTPException(422, "Jumlah tanaman sehat tidak boleh melebihi jumlah tanaman.")
    row = conn.execute(
        """INSERT INTO palawija_observations(plant_id,owner_id,observed_on,healthy,total,height_cm,flowering,fruiting,notes)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *""",
        (plant_id, user["id"], body.observed_on or local_today(), body.healthy, body.total, body.height_cm,
         body.flowering, body.fruiting, body.notes.strip())).fetchone()
    conn.execute("UPDATE palawija_plants SET healthy=%s,total=%s,updated_at=now() WHERE id=%s AND owner_id=%s",
                 (body.healthy, body.total, plant_id, user["id"]))
    return {"ok": True, "observation": row}


@app.get("/api/plants/{plant_id}/report")
def report(plant_id: str, user=Depends(current_user), conn=Depends(db)):
    plant = owned_plant(conn, plant_id, user["id"])
    observations = conn.execute(
        "SELECT * FROM palawija_observations WHERE plant_id=%s AND owner_id=%s ORDER BY observed_on ASC",
        (plant_id, user["id"])).fetchall()
    logs = conn.execute(
        "SELECT * FROM palawija_logs WHERE plant_id=%s AND owner_id=%s ORDER BY log_date DESC LIMIT 100",
        (plant_id, user["id"])).fetchall()
    return {"plant": plant, "observations": observations, "logs": logs}


@app.get("/api/export")
def export_data(user=Depends(current_user), conn=Depends(db)):
    plants = conn.execute("SELECT * FROM palawija_plants WHERE owner_id=%s ORDER BY created_at", (user["id"],)).fetchall()
    payload = []
    for p in plants:
        for key in ("planted_on", "created_at", "updated_at"):
            if p.get(key): p[key] = p[key].isoformat()
        p["schedules"] = conn.execute("SELECT * FROM palawija_schedules WHERE plant_id=%s AND owner_id=%s", (p["id"], user["id"])).fetchall()
        p["logs"] = conn.execute("SELECT * FROM palawija_logs WHERE plant_id=%s AND owner_id=%s", (p["id"], user["id"])).fetchall()
        payload.append(p)
    return {"exported_at": datetime.now(TZ).isoformat(), "plants": payload}


@app.get("/api/health/db")
def database_health(user=Depends(current_user), conn=Depends(db)):
    row = conn.execute("SELECT current_database() AS database, now() AS server_time").fetchone()
    return {"ok": True, "database": row["database"], "server_time": row["server_time"].isoformat()}


# Katalog pupuk, pestisida, dan panduan fase (data statis, tanpa database).
from catalog import router as catalog_router  # noqa: E402
app.include_router(catalog_router)
