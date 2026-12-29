"""Tes analisis foto daun AI (tanpa memanggil layanan Gemini sungguhan).

Jalankan: bash test.sh
"""
import json

import pytest
from fastapi.testclient import TestClient

import leaf_ai
import main


def test_parse_json_biasa():
    teks = json.dumps({"kondisi": "dicurigai", "kemungkinan": [
        {"kode": "thrips", "nama": "Thrips", "keyakinan": 0.8, "gejala_terlihat": "daun keriting"}],
        "saran_umum": "Periksa bawah daun.", "perlu_ahli": False})
    hasil = leaf_ai.parse_result(teks)
    assert hasil["kondisi"] == "dicurigai"
    assert hasil["kemungkinan"][0]["kode"] == "thrips"
    assert hasil["disclaimer"]


def test_parse_dengan_pagar_markdown():
    teks = "```json\n" + json.dumps({"kondisi": "sehat", "kemungkinan": []}) + "\n```"
    assert leaf_ai.parse_result(teks)["kondisi"] == "sehat"


def test_kode_tidak_dikenal_dibuang_dan_kondisi_dinormalisasi():
    teks = json.dumps({"kondisi": "aneh", "kemungkinan": [
        {"kode": "xyz-tidak-ada", "nama": "Entah", "keyakinan": 5}]})
    hasil = leaf_ai.parse_result(teks)
    assert hasil["kondisi"] == "tidak_jelas"
    assert hasil["kemungkinan"][0]["kode"] is None
    assert hasil["kemungkinan"][0]["keyakinan"] == 1.0  # dibatasi ke 0..1


def test_urutan_kemungkinan_dari_yang_paling_yakin():
    teks = json.dumps({"kondisi": "dicurigai", "kemungkinan": [
        {"kode": "tungau", "keyakinan": 0.2}, {"kode": "thrips", "keyakinan": 0.9}]})
    urut = [k["kode"] for k in leaf_ai.parse_result(teks)["kemungkinan"]]
    assert urut == ["thrips", "tungau"]


def test_jawaban_rusak_melempar_valueerror():
    with pytest.raises(ValueError):
        leaf_ai.parse_result("ini bukan json")


def test_request_berisi_gambar_dan_mode_json():
    payload = leaf_ai.build_request("AAAA", "image/jpeg")
    bagian = payload["contents"][0]["parts"]
    assert bagian[1]["inline_data"]["data"] == "AAAA"
    assert payload["generationConfig"]["responseMimeType"] == "application/json"


def test_prompt_hanya_memakai_kode_hama_yang_ada():
    for p in leaf_ai.PROBLEMS:
        assert p["kode"] in leaf_ai.PROMPT


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(main, "current_user", main.current_user)
    main.app.dependency_overrides[main.current_user] = lambda: {"id": "u-test", "email": "t@t"}

    def fake_db():
        yield None
    main.app.dependency_overrides[main.db] = fake_db
    yield TestClient(main.app)
    main.app.dependency_overrides.clear()


def test_tanpa_kunci_api_layanan_menjawab_503(client, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    r = client.post("/api/plants/00000000-0000-0000-0000-000000000001/leaf-check",
                    json={"image_base64": "A" * 200, "mime_type": "image/jpeg"})
    assert r.status_code == 503
    assert "GEMINI_API_KEY" in r.json()["detail"]


def test_format_mime_tidak_diizinkan_ditolak(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    r = client.post("/api/plants/00000000-0000-0000-0000-000000000001/leaf-check",
                    json={"image_base64": "A" * 200, "mime_type": "application/pdf"})
    assert r.status_code == 422


def test_rute_analisis_terdaftar():
    assert "/api/plants/{plant_id}/leaf-check" in {r.path for r in main.app.routes}


def test_pesan_http_jelas_untuk_kunci_salah(monkeypatch):
    import urllib.error
    monkeypatch.setenv("GEMINI_API_KEY", "RAHASIA-UJI")

    class FakeHTTPError(urllib.error.HTTPError):
        def __init__(self):
            super().__init__("u", 401, "x", {}, None)

        def read(self):
            return b"invalid key RAHASIA-UJI"

    def gagal(*a, **k):
        raise FakeHTTPError()
    monkeypatch.setattr(leaf_ai.urllib.request, "urlopen", gagal)
    try:
        leaf_ai.call_gemini({"contents": []})
        assert False, "seharusnya melempar GeminiError"
    except leaf_ai.GeminiError as exc:
        assert "GEMINI_API_KEY tidak valid" in exc.pesan
        assert "RAHASIA-UJI" not in exc.pesan  # kunci tidak boleh bocor ke layar


def test_cek_koneksi_tanpa_kunci(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert leaf_ai.cek_koneksi()["aktif"] is False


def test_rute_cek_layanan_terdaftar():
    assert "/api/ai/status" in {r.path for r in main.app.routes}
