"""Tes pengingat jadwal di HP (tanpa mengirim notifikasi sungguhan).

Jalankan: bash test.sh
"""
import main
import push_reminders
from fastapi.testclient import TestClient


def test_pesan_kosong_jika_tidak_ada_pekerjaan():
    assert push_reminders.build_message(0, 0) is None


def test_pesan_hari_ini():
    p = push_reminders.build_message(3, 0)
    assert "3 kegiatan" in p["body"]
    assert "hari ini" in p["title"]


def test_pesan_menyebut_keterlambatan():
    p = push_reminders.build_message(5, 2)
    assert "2 di antaranya sudah terlambat" in p["body"]
    assert "terlambat" in p["title"]


def test_vapid_belum_aktif_tanpa_kunci(monkeypatch):
    monkeypatch.delenv("VAPID_PUBLIC_KEY", raising=False)
    monkeypatch.delenv("VAPID_PRIVATE_KEY", raising=False)
    assert push_reminders.vapid_ready() is False


def test_cron_menolak_tanpa_rahasia(monkeypatch):
    monkeypatch.setenv("CRON_SECRET", "rahasia-uji")
    client = TestClient(main.app)
    main.app.dependency_overrides[main.db] = lambda: iter([None])
    try:
        assert client.get("/api/cron/reminders").status_code in (401, 422)
        r = client.get("/api/cron/reminders", headers={"Authorization": "Bearer salah"})
        assert r.status_code == 401
    finally:
        main.app.dependency_overrides.clear()


def test_kunci_publik_bisa_dibaca_tanpa_login(monkeypatch):
    monkeypatch.setenv("VAPID_PUBLIC_KEY", "BUjiKunciPublik")
    client = TestClient(main.app)
    r = client.get("/api/push/public-key")
    assert r.status_code == 200
    assert r.json()["key"] == "BUjiKunciPublik"


def test_rute_pengingat_terdaftar():
    rute = {r.path for r in main.app.routes}
    for path in ["/api/push/subscribe", "/api/push/unsubscribe", "/api/push/test", "/api/cron/reminders"]:
        assert path in rute, path
