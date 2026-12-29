"""Pengingat jadwal lewat Web Push (notifikasi di HP).

Dikirim setiap pagi oleh tugas terjadwal Vercel (lihat vercel.json).
Butuh: VAPID_PUBLIC_KEY, VAPID_PRIVATE_KEY, VAPID_SUBJECT, CRON_SECRET di Vercel.
"""
import json
import os


def build_message(hari_ini: int, terlambat: int):
    """Kalimat notifikasi. Mengembalikan None jika tidak ada yang perlu dikerjakan."""
    if hari_ini <= 0:
        return None
    judul = ("Monitor Palawija: ada kegiatan terlambat" if terlambat
             else "Monitor Palawija: ada kegiatan hari ini")
    isi = f"{hari_ini} kegiatan perlu dikerjakan"
    if terlambat:
        isi += f", {terlambat} di antaranya sudah terlambat"
    return {"title": judul, "body": isi + ".", "url": "/"}


def vapid_ready() -> bool:
    return bool(os.getenv("VAPID_PUBLIC_KEY") and os.getenv("VAPID_PRIVATE_KEY"))


def send(subscription: dict, payload: dict) -> str:
    """Kirim satu notifikasi. Mengembalikan 'ok', 'gone' (langganan tidak berlaku), atau 'error'."""
    from pywebpush import WebPushException, webpush
    try:
        webpush(
            subscription_info={"endpoint": subscription["endpoint"],
                               "keys": {"p256dh": subscription["p256dh"], "auth": subscription["auth"]}},
            data=json.dumps(payload, ensure_ascii=False),
            vapid_private_key=os.environ["VAPID_PRIVATE_KEY"],
            vapid_claims={"sub": os.getenv("VAPID_SUBJECT", "mailto:admin@example.com")},
            ttl=60 * 60 * 12,
        )
        return "ok"
    except WebPushException as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        return "gone" if status in (404, 410) else "error"
