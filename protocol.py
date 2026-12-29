"""Protokol baku budidaya cabai rawit dan daftar hama/penyakit/gulma.

Ini panduan umum berdasarkan praktik budidaya yang lazim. Pengguna dapat mengubah
tanggal atau menghapus jadwal. Dosis dan masa henti semprot WAJIB mengikuti label produk.
"""
from datetime import date, timedelta

CROP_TYPE = "Cabai Rawit Merah"

# hst_mulai / hst_selesai: hari setelah tanam (negatif = sebelum tanam)
# interval: jarak antar kegiatan dalam hari (0 = sekali saja)
PROTOKOL = [
    {"kode": "pembenah-dasar", "hst_mulai": -14, "hst_selesai": -14, "interval": 0, "jenis": "pembenah",
     "kategori": "pembenah-tanah", "nama": "Pembenah tanah: kapur/dolomit (sesuai uji pH)",
     "catatan": "Tebar dan campur ke tanah sekitar 2 minggu sebelum tanam."},
    {"kode": "pupuk-dasar", "hst_mulai": 0, "hst_selesai": 0, "interval": 0, "jenis": "pemupukan",
     "kategori": "pembenah-tanah", "nama": "Pupuk dasar saat tanam: kompos/pupuk kandang + SP-36",
     "catatan": "Campur ke lubang tanam sebelum bibit ditanam."},
    {"kode": "npk-vegetatif", "hst_mulai": 7, "hst_selesai": 30, "interval": 7, "jenis": "pemupukan",
     "kategori": "pupuk-vegetatif", "nama": "Kocor NPK 16-16-16 (vegetatif)",
     "catatan": "Melingkar di sekitar perakaran, pagi hari."},
    {"kode": "pupuk-daun-vegetatif", "hst_mulai": 14, "hst_selesai": 35, "interval": 7, "jenis": "pemupukan",
     "kategori": "pupuk-mikro", "nama": "Pupuk daun multi-nutrisi",
     "catatan": "Semprot bagian bawah daun, pagi atau sore."},
    {"kode": "pantau-hama-awal", "hst_mulai": 14, "hst_selesai": 60, "interval": 7, "jenis": "pengamatan",
     "kategori": "", "nama": "Pantau hama: thrips, kutu daun, tungau (bawah daun)",
     "catatan": "Jika ditemukan, buka menu Hama & penyakit untuk rekomendasi."},
    {"kode": "fungisida-pencegahan", "hst_mulai": 21, "hst_selesai": 75, "interval": 10, "jenis": "pencegahan",
     "kategori": "fungisida", "nama": "Fungisida pencegahan (ganti golongan tiap semprot)",
     "catatan": "Rotasi bahan aktif agar hama dan penyakit tidak resisten."},
    {"kode": "peralihan-generatif", "hst_mulai": 30, "hst_selesai": 30, "interval": 0, "jenis": "pemupukan",
     "kategori": "pupuk-generatif", "nama": "Peralihan: kurangi urea, mulai pupuk kalium (NPK 13-0-46 / KNO3)",
     "catatan": "Saat tanaman mulai berbunga."},
    {"kode": "kalium-generatif", "hst_mulai": 35, "hst_selesai": 75, "interval": 7, "jenis": "pemupukan",
     "kategori": "pupuk-generatif", "nama": "Kalium tinggi untuk bunga dan buah (NPK 13-0-46 / KNO3)",
     "catatan": "Ikuti label untuk dosis dan cara aplikasi."},
    {"kode": "kalsium-buah", "hst_mulai": 45, "hst_selesai": 75, "interval": 14, "jenis": "pemupukan",
     "kategori": "pupuk-generatif", "nama": "Kalsium nitrat (cegah busuk ujung buah)",
     "catatan": "Jangan dicampur sulfat atau fosfat dalam satu tangki."},
    {"kode": "insektisida-buah", "hst_mulai": 45, "hst_selesai": 90, "interval": 10, "jenis": "pencegahan",
     "kategori": "insektisida", "nama": "Insektisida pencegahan ulat & lalat buah (rotasi golongan)",
     "catatan": "Semprot sesuai pemantauan. Perhatikan masa henti semprot sebelum panen."},
    {"kode": "pantau-buah", "hst_mulai": 45, "hst_selesai": 100, "interval": 7, "jenis": "pengamatan",
     "kategori": "", "nama": "Pantau buah: lalat buah, busuk buah, antraknosa",
     "catatan": "Catat hasilnya di menu Catatan & pemantauan."},
    {"kode": "panen", "hst_mulai": 70, "hst_selesai": 90, "interval": 7, "jenis": "panen",
     "kategori": "", "nama": "Cek kematangan buah dan panen bertahap",
     "catatan": "Estimasi panen sekitar 75 HST, bisa berbeda tiap varietas dan cuaca."},
]

# Hama, penyakit, dan gulma beserta kategori produk yang biasa dipakai
PROBLEMS = [
    {"kode": "thrips", "nama": "Thrips", "jenis": "hama", "gejala": "Daun keriting, bercak keperakan, ujung daun mengering.",
     "kategori": ["insektisida", "biologis"], "catatan": "Periksa bagian bawah daun."},
    {"kode": "kutu-daun", "nama": "Kutu daun / kutu kebul", "jenis": "hama",
     "gejala": "Daun keriting, lengket (embun madu), bisa menularkan virus.",
     "kategori": ["insektisida", "biologis"], "catatan": "Cabut tanaman yang terserang virus keriting."},
    {"kode": "tungau", "nama": "Tungau", "jenis": "hama", "gejala": "Daun kering kecoklatan, menggulung, bagian bawah berdebu.",
     "kategori": ["akarisida"], "catatan": "Tungau sering tidak terlihat. Periksa dengan lup."},
    {"kode": "ulat-grayak", "nama": "Ulat grayak", "jenis": "hama", "gejala": "Daun berlubang, tinggal tulang daun.",
     "kategori": ["insektisida", "biologis"], "catatan": "Cari ulat di malam hari atau pagi di sekitar tanaman."},
    {"kode": "lalat-buah", "nama": "Lalat buah", "jenis": "hama", "gejala": "Buah berlubang kecil, busuk dari dalam.",
     "kategori": ["insektisida"], "catatan": "Kumpulkan dan musnahkan buah yang rontok."},
    {"kode": "antraknosa", "nama": "Antraknosa", "jenis": "penyakit", "gejala": "Bercak cekung pada buah, buah membusuk.",
     "kategori": ["fungisida"], "catatan": "Sering muncul saat musim hujan."},
    {"kode": "bercak-daun", "nama": "Bercak daun", "jenis": "penyakit", "gejala": "Bercak coklat pada daun, daun gugur.",
     "kategori": ["fungisida"], "catatan": "Buang daun yang terinfeksi."},
    {"kode": "layu-bakteri", "nama": "Layu bakteri", "jenis": "penyakit", "gejala": "Tanaman layu tiba-tiba, batang berair.",
     "kategori": ["bakterisida"],
     "catatan": "Cabut dan musnahkan tanaman terinfeksi. Bakterisida hanya membantu pencegahan."},
    {"kode": "layu-fusarium", "nama": "Layu fusarium", "jenis": "penyakit", "gejala": "Layu dari bagian bawah, pangkal batang membusuk.",
     "kategori": ["biologis", "fungisida"], "catatan": "Gunakan Trichoderma sebagai pencegahan rutin."},
    {"kode": "gulma", "nama": "Gulma (rumput dan teki)", "jenis": "gulma", "gejala": "Gulma bersaing dengan tanaman untuk air dan hara.",
     "kategori": ["herbisida"], "catatan": "Herbisida hanya untuk gulma di luar area tanaman. Hindari terkena tanaman."},
]
PROBLEM_BY_KODE = {p["kode"]: p for p in PROBLEMS}


def build_timeline(planted_on: date):
    """Mengubah protokol menjadi daftar kegiatan bertanggal. Tanpa duplikat."""
    hasil = []
    vistas = set()
    for langkah in PROTOKOL:
        if langkah["interval"] == 0:
            hst_list = [langkah["hst_mulai"]]
        else:
            hst_list = list(range(langkah["hst_mulai"], langkah["hst_selesai"] + 1, langkah["interval"]))
        for hst in hst_list:
            kunci = (langkah["kode"], hst)
            if kunci in vistas:
                continue
            vistas.add(kunci)
            hasil.append({
                "kode": langkah["kode"],
                "hst": hst,
                "due_on": planted_on + timedelta(days=hst),
                "jenis": langkah["jenis"],
                "kategori": langkah["kategori"],
                "nama": langkah["nama"],
                "catatan": langkah["catatan"],
            })
    hasil.sort(key=lambda x: (x["due_on"], x["kode"]))
    return hasil
