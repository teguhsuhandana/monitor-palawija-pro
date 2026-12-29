"""Tes timeline otomatis, daftar hama/penyakit, dan rute baru (tanpa database).

Jalankan: bash test.sh
"""
from datetime import date, timedelta

import catalog
import protocol

TANAM = date(2026, 11, 23)  # contoh: tanggal tanam 23 November 2026
KATEGORI_VALID = {k["id"] for k in catalog.KATEGORI}


def jadwal_hst(hst_list, timeline):
    return sorted(t["hst"] for t in timeline if t["hst"] in hst_list)


def test_timeline_tidak_kosong_dan_terurut():
    tl = protocol.build_timeline(TANAM)
    assert len(tl) >= 30
    tanggal = [t["due_on"] for t in tl]
    assert tanggal == sorted(tanggal)


def test_tidak_ada_kegiatan_ganda():
    tl = protocol.build_timeline(TANAM)
    kunci = [(t["kode"], t["hst"]) for t in tl]
    assert len(kunci) == len(set(kunci))


def test_tanggal_dihitung_dari_hst():
    tl = protocol.build_timeline(TANAM)
    for t in tl:
        assert t["due_on"] == TANAM + timedelta(days=t["hst"])


def test_pupuk_npk_berkala_setiap_7_hari():
    tl = protocol.build_timeline(TANAM)
    npk = [t["hst"] for t in tl if t["kode"] == "npk-vegetatif"]
    assert npk == [7, 14, 21, 28, 35, 42]  # jadwal NPK diperpanjang sampai 42 HST (keputusan desain)


def test_pembenah_sebelum_tanam():
    tl = protocol.build_timeline(TANAM)
    pembenah = [t for t in tl if t["kode"] == "pembenah-dasar"]
    assert pembenah and pembenah[0]["due_on"] < TANAM


def test_perubahan_tanggal_tanam_menggeser_semua_kegiatan():
    a = protocol.build_timeline(TANAM)
    b = protocol.build_timeline(TANAM + timedelta(days=5))
    assert all(y["due_on"] - x["due_on"] == timedelta(days=5) for x, y in zip(a, b))


def test_kategori_produk_protokol_valid():
    for langkah in protocol.PROTOKOL:
        if langkah["kategori"]:
            assert langkah["kategori"] in KATEGORI_VALID, langkah["kode"]


def test_hama_penyakit_mengarah_ke_kategori_valid():
    for prob in protocol.PROBLEMS:
        assert prob["kode"] and prob["nama"] and prob["gejala"]
        for kat in prob["kategori"]:
            assert kat in KATEGORI_VALID, f"{prob['kode']} -> {kat}"


def test_herbisida_ada_di_katalog_dan_masalah_gulma():
    assert "herbisida" in KATEGORI_VALID
    assert any(i["kategori"] == "herbisida" for i in catalog.ITEMS)
    assert "gulma" in protocol.PROBLEM_BY_KODE


def test_setiap_hama_punya_produk_di_katalog():
    """Setiap masalah harus punya minimal satu produk bawaan, supaya rekomendasi tidak kosong."""
    for prob in protocol.PROBLEMS:
        ada = [i for i in catalog.ITEMS if i["kategori"] in prob["kategori"]]
        assert ada, f"{prob['kode']} tidak punya produk rekomendasi"


def test_rute_baru_terdaftar_di_aplikasi():
    import main
    rute = {r.path for r in main.app.routes}
    for path in ["/api/products", "/api/my/catalog", "/api/problems", "/api/problems/{kode}",
                 "/api/tasks/{task_id}", "/api/plants/{plant_id}/tasks",
                 "/api/plants/{plant_id}/timeline/tambah-protokol", "/api/plants/{plant_id}/report"]:
        assert path in rute, path


def test_laporan_tidak_bocor_tanpa_login():
    """Rute yang memuat data kebun harus memakai login (dependency current_user)."""
    import main
    for r in main.app.routes:
        if getattr(r, "path", "") in ("/api/plants/{plant_id}/report", "/api/products", "/api/my/catalog"):
            nama_dep = [d.call.__name__ for d in r.dependant.dependencies]
            assert "current_user" in nama_dep, r.path
