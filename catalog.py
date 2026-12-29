"""Katalog pupuk, pestisida, dan panduan fase tanam (data statis, tanpa database).

Catatan penting:
- Ini panduan umum. Dosis, cara aplikasi, dan masa henti semprot (PHI) WAJIB mengikuti label
  produk yang Anda beli dan nomor pendaftaran resmi.
- Bahan aktif di sini adalah nama umum yang sering dipakai. Sebelum membeli, cek label.
"""
from fastapi import APIRouter, HTTPException, Query

router = APIRouter()

KATEGORI = [
    {"id": "pembenah-tanah", "nama": "Pembenah tanah", "grup": "Tanah", "ikon": "🪨"},
    {"id": "pupuk-vegetatif", "nama": "Pupuk vegetatif", "grup": "Pupuk", "ikon": "🌿"},
    {"id": "pupuk-generatif", "nama": "Pupuk generatif", "grup": "Pupuk", "ikon": "🌸"},
    {"id": "pupuk-mikro", "nama": "Pupuk daun & mikro", "grup": "Pupuk", "ikon": "💧"},
    {"id": "insektisida", "nama": "Insektisida", "grup": "Pestisida", "ikon": "🐛"},
    {"id": "fungisida", "nama": "Fungisida", "grup": "Pestisida", "ikon": "🍄"},
    {"id": "bakterisida", "nama": "Bakterisida", "grup": "Pestisida", "ikon": "🦠"},
    {"id": "akarisida", "nama": "Akarisida", "grup": "Pestisida", "ikon": "🕷️"},
    {"id": "biologis", "nama": "Pengendalian hayati", "grup": "Pestisida", "ikon": "🧫"},
    {"id": "herbisida", "nama": "Herbisida", "grup": "Pestisida", "ikon": "🌾"},
]

ITEMS = [
    # ---------- Pembenah tanah ----------
    {"id": "dolomit", "kategori": "pembenah-tanah", "nama": "Dolomit", "bahan_aktif": ["Kalsium & magnesium karbonat"],
     "fase": ["Persiapan lahan"], "kegunaan": "Menaikkan pH tanah yang terlalu asam dan menambah magnesium.",
     "catatan": "Ditebar dan dicampur ke tanah 2–4 minggu sebelum tanam. Jangan dicampur langsung dengan urea."},
    {"id": "kapur-pertanian", "kategori": "pembenah-tanah", "nama": "Kapur pertanian (kalsit)", "bahan_aktif": ["Kalsium karbonat"],
     "fase": ["Persiapan lahan"], "kegunaan": "Menetralkan keasaman tanah dan menambah kalsium.",
     "catatan": "Ikuti hasil uji pH tanah. Tidak perlu jika pH sudah netral."},
    {"id": "kompos", "kategori": "pembenah-tanah", "nama": "Kompos", "bahan_aktif": ["Bahan organik"],
     "fase": ["Persiapan lahan", "Vegetatif"], "kegunaan": "Memperbaiki struktur tanah, menahan air, dan menyediakan hara perlahan.",
     "catatan": "Pastikan sudah matang (tidak panas dan berbau tanah). Kompos mentah bisa memicu jamur."},
    {"id": "pupuk-kandang", "kategori": "pembenah-tanah", "nama": "Pupuk kandang (sapi/ayam)", "bahan_aktif": ["Bahan organik, N, P, K rendah"],
     "fase": ["Persiapan lahan"], "kegunaan": "Sumber bahan organik dan hara mikro.",
     "catatan": "Gunakan yang sudah matang. Pupuk kandang ayam lebih pekat, jadi dosisnya lebih sedikit."},
    {"id": "biochar", "kategori": "pembenah-tanah", "nama": "Biochar", "bahan_aktif": ["Arang hayati"],
     "fase": ["Persiapan lahan"], "kegunaan": "Menahan air dan hara, serta menjadi rumah bagi mikroba tanah.",
     "catatan": "Sebaiknya dicampur dulu dengan kompos sebelum ditebar."},
    {"id": "asam-humat", "kategori": "pembenah-tanah", "nama": "Asam humat / humat cair", "bahan_aktif": ["Asam humat dan fulvat"],
     "fase": ["Vegetatif", "Generatif"], "kegunaan": "Membantu akar menyerap hara dan memperbaiki kesuburan tanah.",
     "catatan": "Tidak menggantikan pupuk utama. Berikan sebagai tambahan."},
    {"id": "trichoderma", "kategori": "pembenah-tanah", "nama": "Trichoderma (pupuk hayati tanah)", "bahan_aktif": ["Trichoderma harzianum"],
     "fase": ["Persiapan lahan", "Vegetatif"], "kegunaan": "Jamur baik yang melawan penyakit akar seperti layu dan busuk pangkal batang.",
     "catatan": "Simpan di tempat teduh. Jangan dicampur dengan fungisida kimia."},

    # ---------- Pupuk vegetatif ----------
    {"id": "urea", "kategori": "pupuk-vegetatif", "nama": "Urea", "bahan_aktif": ["N 46%"],
     "fase": ["Vegetatif"], "kegunaan": "Mendorong pertumbuhan daun dan batang.",
     "catatan": "Terlalu banyak membuat daun lebat tetapi bunga sedikit. Kurangi saat mulai berbunga."},
    {"id": "za", "kategori": "pupuk-vegetatif", "nama": "ZA (amonium sulfat)", "bahan_aktif": ["N 21%", "S 24%"],
     "fase": ["Vegetatif"], "kegunaan": "Nitrogen dan belerang untuk pertumbuhan daun yang sehat.",
     "catatan": "Lebih aman untuk tanah yang sudah sering diberi kapur."},
    {"id": "npk-16-16-16", "kategori": "pupuk-vegetatif", "nama": "NPK 16-16-16", "bahan_aktif": ["N 16%", "P2O5 16%", "K2O 16%"],
     "fase": ["Vegetatif", "Generatif awal"], "kegunaan": "Pupuk seimbang untuk pertumbuhan awal.",
     "catatan": "Cocok sebagai pupuk dasar. Diberikan melingkar di sekitar perakaran."},
    {"id": "sp-36", "kategori": "pupuk-vegetatif", "nama": "SP-36", "bahan_aktif": ["P2O5 36%"],
     "fase": ["Persiapan lahan", "Vegetatif"], "kegunaan": "Membantu perakaran kuat dan pembentukan bunga.",
     "catatan": "Fosfat sulit bergerak di tanah, jadi tebar dekat perakaran saat tanam."},
    {"id": "kcl", "kategori": "pupuk-vegetatif", "nama": "KCl (kalium klorida)", "bahan_aktif": ["K2O 60%"],
     "fase": ["Generatif awal", "Generatif"], "kegunaan": "Kalium untuk pembentukan buah dan kekuatan batang.",
     "catatan": "Hindari untuk tanaman yang sensitif klorida. Pilih KNO3 bila perlu."},

    # ---------- Pupuk generatif ----------
    {"id": "npk-13-0-46", "kategori": "pupuk-generatif", "nama": "NPK 13-0-46 (kalium tinggi)", "bahan_aktif": ["N 13%", "K2O 46%"],
     "fase": ["Generatif awal", "Generatif"], "kegunaan": "Kalium tinggi untuk bunga, buah, dan kualitas hasil.",
     "catatan": "Cocok saat tanaman mulai berbunga sampai panen."},
    {"id": "kno3", "kategori": "pupuk-generatif", "nama": "KNO3 (kalium nitrat)", "bahan_aktif": ["N 13%", "K2O 46%"],
     "fase": ["Generatif awal", "Generatif"], "kegunaan": "Kalium dan nitrogen yang cepat diserap daun dan akar.",
     "catatan": "Bisa diberikan lewat tanah atau disemprot daun, sesuai label."},
    {"id": "mkp", "kategori": "pupuk-generatif", "nama": "MKP (monokalium fosfat)", "bahan_aktif": ["P2O5 52%", "K2O 34%"],
     "fase": ["Generatif awal", "Generatif"], "kegunaan": "Fosfor dan kalium untuk pembungaan dan pengisian buah.",
     "catatan": "Sering dipakai sebagai pupuk daun. Hindari pencampuran dengan kalsium."},
    {"id": "kalsium-nitrat", "kategori": "pupuk-generatif", "nama": "Kalsium nitrat", "bahan_aktif": ["N 15,5%", "Ca 19%"],
     "fase": ["Generatif"], "kegunaan": "Kalsium untuk mencegah buah busuk ujung (busuk buah).",
     "catatan": "Jangan dicampur dengan sulfat atau fosfat dalam satu tangki semprot."},

    # ---------- Pupuk daun & mikro ----------
    {"id": "pupuk-daun-multi", "kategori": "pupuk-mikro", "nama": "Pupuk daun multi-nutrisi (contoh: Gandasil B)", "bahan_aktif": ["N, P, K, dan unsur mikro"],
     "fase": ["Vegetatif", "Generatif"], "kegunaan": "Menguatkan bunga dan membantu pembentukan buah.",
     "catatan": "Semprot bagian bawah daun pada pagi atau sore hari. Ikuti label."},
    {"id": "mikro-fe-mn-zn", "kategori": "pupuk-mikro", "nama": "Pupuk mikro (Fe, Mn, Zn, B, Cu, Mo)", "bahan_aktif": ["Besi, mangan, seng, boron, tembaga, molibdenum"],
     "fase": ["Vegetatif", "Generatif"], "kegunaan": "Mencegah daun pucat dan bunga rontok karena kekurangan unsur mikro.",
     "catatan": "Kelebihan mikro juga merugikan. Gunakan sesuai label atau hasil uji tanah."},
    {"id": "asam-amino", "kategori": "pupuk-mikro", "nama": "Asam amino (pupuk daun)", "bahan_aktif": ["Asam amino"],
     "fase": ["Vegetatif", "Generatif"], "kegunaan": "Membantu tanaman pulih setelah stres (kekeringan, hujan lebat, cuaca panas).",
     "catatan": "Bukan pengganti pupuk utama."},

    # ---------- Insektisida ----------
    {"id": "abamektin", "kategori": "insektisida", "nama": "Abamektin", "bahan_aktif": ["Abamektin"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Thrips", "Ulat", "Tungau"],
     "kegunaan": "Membunuh serangga dan tungau kecil di daun.",
     "catatan": "Ganti jenis bahan aktif setiap pergantian semprot agar tidak resisten."},
    {"id": "emamektin-benzoat", "kategori": "insektisida", "nama": "Emamektin benzoat", "bahan_aktif": ["Emamektin benzoat"],
     "fase": ["Generatif"], "sasaran": ["Ulat grayak", "Ulat buah"],
     "kegunaan": "Mengendalikan ulat yang merusak daun dan buah.",
     "catatan": "Perhatikan masa henti semprot sebelum panen."},
    {"id": "spinetoram", "kategori": "insektisida", "nama": "Spinetoram", "bahan_aktif": ["Spinetoram"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Thrips", "Ulat"],
     "kegunaan": "Mengendalikan thrips dan ulat dengan dampak lebih kecil ke musuh alami.",
     "catatan": "Gunakan bergantian dengan bahan aktif lain."},
    {"id": "lambda-sihalotrin", "kategori": "insektisida", "nama": "Lamda-sihalotrin", "bahan_aktif": ["Lamda-sihalotrin"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Ulat", "Kutu", "Lalat buah"],
     "kegunaan": "Insektisida spektrum luas untuk berbagai serangga.",
     "catatan": "Sangat beracun untuk ikan dan lebah. Jangan disemprot saat tanaman berbunga ramai."},
    {"id": "imidakloprid", "kategori": "insektisida", "nama": "Imidakloprid", "bahan_aktif": ["Imidakloprid"],
     "fase": ["Vegetatif"], "sasaran": ["Kutu daun", "Kutu kebul", "Thrips"],
     "kegunaan": "Mengendalikan kutu penular virus. Sering diberikan lewat tanah atau semprot.",
     "catatan": "Berbahaya bagi lebah. Jangan disemprot saat tanaman sedang berbunga."},
    {"id": "klorantraniliprol", "kategori": "insektisida", "nama": "Klorantraniliprol", "bahan_aktif": ["Klorantraniliprol"],
     "fase": ["Generatif"], "sasaran": ["Ulat buah", "Ulat grayak"],
     "kegunaan": "Mengendalikan ulat dengan daya tahan lebih lama.",
     "catatan": "Gunakan sesuai label dan jangan berlebihan."},

    # ---------- Fungisida ----------
    {"id": "mankozeb", "kategori": "fungisida", "nama": "Mankozeb", "bahan_aktif": ["Mankozeb"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Bercak daun", "Busuk daun", "Antraknosa"],
     "kegunaan": "Fungisida pencegahan untuk penyakit daun dan buah.",
     "catatan": "Lebih efektif sebagai pencegahan, sebelum penyakit muncul."},
    {"id": "difenokonazol", "kategori": "fungisida", "nama": "Difenokonazol", "bahan_aktif": ["Difenokonazol"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Antraknosa", "Bercak daun", "Busuk buah"],
     "kegunaan": "Fungisida sistemik untuk penyakit jamur pada daun dan buah.",
     "catatan": "Gunakan bergantian dengan fungisida dari golongan lain."},
    {"id": "azoksistrobin", "kategori": "fungisida", "nama": "Azoksistrobin", "bahan_aktif": ["Azoksistrobin"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Busuk daun", "Bercak daun", "Embun tepung"],
     "kegunaan": "Mencegah penyakit jamur baru menyebar.",
     "catatan": "Gunakan bergantian untuk mencegah resistensi."},
    {"id": "tebukonazol", "kategori": "fungisida", "nama": "Tebukonazol", "bahan_aktif": ["Tebukonazol"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Antraknosa", "Layu fusarium (pencegahan)"],
     "kegunaan": "Fungisida sistemik untuk menahan jamur di jaringan tanaman.",
     "catatan": "Perhatikan masa henti semprot."},
    {"id": "klorotalonil", "kategori": "fungisida", "nama": "Klorotalonil", "bahan_aktif": ["Klorotalonil"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Bercak daun", "Busuk daun"],
     "kegunaan": "Fungisida kontak untuk pencegahan.",
     "catatan": "Semprot merata sampai basah pada permukaan daun."},

    # ---------- Bakterisida ----------
    {"id": "tembaga-hidroksida", "kategori": "bakterisida", "nama": "Tembaga hidroksida", "bahan_aktif": ["Tembaga hidroksida"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Bakteri daun", "Busuk bakteri"],
     "kegunaan": "Menahan penyebaran penyakit bakteri pada daun dan batang.",
     "catatan": "Penggunaan berulang bisa menumpuk tembaga di tanah. Gunakan secukupnya."},
    {"id": "streptomisin", "kategori": "bakterisida", "nama": "Streptomisin sulfat", "bahan_aktif": ["Streptomisin sulfat"],
     "fase": ["Vegetatif"], "sasaran": ["Layu bakteri (pencegahan)", "Bakteri daun"],
     "kegunaan": "Antibiotik untuk penyakit bakteri pada tanaman.",
     "catatan": "Gunakan hanya jika label mencantumkan sasaran Anda. Jangan berlebihan karena resistensi."},

    # ---------- Akarisida ----------
    {"id": "propargit", "kategori": "akarisida", "nama": "Propargit", "bahan_aktif": ["Propargit"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Tungau kuning", "Tungau merah"],
     "kegunaan": "Membasmi tungau yang membuat daun kering dan keriting.",
     "catatan": "Semprot bagian bawah daun tempat tungau berkumpul."},
    {"id": "bifenazat", "kategori": "akarisida", "nama": "Bifenazat", "bahan_aktif": ["Bifenazat"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Tungau"],
     "kegunaan": "Akarisida untuk populasi tungau yang meningkat.",
     "catatan": "Ulangi sesuai label jika serangan masih ada."},

    # ---------- Herbisida ----------
    {"id": "glifosat", "kategori": "herbisida", "nama": "Glifosat", "bahan_aktif": ["Glifosat"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Gulma berdaun lebar dan rumput"],
     "kegunaan": "Membasmi gulma di sekitar tanaman, bukan untuk area tanaman yang sedang tumbuh.",
     "catatan": "Semprot dengan pelindung diri, terlindung dari angin, dan jauhkan dari daun tanaman cabai."},

    # ---------- Pengendalian hayati ----------
    {"id": "beauveria", "kategori": "biologis", "nama": "Beauveria bassiana", "bahan_aktif": ["Jamur entomopatogen"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Kutu daun", "Thrips", "Ulat"],
     "kegunaan": "Jamur yang menginfeksi serangga hama.",
     "catatan": "Semprot sore hari. Jangan dicampur fungisida kimia."},
    {"id": "metarhizium", "kategori": "biologis", "nama": "Metarhizium anisopliae", "bahan_aktif": ["Jamur entomopatogen"],
     "fase": ["Vegetatif"], "sasaran": ["Ulat tanah", "Kumbang"],
     "kegunaan": "Jamur untuk hama yang hidup di dalam tanah.",
     "catatan": "Berikan saat tanah lembap."},
    {"id": "bacillus-thuringiensis", "kategori": "biologis", "nama": "Bacillus thuringiensis (Bt)", "bahan_aktif": ["Bakteri Bt"],
     "fase": ["Vegetatif", "Generatif"], "sasaran": ["Ulat grayak", "Ulat buah"],
     "kegunaan": "Bakteri yang meracuni ulat saat memakan daun.",
     "catatan": "Hanya bekerja pada ulat yang makan. Semprot saat ulat masih kecil."},
    {"id": "trichoderma-cair", "kategori": "biologis", "nama": "Trichoderma cair (penyiraman)", "bahan_aktif": ["Trichoderma spp."],
     "fase": ["Vegetatif"], "sasaran": ["Layu fusarium", "Busuk pangkal batang"],
     "kegunaan": "Disiram ke tanah untuk melindungi akar dari jamur penyebab penyakit.",
     "catatan": "Lakukan rutin sesuai label."},
]

FASE = [
    {"id": "vegetatif-awal", "nama": "Vegetatif awal", "rentang": "0–30 HST",
     "fokus": "Akar dan daun", "nutrisi": "NPK seimbang, urea secukupnya, pupuk dasar",
     "waspada": ["Kutu daun", "Layu penyakit akar", "Ulat tanah"]},
    {"id": "vegetatif-lanjut", "nama": "Vegetatif lanjut dan pembungaan", "rentang": "30–45 HST",
     "fokus": "Batang kuat dan mulai berbunga", "nutrisi": "Kurangi urea, tambah fosfat dan kalium",
     "waspada": ["Thrips", "Tungau", "Bercak daun"]},
    {"id": "generatif", "nama": "Generatif (buah)", "rentang": "45 HST sampai panen",
     "fokus": "Pembentukan dan pengisian buah", "nutrisi": "Kalium tinggi, kalsium, pupuk daun mikro",
     "waspada": ["Ulat buah", "Lalat buah", "Antraknosa", "Busuk buah"]},
]

_KAT_IDS = {k["id"] for k in KATEGORI}


def _filter(kategori: str | None, q: str | None):
    items = ITEMS
    if kategori:
        items = [i for i in items if i["kategori"] == kategori]
    if q:
        needle = q.strip().lower()
        items = [i for i in items if needle in (i["nama"] + " " + " ".join(i["bahan_aktif"])
                                               + " " + " ".join(i.get("sasaran", []))
                                               + " " + i["kegunaan"]).lower()]
    return items


@router.get("/api/catalog/kategori")
def list_kategori():
    return {"kategori": KATEGORI}


@router.get("/api/catalog")
def list_catalog(kategori: str | None = Query(default=None, max_length=40),
                 q: str | None = Query(default=None, max_length=80)):
    if kategori and kategori not in _KAT_IDS:
        raise HTTPException(404, "Kategori tidak dikenal.")
    items = _filter(kategori, q)
    return {"total": len(items), "items": items}


@router.get("/api/catalog/fase")
def list_fase():
    return {"fase": FASE}


@router.get("/api/catalog/{item_id}")
def get_item(item_id: str):
    for item in ITEMS:
        if item["id"] == item_id:
            return item
    raise HTTPException(404, "Item tidak ditemukan.")
