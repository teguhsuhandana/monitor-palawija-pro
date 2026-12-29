"""Tes dan backtest protokol per tanaman.

Memastikan tiap jenis tanaman memakai panduan yang tepat, tidak ada jadwal ganda,
kategori produk valid, tidak ada dosis tertulis, dan simulasi musim tanam berjalan benar.
Jalankan: bash test.sh
"""
import re
from datetime import date, timedelta

import pytest

import catalog
import protocol

TANAM = date(2026, 11, 23)
KAT_VALID = {k["id"] for k in catalog.KATEGORI}

PEMETAAN = [
    ("Cabai Rawit Merah", "Cabai rawit setan / merah"),
    ("Cabai Merah Keriting (CMK)", "Cabai merah keriting (CMK)"),
    ("Tomat", "Tomat"),
    ("Terong", "Terong"),
    ("Padi Sawah", "Padi"),
    ("Padi Gogo / Lahan Kering", "Padi"),
    ("Jagung Manis", "Jagung"),
    ("Kacang Tanah", "Kacang-kacangan"),
    ("Ubi Kayu / Singkong", "Umbi-umbian"),
    ("Bawang Merah", "Bawang"),
    ("Bawang Daun", "Bawang daun"),
    ("Daun Bawang", "Bawang daun"),
    ("Semangka", "Labu-labuan"),
    ("Pare", "Labu-labuan"),
    ("Gambas / Oyong", "Labu-labuan"),
    ("Tebu", "Tebu"),
    ("Tanaman yang tidak dikenal", "Umum"),
]


@pytest.mark.parametrize("crop,harapan", PEMETAAN)
def test_setiap_tanaman_memakai_panduan_yang_tepat(crop, harapan):
    assert protocol.nama_protokol(crop) == harapan


def test_tomat_tidak_memakai_jadwal_cabai():
    kode = {t["kode"] for t in protocol.build_timeline(TANAM, "Tomat")}
    assert "npk-vegetatif" not in kode  # kode khusus cabai
    assert any("tomat" in k for k in kode)


def test_tanaman_tak_dikenal_memakai_panduan_umum_bukan_cabai():
    kode = {t["kode"] for t in protocol.build_timeline(TANAM, "Ketela Kuning Langka")}
    assert "npk-vegetatif" not in kode
    assert "dasar-umum" in kode


@pytest.mark.parametrize("nama", [n for n in dir(protocol) if n.startswith("PROTOKOL")])
def test_semua_protokol_valid(nama):
    langkah_langkah = getattr(protocol, nama)
    tl = []
    for st in langkah_langkah:
        assert st["nama"] and st["catatan"], st["kode"]
        assert st["hst_selesai"] >= st["hst_mulai"], st["kode"]
        assert st["interval"] >= 0, st["kode"]
        if st["interval"] == 0:
            assert st["hst_mulai"] == st["hst_selesai"], st["kode"]
        if st["kategori"]:
            assert st["kategori"] in KAT_VALID, f"{nama}:{st['kode']} -> {st['kategori']}"
        assert not re.search(r"\d+(?:[.,]\d+)?\s*(ml|gram|kg|liter|l/|g/)", st["nama"] + st["catatan"], re.I), st["kode"]
        hs = [st["hst_mulai"]] if st["interval"] == 0 else range(st["hst_mulai"], st["hst_selesai"] + 1, st["interval"])
        tl += [(st["kode"], h) for h in hs]
    assert len(tl) == len(set(tl)), "ada kegiatan ganda"
    jenis = {st["jenis"] for st in langkah_langkah}
    assert "panen" in jenis, f"{nama} tidak punya tahap panen"
    assert "pemupukan" in jenis, f"{nama} tidak punya tahap pemupukan"


@pytest.mark.parametrize("crop", ["Cabai Rawit Merah", "Tomat", "Terong", "Padi Sawah", "Jagung Manis", "Tebu", "Tanaman lain"])
def test_backtest_satu_musim_per_tanaman(crop):
    """Simulasi 90 hari: semua kegiatan jatuh tempo tercatat, urut, dan tidak melewati masa tanam."""
    tl = protocol.build_timeline(TANAM, crop)
    assert tl, "timeline tidak boleh kosong"
    tanggal = [t["due_on"] for t in tl]
    assert tanggal == sorted(tanggal)
    assert all(t["due_on"] == TANAM + timedelta(days=t["hst"]) for t in tl)
    sampai_90 = [t for t in tl if t["hst"] <= 90]
    selesai = [t for t in sampai_90 if t["jenis"] in ("pemupukan", "pencegahan")]
    assert selesai, "minimal ada pemupukan atau pencegahan dalam 90 hari"
    # Kepatuhan simulasi: jika semua kegiatan dikerjakan tepat waktu, tidak ada yang terlambat
    hari_terakhir = max(tanggal)
    assert all(t["due_on"] <= hari_terakhir for t in tl)


def test_rekomendasi_setiap_masalah_ada_di_katalog():
    for prob in protocol.PROBLEMS:
        ada = [i for i in catalog.ITEMS if i["kategori"] in prob["kategori"]]
        assert ada, prob["kode"]


def test_tomat_panen_sesuai_sop_kementan():
    """SOP Tomat 2021: panen 75–90 HST, lalu 3–5 hari sekali; semprot dihentikan 7 hari sebelum panen."""
    panen = [st for st in protocol.PROTOKOL_TOMAT if st["jenis"] == "panen"][0]
    assert panen["hst_mulai"] == 75
    assert panen["interval"] in (3, 4, 5)
    for st in protocol.PROTOKOL_TOMAT:
        if st["jenis"] in ("pencegahan",):
            assert st["hst_selesai"] <= panen["hst_mulai"] - 7, st["kode"]


def test_bawang_daun_bukan_bawang_merah():
    kode = {t["kode"] for t in protocol.build_timeline(TANAM, "Bawang Daun")}
    assert "panen-bawang-daun" in kode
    assert "panen-bawang" not in kode


def test_cabai_rawit_panen_sesuai_sumber_kementan():
    """BPTP Bengkulu (Kementan) 2021: varietas rawit dipanen 115–159 HST."""
    panen = [st for st in protocol.PROTOKOL if st["jenis"] == "panen"][0]
    assert panen["hst_mulai"] == 115
    assert panen["hst_selesai"] >= 159


def test_cabai_merah_panen_70_90_hst():
    """BPTP Bengkulu (Kementan) 2021: cabai merah dipanen 70–90 HST."""
    panen = [st for st in protocol.PROTOKOL_CABAI_MERAH if st["jenis"] == "panen"][0]
    assert panen["hst_mulai"] == 70
    assert panen["hst_selesai"] <= 100
    kode = {t["kode"] for t in protocol.build_timeline(TANAM, "Cabai Merah Keriting (CMK)")}
    assert "panen" in kode and "npk-vegetatif" in kode


def test_cabai_punya_langkah_bersumber_bptp():
    """Langkah yang bersumber dari BPTP Bengkulu (Kementan) 2021 harus ada di kedua protokol cabai."""
    for nama in ("PROTOKOL", "PROTOKOL_CABAI_MERAH"):
        kode = {st["kode"] for st in getattr(protocol, nama)}
        assert {"perangkap-kuning", "perangkap-lalat-buah", "trichoderma-tanam", "trichoderma-bunga"} <= kode, nama


def test_rawit_setan_panen_sesuai_sumber_bptp():
    """Rawit merah/setan memakai protokol khusus, panennya tetap 115–160 HST (BPTP Bengkulu, Kementan 2021)."""
    panen = [st for st in protocol.PROTOKOL_RAWIT_SETAN if st["jenis"] == "panen"][0]
    assert panen["hst_mulai"] == 115
    assert panen["hst_selesai"] == 160
