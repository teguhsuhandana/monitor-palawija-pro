"""Tes katalog pupuk & pestisida, panduan fase, dan keamanan isi (tanpa database).

Jalankan: bash test.sh
"""
import re

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import catalog

app = FastAPI()
app.include_router(catalog.router)
client = TestClient(app)

PESTISIDA = {"insektisida", "fungisida", "bakterisida", "akarisida", "biologis"}


def test_kategori_lengkap():
    ids = [k["id"] for k in client.get("/api/catalog/kategori").json()["kategori"]]
    for wajib in ["pembenah-tanah", "pupuk-vegetatif", "pupuk-generatif", "insektisida", "fungisida", "bakterisida", "akarisida", "biologis"]:
        assert wajib in ids


def test_semua_item_punya_field_wajib():
    for item in catalog.ITEMS:
        for field in ["id", "kategori", "nama", "bahan_aktif", "fase", "kegunaan", "catatan"]:
            assert item.get(field), f"{item.get('id')} tidak punya {field}"


def test_id_unik_dan_kategori_valid():
    ids = [i["id"] for i in catalog.ITEMS]
    assert len(ids) == len(set(ids)), "ada id ganda"
    valid = {k["id"] for k in catalog.KATEGORI}
    for item in catalog.ITEMS:
        assert item["kategori"] in valid, item["id"]


def test_pestisida_wajib_punya_sasaran():
    for item in catalog.ITEMS:
        if item["kategori"] in PESTISIDA:
            assert item.get("sasaran"), f"{item['id']} pestisida tanpa sasaran hama/penyakit"


def test_fase_item_valid():
    fase_ids = {"Persiapan lahan", "Vegetatif", "Generatif awal", "Generatif", "Vegetatif awal"}
    for item in catalog.ITEMS:
        for f in item["fase"]:
            assert f in fase_ids, f"{item['id']} memakai fase tak dikenal: {f}"


def test_tidak_ada_dosis_dalam_katalog():
    """Keamanan: dosis tidak boleh tertulis karena harus mengikuti label produk."""
    pola = re.compile(r"\b\d+(?:[.,]\d+)?\s*(ml|gram|kg|liter|l/|g/|ml/)\b", re.IGNORECASE)
    for item in catalog.ITEMS:
        teks = " ".join([item["kegunaan"], item["catatan"]])
        assert not pola.search(teks), f"{item['id']} memuat dosis: {teks}"


def test_pencarian_bekerja():
    hasil = client.get("/api/catalog", params={"q": "thrips"}).json()
    assert hasil["total"] >= 1
    assert all("thrips" in (i["nama"] + " ".join(i.get("sasaran", []))).lower() or
               "thrips" in i["kegunaan"].lower() or
               any("thrips" in b.lower() for b in i["bahan_aktif"]) for i in hasil["items"])


def test_filter_kategori():
    hasil = client.get("/api/catalog", params={"kategori": "fungisida"}).json()
    assert hasil["total"] >= 3
    assert all(i["kategori"] == "fungisida" for i in hasil["items"])


def test_kategori_tidak_dikenal_404():
    assert client.get("/api/catalog", params={"kategori": "xyz"}).status_code == 404


def test_detail_item_dan_404():
    assert client.get("/api/catalog/urea").json()["nama"] == "Urea"
    assert client.get("/api/catalog/tidak-ada").status_code == 404


def test_panduan_fase_tiga_tahap():
    fase = client.get("/api/catalog/fase").json()["fase"]
    assert [f["id"] for f in fase] == ["vegetatif-awal", "vegetatif-lanjut", "generatif"]


def test_main_memuat_katalog():
    """Memastikan main.py (aplikasi utama) sudah menyertakan rute katalog."""
    import main
    paths = {r.path for r in main.app.routes}
    assert "/api/catalog" in paths
    assert "/api/catalog/fase" in paths
    assert "/api/dashboard" in paths  # rute lama tetap ada
