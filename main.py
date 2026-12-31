import json
"""Monitor Palawija Pro API: FastAPI + Neon PostgreSQL + Neon Auth."""
import os
import logging
from datetime import date, datetime, timedelta
from functools import lru_cache
from typing import Literal, Optional
from zoneinfo import ZoneInfo

import jwt
import psycopg
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from jwt import PyJWKClient
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

from protocol import build_timeline, nama_protokol, PROBLEMS, PROBLEM_BY_KODE
from psycopg import sql as pgsql
from leaf_ai import GeminiError, ai_enabled, build_request, call_gemini, cek_koneksi, parse_result
from push_reminders import build_message, send as push_send, vapid_ready
from catalog import ITEMS as CATALOG_ITEMS, KATEGORI as CATALOG_KATEGORI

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
    land_type: Optional[Literal["sawah", "bekas_sawah", "tegalan", "kebun"]] = None
    variety: Optional[str] = Field(default=None, max_length=120)
    soil_ph: Optional[float] = Field(default=None, ge=3, le=10)
    bed_width_cm: Optional[float] = Field(default=None, ge=50, le=200)
    bed_height_cm: Optional[float] = Field(default=None, ge=10, le=100)
    ditch_width_cm: Optional[float] = Field(default=None, ge=20, le=150)
    spacing_row_cm: Optional[float] = Field(default=None, ge=20, le=100)
    spacing_plant_cm: Optional[float] = Field(default=None, ge=20, le=100)
    planting_pattern: Optional[Literal["zigzag", "persegi"]] = None
    stake_length_cm: Optional[int] = Field(default=None, ge=50, le=300)
    gendong_distance_cm: Optional[float] = Field(default=None, ge=5, le=40)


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
        tasks = conn.execute(
            "SELECT * FROM palawija_tasks WHERE plant_id=%s AND owner_id=%s AND status='terjadwal' "
            "ORDER BY due_on, created_at LIMIT 300", (p["id"], user["id"])).fetchall()
        p["tasks"] = [task_out(t, today) for t in tasks]
        p["due_count"] = (sum(1 for s in schedules if s["days_left"] <= 0)
                          + sum(1 for t in p["tasks"] if t["days_left"] <= 0))
        result.append(p)
    return {"plants": result, "today": today.isoformat(), "user": user}


@app.post("/api/plants")
def create_plant(body: PlantIn, user=Depends(current_user), conn=Depends(db)):
    if body.healthy > body.total:
        raise HTTPException(422, "Jumlah tanaman sehat tidak boleh melebihi jumlah tanaman.")
    row = conn.execute(
        """INSERT INTO palawija_plants(owner_id,name,crop_type,planted_on,location,area_m2,healthy,total,notes,
           land_type,variety,soil_ph,bed_width_cm,bed_height_cm,ditch_width_cm,spacing_row_cm,spacing_plant_cm,
           planting_pattern,stake_length_cm,gendong_distance_cm)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *""",
        (user["id"], body.name.strip(), body.crop_type.strip(), body.planted_on, body.location.strip(),
         body.area_m2, body.healthy, body.total, body.notes.strip(), body.land_type, body.variety,
         body.soil_ph, body.bed_width_cm, body.bed_height_cm, body.ditch_width_cm, body.spacing_row_cm,
         body.spacing_plant_cm, body.planting_pattern, body.stake_length_cm, body.gendong_distance_cm)).fetchone()
    generate_timeline_for(conn, row, user["id"])
    return {"ok": True, "plant": row, "protokol": nama_protokol(row["crop_type"])}


@app.patch("/api/plants/{plant_id}")
def update_plant(plant_id: str, body: PlantIn, user=Depends(current_user), conn=Depends(db)):
    old = owned_plant(conn, plant_id, user["id"])
    if body.healthy > body.total:
        raise HTTPException(422, "Jumlah tanaman sehat tidak boleh melebihi jumlah tanaman.")
    row = conn.execute(
        """UPDATE palawija_plants SET name=%s,crop_type=%s,planted_on=%s,location=%s,area_m2=%s,
           healthy=%s,total=%s,notes=%s,land_type=%s,variety=%s,soil_ph=%s,bed_width_cm=%s,bed_height_cm=%s,
           ditch_width_cm=%s,spacing_row_cm=%s,spacing_plant_cm=%s,planting_pattern=%s,stake_length_cm=%s,
           gendong_distance_cm=%s,updated_at=now() WHERE id=%s AND owner_id=%s RETURNING *""",
        (body.name.strip(), body.crop_type.strip(), body.planted_on, body.location.strip(), body.area_m2,
         body.healthy, body.total, body.notes.strip(), body.land_type, body.variety, body.soil_ph,
         body.bed_width_cm, body.bed_height_cm, body.ditch_width_cm, body.spacing_row_cm, body.spacing_plant_cm,
         body.planting_pattern, body.stake_length_cm, body.gendong_distance_cm, plant_id, user["id"])).fetchone()
    if old["planted_on"] != body.planted_on or old["crop_type"] != body.crop_type.strip():
        rebuild_pending_timeline(conn, row, user["id"])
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
    today = local_today()
    observations = conn.execute(
        "SELECT * FROM palawija_observations WHERE plant_id=%s AND owner_id=%s ORDER BY observed_on ASC",
        (plant_id, user["id"])).fetchall()
    logs = conn.execute(
        "SELECT * FROM palawija_logs WHERE plant_id=%s AND owner_id=%s ORDER BY log_date DESC LIMIT 100",
        (plant_id, user["id"])).fetchall()
    tasks = conn.execute(
        "SELECT * FROM palawija_tasks WHERE plant_id=%s AND owner_id=%s ORDER BY due_on, created_at",
        (plant_id, user["id"])).fetchall()
    timeline = [task_out(t, today) for t in tasks]
    jatuh_tempo = [t for t in timeline if date.fromisoformat(t["due_on"]) <= today]
    selesai_tepat = sum(1 for t in jatuh_tempo if t["status"] == "selesai")
    dilewati = sum(1 for t in timeline if t["status"] == "dilewati")
    terlambat = sum(1 for t in timeline if t["status"] == "terjadwal" and t["days_left"] < 0)
    ringkasan = {
        "total_kegiatan": len(timeline),
        "sudah_jatuh_tempo": len(jatuh_tempo),
        "selesai": sum(1 for t in timeline if t["status"] == "selesai"),
        "terlambat": terlambat,
        "dilewati": dilewati,
        "kepatuhan_persen": round(selesai_tepat / len(jatuh_tempo) * 100) if jatuh_tempo else None,
        "pemupukan_selesai": sum(1 for t in timeline if t["status"] == "selesai" and t["jenis"] == "pemupukan"),
        "pencegahan_selesai": sum(1 for t in timeline if t["status"] == "selesai" and t["jenis"] == "pencegahan"),
        "kategori_produk_dipakai": sorted({t["kategori"] for t in timeline if t["status"] == "selesai" and t["kategori"]}),
        "tanaman_sehat_persen": round(plant["healthy"] / plant["total"] * 100) if plant["total"] else None,
        "umur_hst": (today - plant["planted_on"]).days,
    }
    return {"plant": plant, "ringkasan": ringkasan, "timeline": timeline,
            "observations": observations, "logs": logs}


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


# ============================================================
# Timeline kegiatan, produk milik pengguna, dan hama/penyakit
# ============================================================
PRODUCT_KATEGORI = {k["id"] for k in CATALOG_KATEGORI}


def task_out(t, today):
    t = dict(t)
    t["due_on"] = t["due_on"].isoformat()
    t["done_on"] = t["done_on"].isoformat() if t.get("done_on") else None
    t["days_left"] = (date.fromisoformat(t["due_on"]) - today).days
    for k in ("created_at", "updated_at"):
        if t.get(k) is not None:
            t[k] = t[k].isoformat()
    return t


def generate_timeline_for(conn, plant, owner_id):
    """Menambahkan kegiatan protokol yang belum ada. Aman dijalankan berulang (tidak duplikat)."""
    added = 0
    for st in build_timeline(plant["planted_on"], plant.get("crop_type", "")):
        row = conn.execute(
            """INSERT INTO palawija_tasks(plant_id,owner_id,sumber,kode,hst,jenis,kategori,nama,catatan,due_on)
               VALUES (%s,%s,'protokol',%s,%s,%s,%s,%s,%s,%s)
               ON CONFLICT DO NOTHING RETURNING id""",
            (plant["id"], owner_id, st["kode"], st["hst"], st["jenis"], st["kategori"],
             st["nama"], st["catatan"], st["due_on"])).fetchone()
        if row:
            added += 1
    return added


def rebuild_pending_timeline(conn, plant, owner_id):
    """Dipakai saat tanggal tanam diubah: kegiatan protokol yang belum dikerjakan dihitung ulang.
    Kegiatan yang sudah selesai, dilewati, atau dibuat manual tidak diubah."""
    conn.execute(
        "DELETE FROM palawija_tasks WHERE plant_id=%s AND owner_id=%s AND sumber='protokol' AND status='terjadwal'",
        (plant["id"], owner_id))
    return generate_timeline_for(conn, plant, owner_id)


class TaskIn(BaseModel):
    nama: str = Field(min_length=1, max_length=160)
    jenis: str = Field(default="pemupukan", max_length=40)
    kategori: str = Field(default="", max_length=40)
    catatan: str = Field(default="", max_length=500)
    due_on: date


class TaskPatch(BaseModel):
    nama: Optional[str] = Field(default=None, min_length=1, max_length=160)
    jenis: Optional[str] = Field(default=None, max_length=40)
    kategori: Optional[str] = Field(default=None, max_length=40)
    catatan: Optional[str] = Field(default=None, max_length=500)
    due_on: Optional[date] = None
    status: Optional[Literal["terjadwal", "selesai", "dilewati"]] = None


class ProductIn(BaseModel):
    kategori: str = Field(min_length=1, max_length=40)
    nama: str = Field(min_length=1, max_length=120)
    bahan_aktif: str = Field(default="", max_length=300)
    sasaran: str = Field(default="", max_length=300)
    kegunaan: str = Field(default="", max_length=500)
    catatan: str = Field(default="", max_length=500)
    label_dosis: str = Field(default="", max_length=200)
    phi_hari: Optional[int] = Field(default=None, ge=0, le=365)


def check_kategori(kategori):
    if kategori not in PRODUCT_KATEGORI:
        raise HTTPException(422, "Kategori produk tidak dikenal.")


@app.get("/api/problems")
def list_problems():
    return {"problems": PROBLEMS}


@app.get("/api/problems/{kode}")
def problem_detail(kode: str, user=Depends(current_user), conn=Depends(db)):
    prob = PROBLEM_BY_KODE.get(kode)
    if not prob:
        raise HTTPException(404, "Masalah tidak ditemukan.")
    builtin = [i for i in CATALOG_ITEMS if i["kategori"] in prob["kategori"]]
    own = conn.execute(
        "SELECT * FROM palawija_products WHERE owner_id=%s AND kategori = ANY(%s) ORDER BY nama",
        (user["id"], prob["kategori"])).fetchall()
    return {"problem": prob, "builtin": builtin, "milik_saya": [product_out(p) for p in own]}


def product_out(p):
    p = dict(p)
    p["id"] = str(p["id"])
    p["sumber"] = "saya"
    p.pop("owner_id", None)
    for k in ("created_at", "updated_at"):
        if p.get(k) is not None:
            p[k] = p[k].isoformat()
    return p


@app.get("/api/products")
def list_products(user=Depends(current_user), conn=Depends(db)):
    rows = conn.execute("SELECT * FROM palawija_products WHERE owner_id=%s ORDER BY kategori, nama",
                        (user["id"],)).fetchall()
    return {"products": [product_out(r) for r in rows]}


@app.post("/api/products")
def add_product(body: ProductIn, user=Depends(current_user), conn=Depends(db)):
    check_kategori(body.kategori)
    row = conn.execute(
        """INSERT INTO palawija_products(owner_id,kategori,nama,bahan_aktif,sasaran,kegunaan,catatan,label_dosis,phi_hari)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *""",
        (user["id"], body.kategori, body.nama.strip(), body.bahan_aktif.strip(), body.sasaran.strip(),
         body.kegunaan.strip(), body.catatan.strip(), body.label_dosis.strip(), body.phi_hari)).fetchone()
    return {"ok": True, "product": product_out(row)}


@app.patch("/api/products/{product_id}")
def update_product(product_id: str, body: ProductIn, user=Depends(current_user), conn=Depends(db)):
    check_kategori(body.kategori)
    row = conn.execute(
        """UPDATE palawija_products SET kategori=%s,nama=%s,bahan_aktif=%s,sasaran=%s,kegunaan=%s,catatan=%s,
           label_dosis=%s,phi_hari=%s,updated_at=now() WHERE id=%s AND owner_id=%s RETURNING *""",
        (body.kategori, body.nama.strip(), body.bahan_aktif.strip(), body.sasaran.strip(), body.kegunaan.strip(),
         body.catatan.strip(), body.label_dosis.strip(), body.phi_hari, product_id, user["id"])).fetchone()
    if not row:
        raise HTTPException(404, "Produk tidak ditemukan.")
    return {"ok": True, "product": product_out(row)}


@app.delete("/api/products/{product_id}")
def delete_product(product_id: str, user=Depends(current_user), conn=Depends(db)):
    row = conn.execute("DELETE FROM palawija_products WHERE id=%s AND owner_id=%s RETURNING id",
                       (product_id, user["id"])).fetchone()
    if not row:
        raise HTTPException(404, "Produk tidak ditemukan.")
    return {"ok": True}


@app.get("/api/my/catalog")
def my_catalog(kategori: Optional[str] = None, q: Optional[str] = None,
               user=Depends(current_user), conn=Depends(db)):
    """Katalog lengkap: produk bawaan aplikasi + produk yang Anda tambahkan."""
    own = [product_out(r) for r in conn.execute(
        "SELECT * FROM palawija_products WHERE owner_id=%s", (user["id"],)).fetchall()]
    items = [{**i, "sumber": "bawaan"} for i in CATALOG_ITEMS] + own
    if kategori:
        items = [i for i in items if i["kategori"] == kategori]
    if q:
        needle = q.strip().lower()
        items = [i for i in items if needle in " ".join([i["nama"], str(i.get("bahan_aktif", "")),
                                                        str(i.get("sasaran", "")), i.get("kegunaan", "")]).lower()]
    return {"total": len(items), "items": items, "kategori": CATALOG_KATEGORI}


@app.post("/api/plants/{plant_id}/tasks")
def add_task(plant_id: str, body: TaskIn, user=Depends(current_user), conn=Depends(db)):
    owned_plant(conn, plant_id, user["id"])
    row = conn.execute(
        """INSERT INTO palawija_tasks(plant_id,owner_id,sumber,jenis,kategori,nama,catatan,due_on)
           VALUES (%s,%s,'manual',%s,%s,%s,%s,%s) RETURNING *""",
        (plant_id, user["id"], body.jenis, body.kategori, body.nama.strip(), body.catatan.strip(), body.due_on)).fetchone()
    return {"ok": True, "task": task_out(row, local_today())}


@app.patch("/api/tasks/{task_id}")
def update_task(task_id: str, body: TaskPatch, user=Depends(current_user), conn=Depends(db)):
    fields = {k: v for k, v in body.model_dump(exclude_unset=True).items() if v is not None}
    if not fields:
        raise HTTPException(422, "Tidak ada perubahan yang dikirim.")
    if "status" in fields:
        fields["done_on"] = local_today() if fields["status"] == "selesai" else None
    # Nama kolom disusun aman lewat psycopg.sql (bukan penyisipan teks biasa)
    sets = pgsql.SQL(", ").join(pgsql.SQL("{} = %s").format(pgsql.Identifier(k)) for k in fields)
    query = pgsql.SQL("UPDATE palawija_tasks SET {}, updated_at=now() WHERE id=%s AND owner_id=%s RETURNING *").format(sets)
    row = conn.execute(query, [*fields.values(), task_id, user["id"]]).fetchone()
    if not row:
        raise HTTPException(404, "Kegiatan tidak ditemukan.")
    return {"ok": True, "task": task_out(row, local_today())}


@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: str, user=Depends(current_user), conn=Depends(db)):
    row = conn.execute("DELETE FROM palawija_tasks WHERE id=%s AND owner_id=%s RETURNING id",
                       (task_id, user["id"])).fetchone()
    if not row:
        raise HTTPException(404, "Kegiatan tidak ditemukan.")
    return {"ok": True}


@app.post("/api/plants/{plant_id}/timeline/tambah-protokol")
def add_missing_protocol(plant_id: str, user=Depends(current_user), conn=Depends(db)):
    plant = owned_plant(conn, plant_id, user["id"])
    return {"ok": True, "ditambahkan": generate_timeline_for(conn, plant, user["id"])}


# ============================================================
# Analisis foto daun dengan AI (aktif jika GEMINI_API_KEY diisi)
# ============================================================
class LeafIn(BaseModel):
    image_base64: str = Field(min_length=100, max_length=2_000_000)
    mime_type: Literal["image/jpeg", "image/png", "image/webp"] = "image/jpeg"


@app.post("/api/plants/{plant_id}/leaf-check")
def leaf_check(plant_id: str, body: LeafIn, user=Depends(current_user), conn=Depends(db)):
    if not ai_enabled():
        raise HTTPException(503, "Fitur analisis foto belum diaktifkan. Pemilik aplikasi perlu mengisi GEMINI_API_KEY di Vercel.")
    owned_plant(conn, plant_id, user["id"])
    batas = int(os.getenv("LEAF_DAILY_LIMIT", "20"))
    awal_hari = datetime.combine(local_today(), datetime.min.time()).replace(tzinfo=ZoneInfo("Asia/Jakarta"))
    sudah = conn.execute(
        "SELECT count(*) AS n FROM palawija_leaf_checks WHERE owner_id=%s AND checked_at >= %s",
        (user["id"], awal_hari)).fetchone()["n"]
    if sudah >= batas:
        raise HTTPException(429, f"Batas analisis foto hari ini ({batas} kali) sudah tercapai. Coba lagi besok.")
    try:
        raw = call_gemini(build_request(body.image_base64, body.mime_type))
    except GeminiError as exc:
        logger.warning("Gemini error kode=%s", exc.kode)
        raise HTTPException(502, exc.pesan) from exc
    try:
        result = parse_result(raw)
    except ValueError as exc:
        raise HTTPException(502, "Hasil analisis tidak dapat dibaca. Coba foto yang lebih jelas dan dekat.") from exc
    top = result["kemungkinan"][0]["keyakinan"] if result["kemungkinan"] else None
    conn.execute(
        "INSERT INTO palawija_leaf_checks(plant_id,owner_id,result,confidence) VALUES (%s,%s,%s,%s)",
        (plant_id, user["id"], json.dumps(result, ensure_ascii=False), top))
    return {"ok": True, "hasil": result}


# ============================================================
# Pengingat jadwal lewat notifikasi HP (Web Push)
# ============================================================
class PushKeys(BaseModel):
    p256dh: str = Field(min_length=10, max_length=200)
    auth: str = Field(min_length=5, max_length=200)


class PushSubIn(BaseModel):
    endpoint: str = Field(min_length=20, max_length=2000)
    keys: PushKeys


class PushEndIn(BaseModel):
    endpoint: str = Field(min_length=20, max_length=2000)


@app.get("/api/push/public-key")
def push_public_key():
    return {"key": os.getenv("VAPID_PUBLIC_KEY", "").strip(), "aktif": vapid_ready()}


@app.post("/api/push/subscribe")
def push_subscribe(body: PushSubIn, user=Depends(current_user), conn=Depends(db)):
    conn.execute(
        """INSERT INTO palawija_push_subscriptions(owner_id, endpoint, p256dh, auth)
           VALUES (%s,%s,%s,%s)
           ON CONFLICT (endpoint) DO UPDATE SET owner_id=EXCLUDED.owner_id, p256dh=EXCLUDED.p256dh, auth=EXCLUDED.auth""",
        (user["id"], body.endpoint, body.keys.p256dh, body.keys.auth))
    return {"ok": True}


@app.post("/api/push/unsubscribe")
def push_unsubscribe(body: PushEndIn, user=Depends(current_user), conn=Depends(db)):
    conn.execute("DELETE FROM palawija_push_subscriptions WHERE endpoint=%s AND owner_id=%s",
                 (body.endpoint, user["id"]))
    return {"ok": True}


def _pending_counts(conn, owner_id, today):
    """Jumlah kegiatan yang perlu dikerjakan hari ini (termasuk yang terlambat)."""
    t = conn.execute(
        """SELECT count(*) FILTER (WHERE due_on <= %s) AS hari_ini,
                  count(*) FILTER (WHERE due_on < %s) AS terlambat
           FROM palawija_tasks WHERE owner_id=%s AND status='terjadwal' AND due_on <= %s""",
        (today, today, owner_id, today)).fetchone()
    j = conn.execute(
        """SELECT count(*) FILTER (WHERE last_done + every_days <= %s) AS hari_ini,
                  count(*) FILTER (WHERE last_done + every_days < %s) AS terlambat
           FROM palawija_schedules WHERE owner_id=%s""",
        (today, today, owner_id)).fetchone()
    return t["hari_ini"] + j["hari_ini"], t["terlambat"] + j["terlambat"]


@app.post("/api/push/test")
def push_test(user=Depends(current_user), conn=Depends(db)):
    if not vapid_ready():
        raise HTTPException(503, "Pengingat belum diaktifkan oleh pemilik aplikasi (kunci VAPID belum diisi).")
    subs = conn.execute("SELECT * FROM palawija_push_subscriptions WHERE owner_id=%s", (user["id"],)).fetchall()
    if not subs:
        raise HTTPException(404, "Belum ada perangkat yang mengaktifkan pengingat.")
    payload = {"title": "Monitor Palawija: uji pengingat", "body": "Pengingat sudah aktif di perangkat ini.", "url": "/"}
    for sub in subs:
        if push_send(sub, payload) == "gone":
            conn.execute("DELETE FROM palawija_push_subscriptions WHERE id=%s", (sub["id"],))
    return {"ok": True, "perangkat": len(subs)}


@app.get("/api/cron/reminders")
def cron_reminders(authorization: Optional[str] = Header(default=None), conn=Depends(db)):
    """Dipanggil otomatis setiap pagi oleh Vercel Cron. Wajib membawa CRON_SECRET."""
    secret = os.getenv("CRON_SECRET", "").strip()
    if not secret or authorization != f"Bearer {secret}":
        raise HTTPException(401, "Tidak diizinkan.")
    if not vapid_ready():
        return {"ok": False, "alasan": "VAPID belum diisi"}
    today = local_today()
    owners = conn.execute("SELECT DISTINCT owner_id FROM palawija_push_subscriptions").fetchall()
    terkirim = gagal = 0
    for row in owners:
        hari_ini, terlambat = _pending_counts(conn, row["owner_id"], today)
        payload = build_message(hari_ini, terlambat)
        if not payload:
            continue
        subs = conn.execute("SELECT * FROM palawija_push_subscriptions WHERE owner_id=%s", (row["owner_id"],)).fetchall()
        for sub in subs:
            hasil = push_send(sub, payload)
            if hasil == "ok":
                terkirim += 1
            else:
                gagal += 1
                if hasil == "gone":
                    conn.execute("DELETE FROM palawija_push_subscriptions WHERE id=%s", (sub["id"],))
    return {"ok": True, "terkirim": terkirim, "gagal": gagal, "tanggal": today.isoformat()}


@app.get("/api/ai/status")
def ai_status(user=Depends(current_user)):
    """Cek apakah kunci dan model Gemini berfungsi (dipakai tombol 'Cek layanan AI')."""
    return cek_koneksi()


@app.post("/api/plants/{plant_id}/timeline/susun-ulang")
def rebuild_timeline(plant_id: str, user=Depends(current_user), conn=Depends(db)):
    """Menghitung ulang kegiatan protokol yang belum dikerjakan (mis. setelah panduan diperbaiki).
    Kegiatan yang sudah selesai, dilewati, atau buatan sendiri tidak diubah."""
    plant = owned_plant(conn, plant_id, user["id"])
    return {"ok": True, "ditambahkan": rebuild_pending_timeline(conn, plant, user["id"])}

@app.get("/.well-known/assetlinks.json", include_in_schema=False)
def assetlinks():
    return FileResponse("static/.well-known/assetlinks.json", media_type="application/json")
