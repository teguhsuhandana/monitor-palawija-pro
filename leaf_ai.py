"""Analisis foto daun dengan Google Gemini. Aktif hanya jika GEMINI_API_KEY diisi di Vercel.

Hasil adalah estimasi untuk membantu keputusan, bukan diagnosis pasti.
Memakai pustaka standar Python (urllib), sehingga tidak menambah dependensi.
"""
import json
import os
import re
import urllib.request

from protocol import PROBLEMS

KODE_VALID = {p["kode"] for p in PROBLEMS}
DAFTAR = "\n".join(f'- {p["kode"]}: {p["nama"]} ({p["jenis"]})' for p in PROBLEMS)

PROMPT = f"""Anda membantu petani cabai rawit di Indonesia. Lihat foto daun atau tanaman ini dan beri estimasi kondisinya.
Pilih kemungkinan HANYA dari daftar kode berikut bila cocok, atau "lainnya" bila tidak ada yang cocok:
{DAFTAR}
Jawab HANYA dengan JSON valid tanpa teks lain, dengan bentuk:
{{"kondisi": "sehat" atau "dicurigai" atau "tidak_jelas", "kemungkinan": [{{"kode": "...", "nama": "...", "keyakinan": 0.0 sampai 1.0, "gejala_terlihat": "..."}}], "saran_umum": "...", "perlu_ahli": true atau false}}
Jika foto tidak jelas, isi kondisi dengan "tidak_jelas" dan jelaskan di saran_umum. Jangan menyebut dosis."""

DISCLAIMER = "Estimasi dari foto, bukan diagnosis pasti. Konfirmasi dengan penyuluh pertanian jika ragu."


def ai_enabled() -> bool:
    return bool(os.getenv("GEMINI_API_KEY", "").strip())


def build_request(image_base64: str, mime_type: str) -> dict:
    return {
        "contents": [{"parts": [
            {"text": PROMPT},
            {"inline_data": {"mime_type": mime_type, "data": image_base64}},
        ]}],
        "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
    }


def call_gemini(payload: dict, timeout: int = 45) -> str:
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["candidates"][0]["content"]["parts"][0]["text"]


def parse_result(text: str) -> dict:
    """Membaca dan merapikan jawaban AI. Melempar ValueError jika tidak bisa dipakai."""
    teks = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        obj = json.loads(teks)
    except json.JSONDecodeError as exc:
        raise ValueError("Format jawaban tidak valid") from exc
    if not isinstance(obj, dict):
        raise ValueError("Format jawaban tidak valid")

    kondisi = obj.get("kondisi")
    if kondisi not in {"sehat", "dicurigai", "tidak_jelas"}:
        kondisi = "tidak_jelas"

    kemungkinan = []
    for item in (obj.get("kemungkinan") or [])[:5]:
        if not isinstance(item, dict):
            continue
        kode = item.get("kode") if item.get("kode") in KODE_VALID else None
        try:
            yakin = max(0.0, min(1.0, float(item.get("keyakinan", 0))))
        except (TypeError, ValueError):
            yakin = 0.0
        kemungkinan.append({
            "kode": kode,
            "nama": str(item.get("nama", ""))[:120],
            "keyakinan": round(yakin, 2),
            "gejala_terlihat": str(item.get("gejala_terlihat", ""))[:300],
        })
    kemungkinan.sort(key=lambda x: x["keyakinan"], reverse=True)

    return {
        "kondisi": kondisi,
        "kemungkinan": kemungkinan,
        "saran_umum": str(obj.get("saran_umum", ""))[:800],
        "perlu_ahli": bool(obj.get("perlu_ahli", False)),
        "disclaimer": DISCLAIMER,
    }
