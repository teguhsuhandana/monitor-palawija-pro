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
PROBLEMS.extend([{'kode': 'ulat-buah', 'nama': 'Ulat buah & Penggerek polong (Helicoverpa / Maruca)', 'jenis': 'hama', 'gejala': 'Lubang gerekan pada buah cabai, tomat, terong, atau polong kedelai disertai kotoran dan busuk basah.', 'kategori': ['insektisida', 'biologis'], 'catatan': 'Petik dan musnahkan buah berlubang agar ulat tidak berpindah.'}, {'kode': 'penggorok-daun', 'nama': 'Lalat penggorok daun / Grandong (Liriomyza)', 'jenis': 'hama', 'gejala': 'Alur liang korokan putih berkelok-kelok seperti batik pada daun bawang merah, tomat, cabai, dan melon.', 'kategori': ['insektisida'], 'catatan': 'Gunakan insektisida translaminar (abamektin/spinetoram) agar menembus jaringan daun.'}, {'kode': 'oteng-oteng', 'nama': 'Kumbang daun / Oteng-oteng & Epilachna', 'jenis': 'hama', 'gejala': 'Daun semangka, melon, mentimun, atau terong berlubang bulat seperti jaring dimakan kumbang berbintik.', 'kategori': ['insektisida'], 'catatan': 'Sangat merusak pada fase bibit muda. Lindungi pangkal akar dari larva kumbang.'}, {'kode': 'hama-tanah', 'nama': 'Orong-orong, Uret (Lundi) & Ulat tanah', 'jenis': 'hama', 'gejala': 'Batang bibit muda terpotong rata di permukaan tanah atau akar tebu/palawija putus dimakan larva di tanah.', 'kategori': ['insektisida', 'biologis'], 'catatan': 'Gunakan insektisida tabur (granul) di lubang tanam atau jamur Metarhizium.'}, {'kode': 'wereng-padi', 'nama': 'Wereng Batang Coklat (WBC) & Wereng Hijau (Padi)', 'jenis': 'hama', 'gejala': 'Pangkal batang padi menghitam, tanaman menguning dan mengering mendadak seperti terbakar (hopperburn).', 'kategori': ['insektisida', 'biologis'], 'catatan': 'Keringkan sawah sementara dan arahkan semprotan tepat ke pangkal batang padi.'}, {'kode': 'penggerek-batang-padi', 'nama': 'Penggerek Batang Padi (Sundep & Beluk)', 'jenis': 'hama', 'gejala': 'Pucuk daun tengah mati kering mudah dicabut (sundep), atau malai keluar tegak putih hampa (beluk).', 'kategori': ['insektisida'], 'catatan': 'Gunakan insektisida sistemik tabur atau semprot saat ngengat putih mulai banyak terbang.'}, {'kode': 'walang-sangit', 'nama': 'Walang sangit & Kepik hijau (Padi & Kedelai)', 'jenis': 'hama', 'gejala': 'Bulir padi saat fase masak susu menjadi hampa, mengapur, atau berbintik hitam; polong kedelai kempis.', 'kategori': ['insektisida'], 'catatan': 'Kendalikan gulma di pematang sawah dan semprot saat padi fase matang susu.'}, {'kode': 'pelipat-daun-padi', 'nama': 'Hama Putih Palsu / Pelipat Daun & Ganjur (Padi)', 'jenis': 'hama', 'gejala': 'Daun padi terlipat memanjang dan putih transparan dimakan ulat, atau anakan membentuk puru (ganjur).', 'kategori': ['insektisida', 'biologis'], 'catatan': 'Hindari pemupukan Nitrogen (Urea) berlebihan karena memicu serangan hama daun.'}, {'kode': 'keong-mas', 'nama': 'Keong mas (Padi sawah)', 'jenis': 'hama', 'gejala': 'Bibit padi muda (0-15 HST) hilang terpotong di bawah air, ditemukan kelompok telur merah muda di batang.', 'kategori': ['insektisida'], 'catatan': 'Kurangi genangan air sawah, pasang saringan di pintu air, dan ambil telur keong.'}, {'kode': 'tikus-sawah', 'nama': 'Tikus sawah (Padi, Jagung & Tebu)', 'jenis': 'hama', 'gejala': 'Batang padi/jagung terpotong miring 45 derajat dari tengah petakan; batang tebu berlubang di pangkal.', 'kategori': ['insektisida'], 'catatan': 'Lakukan gropyokan serentak, sanitasi pematang, dan pasang umpan beracun di lubang aktif.'}, {'kode': 'ulat-faw-jagung', 'nama': 'Ulat Grayak Frugiperda / FAW (Jagung)', 'jenis': 'hama', 'gejala': 'Lubang gerekan lebar pada pucuk daun muda jagung disertai kotoran kasar seperti serbuk gergaji.', 'kategori': ['insektisida', 'biologis'], 'catatan': 'Semprotkan insektisida langsung ke dalam corong pucuk jagung pada pagi/sore hari.'}, {'kode': 'penggerek-tebu', 'nama': 'Penggerek Pucuk & Penggerek Batang (Tebu)', 'jenis': 'hama', 'gejala': 'Daun pucuk tebu berlubang melintang simetris lalu mengering (mati puser), ruas batang berlubang kemerahan.', 'kategori': ['insektisida', 'biologis'], 'catatan': 'Gunakan bibit sehat bebas gerekan dan aplikasikan insektisida sistemik.'}, {'kode': 'busuk-phytophthora', 'nama': 'Busuk daun, Busuk buah & Busuk batang Phytophthora', 'jenis': 'penyakit', 'gejala': 'Bercak basah kehitaman meluas cepat pada daun, pangkal batang menghitam, atau buah busuk berjamur putih.', 'kategori': ['fungisida'], 'catatan': 'Cepat menyebar saat hujan. Gunakan fungisida khusus Oomycetes (dimetomorf/metalaksil).'}, {'kode': 'embun-bulu-tepung', 'nama': 'Embun bulu (Downy) & Embun tepung (Powdery Mildew)', 'jenis': 'penyakit', 'gejala': 'Bercak kuning bersudut di atas daun dengan lapisan ungu/abu di bawahnya, atau lapisan tepung putih pada melon/semangka.', 'kategori': ['fungisida'], 'catatan': 'Atur jarak tanam agar sirkulasi udara lancar dan rotasi fungisida spesifik.'}, {'kode': 'virus-kuning-gemini', 'nama': 'Virus Kuning (Gemini) & Mosaik Keriting (CMV)', 'jenis': 'penyakit', 'gejala': 'Daun muda menguning cerah dengan tulang daun hijau menebal, daun mengecil keriting, tanaman kerdil.', 'kategori': ['insektisida', 'pupuk-mikro'], 'catatan': 'Virus tidak ada obatnya. Kendalikan kutu kebul/kutu daun penularnya dan kuatkan tanaman.'}, {'kode': 'busuk-ujung-buah', 'nama': 'Busuk ujung buah (Blossom End Rot - Kurang Kalsium)', 'jenis': 'penyakit', 'gejala': 'Ujung bawah buah tomat, cabai, atau semangka melekuk mengering coklat kehitaman tanpa serangan ulat.', 'kategori': ['pupuk-generatif', 'pupuk-mikro'], 'catatan': 'Semprot atau kocor pupuk Kalsium Nitrat / Kalsium Boron dan jaga kelembapan tanah stabil.'}, {'kode': 'blas-padi', 'nama': 'Penyakit Blas Daun & Blas Leher Malai (Padi)', 'jenis': 'penyakit', 'gejala': 'Bercak belah ketupat abu-abu pada daun, atau leher malai membusuk kehitaman dan patah (potong leher).', 'kategori': ['fungisida', 'pupuk-mikro'], 'catatan': 'Kurangi dosis Urea saat cuaca lembap, tambah Kalium & Silika, serta semprot fungisida blas.'}, {'kode': 'kresek-padi', 'nama': 'Hawar Daun Bakteri / Kresek (Padi)', 'jenis': 'penyakit', 'gejala': 'Garis basah kekuningan dari tepi/ujung daun padi lalu mengering putih keabu-abuan seperti terbakar.', 'kategori': ['bakterisida', 'biologis'], 'catatan': 'Hindari Urea berlebihan dan genangan terus-menerus; gunakan bakterisida tembaga/antibiotik.'}, {'kode': 'hawar-pelepah-padi', 'nama': 'Hawar Pelepah & Busuk Batang (Rhizoctonia - Padi)', 'jenis': 'penyakit', 'gejala': 'Bercak oval besar abu-abu kehijauan bertepi coklat pada pelepah dekat permukaan air, padi mudah rebah.', 'kategori': ['fungisida'], 'catatan': 'Atur jarak tanam (jajar legowo) agar sinar matahari masuk ke pangkal batang.'}, {'kode': 'tungro-padi', 'nama': 'Penyakit Virus Tungro (Padi)', 'jenis': 'penyakit', 'gejala': 'Tanaman padi kerdil, daun berubah kuning hingga oranye kemerahan dari ujung daun, anakan sedikit.', 'kategori': ['insektisida'], 'catatan': 'Kendalikan wereng hijau penular virus tungro dan benamkan rumpun yang terinfeksi berat.'}, {'kode': 'asem-aseman-padi', 'nama': 'Asem-aseman / Defisiensi Zinc & Keracunan Besi (Padi)', 'jenis': 'penyakit', 'gejala': 'Pertumbuhan padi terhambat, daun tua berbercak coklat karat, akar berwarna hitam/merah dan bau busuk.', 'kategori': ['pupuk-mikro', 'pembenah-tanah'], 'catatan': 'Keringkan sawah beberapa hari untuk aerasi tanah, lalu berikan pupuk mikro Zinc dan asam humat.'}, {'kode': 'bulai-jagung', 'nama': 'Penyakit Bulai Jagung (Downy Mildew)', 'jenis': 'penyakit', 'gejala': 'Garis putih kekuningan sejajar tulang daun sejak muda, bawah daun bertepung putih pada pagi hari.', 'kategori': ['fungisida'], 'catatan': 'Gunakan perlakuan benih (seed treatment) metalaksil/dimetomorf sebelum tanam.'}, {'kode': 'karat-hawar-jagung', 'nama': 'Karat Daun & Hawar Daun Turcicum (Jagung & Kedelai)', 'jenis': 'penyakit', 'gejala': 'Bintik menonjol coklat kemerahan seperti karat atau bercak memanjang abu-abu pada daun jagung/kedelai.', 'kategori': ['fungisida'], 'catatan': 'Semprot fungisida mankozeb, propineb, atau golongan triazol saat gejala awal muncul.'}, {'kode': 'penyakit-tebu', 'nama': 'Luka Api (Smut) & Pokkahbung (Tebu)', 'jenis': 'penyakit', 'gejala': 'Pucuk tebu memanjang membentuk cambuk hitam berdebu (luka api), atau daun muda terpilin mengerut.', 'kategori': ['fungisida'], 'catatan': 'Bongkar dan bakar rumpun tebu bergejala luka api agar spora tidak menyebar.'}, {'kode': 'gulma-padi', 'nama': 'Gulma Sawah (Jajagoan, Teki & Berdaun Lebar)', 'jenis': 'gulma', 'gejala': 'Gulma rumput, teki, maupun genjer/eceng tumbuh padat bersaing merebut pupuk dari tanaman padi.', 'kategori': ['herbisida'], 'catatan': 'Gunakan herbisida selektif padi (pra-tumbuh atau purna-tumbuh) saat air macak-macak.'}])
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
