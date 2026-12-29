"""Analisis foto daun dengan Google Gemini. Aktif hanya jika GEMINI_API_KEY diisi di Vercel.

Hasil adalah estimasi untuk membantu keputusan, bukan diagnosis pasti.
Memakai pustaka standar Python (urllib), sehingga tidak menambah dependensi.
"""
import json
import os
import re
import urllib.error
import urllib.request

from protocol import PROBLEMS

KODE_VALID = {p["kode"] for p in PROBLEMS}
DAFTAR = "\n".join(f'- {p["kode"]}: {p["nama"]} ({p["jenis"]})' for p in PROBLEMS)

PROMPT = f"""Anda membantu petani di Indonesia (padi sawah, palawija, hortikultura seperti cabai, tomat, terong, bawang merah, semangka, melon, serta tebu). Lihat foto daun atau tanaman ini dan beri estimasi kondisinya.
Pilih kemungkinan HANYA dari daftar kode berikut bila cocok, atau "lainnya" bila tidak ada yang cocok:
{DAFTAR}
Jawab HANYA dengan JSON valid tanpa teks lain, dengan bentuk:
{{"kondisi": "sehat" atau "dicurigai" atau "tidak_jelas", "kemungkinan": [{{"kode": "...", "nama": "...", "keyakinan": 0.0 sampai 1.0, "gejala_terlihat": "..."}}], "saran_umum": "...", "perlu_ahli": true atau false}}
Pada bagian saran_umum, berikan penjelasan terstruktur dan spesifik meliputi: (1) Pencegahan & sanitasi kebun, (2) Cara pengobatan/pengendalian, dan (3) Rekomendasi bahan aktif pestisida/fungisida/bakterisida atau pupuk pendukung yang sesuai. Jika foto tidak jelas, isi kondisi dengan "tidak_jelas" dan jelaskan di saran_umum. Jangan menyebut angka dosis."""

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


class GeminiError(Exception):
    """Gagal memanggil Gemini. 'pesan' sudah dalam bahasa yang mudah dipahami."""

    def __init__(self, kode: int, pesan: str):
        super().__init__(pesan)
        self.kode = kode
        self.pesan = pesan


PESAN_HTTP = {
    400: "Permintaan ditolak Gemini. Coba foto lain dengan format JPG atau PNG.",
    401: "Kunci GEMINI_API_KEY tidak valid. Buat ulang kunci di aistudio.google.com lalu perbarui di Vercel.",
    403: "Kunci GEMINI_API_KEY tidak diizinkan. Pastikan kunci aktif dan layanan Gemini API diaktifkan untuk akun itu.",
    404: "Nama model di GEMINI_MODEL tidak ditemukan. Hapus variabel GEMINI_MODEL di Vercel agar memakai nilai bawaan.",
    429: "Kuota gratis Gemini sudah habis untuk saat ini. Coba lagi nanti, biasanya besok.",
    500: "Layanan Gemini sedang bermasalah. Coba lagi beberapa menit lagi.",
    503: "Layanan Gemini sedang sibuk. Coba lagi beberapa menit lagi.",
}


def call_gemini(payload: dict, timeout: int = 25) -> str:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "ignore")[:300].replace(key, "***") if key else ""
        pesan = PESAN_HTTP.get(exc.code, f"Gemini menolak permintaan (kode {exc.code}).")
        raise GeminiError(exc.code, f"{pesan} Detail dari Google: {detail}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise GeminiError(0, "Tidak dapat terhubung ke Gemini (koneksi terputus atau waktu habis). Coba lagi.") from exc
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError) as exc:
        raise GeminiError(0, "Gemini tidak mengirim jawaban. Foto mungkin diblokir oleh filter keamanan. Coba foto lain.") from exc


def cek_koneksi() -> dict:
    """Uji ringan untuk memastikan kunci dan model berfungsi."""
    if not ai_enabled():
        return {"aktif": False, "pesan": "GEMINI_API_KEY belum diisi di Vercel."}
    try:
        teks = call_gemini({"contents": [{"parts": [{"text": "Balas dengan satu kata: OK"}]}]}, timeout=20)
        return {"aktif": True, "pesan": "Berhasil. Kunci dan model Gemini berfungsi. Jawaban uji: " + teks.strip()[:30]}
    except GeminiError as exc:
        return {"aktif": False, "pesan": exc.pesan}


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
        "saran_umum": str(obj.get("saran_umum", ""))[:1500],
        "perlu_ahli": bool(obj.get("perlu_ahli", False)),
        "disclaimer": DISCLAIMER,
    }
