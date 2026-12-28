"""Tes dan backtest Chili Monitor Pro.

Backtest = menjalankan simulasi satu musim tanam (75 hari) dengan tanggal palsu,
lalu mengukur apakah jadwal, umur tanaman, dan validasi bekerja benar.
Jalankan: pytest -s tests/  (opsi -s menampilkan ringkasan hasil)
"""
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DATA_FILE", tmp_path / "data.json")
    clock = {"today": date(2026, 11, 23)}
    monkeypatch.setattr(main, "today", lambda: clock["today"])
    c = TestClient(main.app)
    c.clock = clock
    return c


def test_halaman_dan_aset_tersedia(client):
    assert client.get("/").status_code == 200
    assert client.get("/static/manifest.json").status_code == 200
    assert client.get("/static/sw.js").status_code == 200
    assert client.get("/static/icon.svg").status_code == 200
    assert client.get("/favicon.ico", follow_redirects=True).status_code == 200


def test_umur_tanaman_hst(client):
    client.clock["today"] = date(2026, 12, 28)
    assert client.get("/api/dashboard").json()["age_hst"] == 35


def test_jadwal_jatuh_tempo_dan_selesai(client):
    client.clock["today"] = date(2026, 12, 28)
    d = client.get("/api/dashboard").json()
    assert d["due_count"] == 1  # Gandasil (20 Des + 3 hari = 23 Des) sudah lewat
    client.post("/api/schedules/2/done")
    d = client.get("/api/dashboard").json()
    assert next(s for s in d["schedules"] if s["id"] == 2)["days_left"] == 3


def test_validasi_input(client):
    assert client.post("/api/schedules", json={"name": "", "every_days": 7}).status_code == 422
    assert client.post("/api/schedules", json={"name": "X", "every_days": 0}).status_code == 422
    assert client.post("/api/schedules", json={"name": "X", "every_days": 9999}).status_code == 422
    assert client.post("/api/logs", json={"text": ""}).status_code == 422


def test_hapus_jadwal_tidak_ada_404(client):
    assert client.delete("/api/schedules/999").status_code == 404
    assert client.post("/api/schedules/999/done").status_code == 404


def test_catatan_dibatasi_200(client):
    for i in range(210):
        client.post("/api/logs", json={"text": f"catatan {i}"})
    assert len(main.load()["logs"]) == 200


def test_backtest_satu_musim_tanam(client, capsys):
    """Simulasi 75 hari: pengguna mengerjakan jadwal tepat waktu.
    Mengukur: jumlah jatuh tempo, kepatuhan, dan umur saat panen."""
    start = date(2026, 11, 23)
    client.clock["today"] = start
    client.post("/api/schedules", json={"name": "Uji Pupuk", "every_days": 7})
    overdue_days = 0
    done_count = 0
    for day in range(75):
        client.clock["today"] = start + timedelta(days=day)
        d = client.get("/api/dashboard").json()
        if any(s["overdue"] and s["name"] == "Uji Pupuk" for s in d["schedules"]):
            overdue_days += 1
        for s in d["schedules"]:
            if s["days_left"] <= 0 and s["name"] == "Uji Pupuk":
                client.post(f"/api/schedules/{s['id']}/done")
                done_count += 1
    final = client.get("/api/dashboard").json()
    assert overdue_days == 0, "jadwal yang dikerjakan tepat waktu tidak boleh terlambat"
    assert done_count >= 10
    assert final["age_hst"] == 74
    # Jadwal bawaan dengan tanggal lama memang terlambat; ini sengaja tidak diuji di sini.
    print(f"\n[BACKTEST] 75 hari | selesai tepat waktu: {done_count}x | hari terlambat: {overdue_days}")
