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
    {"kode": "fungisida-pencegahan", "hst_mulai": 21, "hst_selesai": 75, "interval": 10, "jenis": "pengamatan",
     "kategori": "", "nama": "Pengamatan risiko penyakit daun dan buah",
     "catatan": "Periksa gejala, kelembapan tajuk, hujan, dan sanitasi. Fungisida hanya dipertimbangkan bila pemantauan dan label produk mendukung; bukan semprot otomatis."},
    {"kode": "peralihan-generatif", "hst_mulai": 30, "hst_selesai": 30, "interval": 0, "jenis": "pemupukan",
     "kategori": "pupuk-generatif", "nama": "Peralihan: kurangi urea, mulai pupuk kalium (NPK 13-0-46 / KNO3)",
     "catatan": "Saat tanaman mulai berbunga."},
    {"kode": "kalium-generatif", "hst_mulai": 35, "hst_selesai": 75, "interval": 7, "jenis": "pemupukan",
     "kategori": "pupuk-generatif", "nama": "Kalium tinggi untuk bunga dan buah (NPK 13-0-46 / KNO3)",
     "catatan": "Ikuti label untuk dosis dan cara aplikasi."},
    {"kode": "kalsium-buah", "hst_mulai": 45, "hst_selesai": 75, "interval": 14, "jenis": "pemupukan",
     "kategori": "pupuk-generatif", "nama": "Kalsium nitrat (cegah busuk ujung buah)",
     "catatan": "Jangan dicampur sulfat atau fosfat dalam satu tangki."},
    {"kode": "insektisida-buah", "hst_mulai": 45, "hst_selesai": 90, "interval": 10, "jenis": "pengamatan",
     "kategori": "", "nama": "Pengamatan ulat dan lalat buah",
     "catatan": "Periksa pucuk, bunga, dan buah; kumpulkan buah terserang. Insektisida hanya bila hasil pemantauan menunjukkan kebutuhan dan label produk mengizinkan."},
    {"kode": "pantau-buah", "hst_mulai": 45, "hst_selesai": 160, "interval": 7, "jenis": "pengamatan",
     "kategori": "", "nama": "Pantau buah: lalat buah, busuk buah, antraknosa",
     "catatan": "Catat hasilnya di menu Catatan & pemantauan."},
    {"kode": "perangkap-kuning", "hst_mulai": 14, "hst_selesai": 60, "interval": 14, "jenis": "pencegahan",
     "kategori": "", "nama": "Pasang perangkap kuning (likat) untuk thrips & kutu kebul",
     "catatan": "Sumber: BPTP Bengkulu (Kementan) 2021. Pasang sejak tanaman berumur 2 minggu. Ganti bila sudah penuh."},
    {"kode": "perangkap-lalat-buah", "hst_mulai": 14, "hst_selesai": 160, "interval": 14, "jenis": "pencegahan",
     "kategori": "insektisida", "nama": "Ganti atraktan perangkap lalat buah (metil eugenol)",
     "catatan": "Sumber: BPTP Bengkulu (Kementan) 2021. Pasang sejak 2 minggu hingga akhir panen, atraktan diganti tiap 2 minggu."},
    {"kode": "trichoderma-tanam", "hst_mulai": 0, "hst_selesai": 0, "interval": 0, "jenis": "pencegahan",
     "kategori": "biologis", "nama": "Trichoderma saat tanam (cegah layu penyakit tanah)",
     "catatan": "Sumber: BPTP Bengkulu (Kementan) 2021. Diberikan sebelum tanam dan bersamaan pemupukan susulan."},
    {"kode": "trichoderma-bunga", "hst_mulai": 35, "hst_selesai": 75, "interval": 14, "jenis": "pencegahan",
     "kategori": "biologis", "nama": "Trichoderma semprot mulai pembungaan (cegah antraknosa)",
     "catatan": "Sumber: BPTP Bengkulu (Kementan) 2021. Penyemprotan dimulai saat pembungaan."},
    {"kode": "panen", "hst_mulai": 115, "hst_selesai": 160, "interval": 5, "jenis": "panen",
     "kategori": "", "nama": "Panen cabai rawit bertahap (115–160 HST, tergantung varietas)",
     "catatan": "Sumber: BPTP Bengkulu (Kementan) 2021, deskripsi varietas rawit 115–159 HST. Panen pagi hari, tidak saat hujan."},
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
PROBLEMS.extend([{'kode': 'nematoda-akar', 'nama': 'Nematoda Puru Akar / Bintil Akar (Meloidogyne)', 'jenis': 'hama', 'gejala': 'Tanaman kerdil, daun menguning layu saat siang meski tanah basah, terdapat bintil-bintil (puru) pada akar.', 'kategori': ['insektisida', 'biologis', 'pembenah-tanah'], 'catatan': 'Gunakan karbofuran tabur, Trichoderma, atau bahan organik/kompos matang saat olah tanah.'}, {'kode': 'burung-pipit', 'nama': 'Burung Pipit / Emprit (Padi & Sorgum)', 'jenis': 'hama', 'gejala': 'Bulir padi fase masak susu hingga menguning rontok dan kosong dimakan kawanan burung pada pagi dan sore hari.', 'kategori': ['pupuk-generatif'], 'catatan': 'Pasang jaring pelindung, orang-orangan sawah, atau tanam serempak dalam satu hamparan.'}])
PROBLEM_BY_KODE = {p["kode"]: p for p in PROBLEMS}


PROTOKOL_KACANG = [{'kode': 'dasar-kacang', 'hst_mulai': 0, 'hst_selesai': 0, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-vegetatif', 'nama': 'Pupuk dasar: NPK Phonska / SP-36 + KCl (Urea sedikit saja)', 'catatan': 'Kacang-kacangan mengikat Nitrogen sendiri lewat bintil akar.'}, {'kode': 'hama-kacang', 'hst_mulai': 14, 'hst_selesai': 56, 'interval': 14, 'jenis': 'pengamatan', 'kategori': 'insektisida', 'nama': 'Pantau ulat jengkal, penggerek polong, kepik hijau & karat daun', 'catatan': 'Semprot sore hari jika ditemukan ulat atau kepik penghisap polong.'}, {'kode': 'polong-kacang', 'hst_mulai': 35, 'hst_selesai': 35, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-generatif', 'nama': 'Pupuk pengisian polong: KNO3 / MKP + Kalsium Boron', 'catatan': 'Mencegah polong hampa dan meningkatkan bobot biji.'}, {'kode': 'panen-kacang', 'hst_mulai': 65, 'hst_selesai': 90, 'interval': 10, 'jenis': 'panen', 'kategori': '', 'nama': 'Panen (65 HST kacang hijau / 85-90 HST kedelai & kacang tanah)', 'catatan': 'Cek 90% polong mengering kecoklatan.'}]
PROTOKOL_UMBI = [{'kode': 'dasar-umbi', 'hst_mulai': -7, 'hst_selesai': -7, 'interval': 0, 'jenis': 'pembenah', 'kategori': 'pembenah-tanah', 'nama': 'Olah guludan dalam: dolomit & pupuk kandang matang', 'catatan': 'Tanah gembur penting agar umbi singkong/ubi jalar membesar optimal.'}, {'kode': 'pupuk-umbi-1', 'hst_mulai': 21, 'hst_selesai': 21, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-vegetatif', 'nama': 'Pupuk susulan 1: NPK Phonska + Urea', 'catatan': 'Bersihkan gulma di sekitar guludan.'}, {'kode': 'pupuk-umbi-2', 'hst_mulai': 60, 'hst_selesai': 60, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-generatif', 'nama': 'Pupuk pembesaran umbi: KCl / ZK tinggi + pembumbunan', 'catatan': 'Kalium tinggi memaksimalkan kadar pati dan bobot umbi.'}, {'kode': 'panen-umbi', 'hst_mulai': 120, 'hst_selesai': 270, 'interval': 30, 'jenis': 'panen', 'kategori': '', 'nama': 'Panen umbi (120 HST ubi jalar / 240-270 HST singkong)', 'catatan': 'Sesuaikan waktu panen dengan varietas yang ditanam.'}]
PROTOKOL_PADI = [{'kode': 'olah-padi', 'hst_mulai': -7, 'hst_selesai': -7, 'interval': 0, 'jenis': 'pembenah', 'kategori': 'pembenah-tanah', 'nama': 'Olah tanah, dolomit & kompos sawah', 'catatan': 'Ratakan lumpur dan bersihkan gulma pematang.'}, {'kode': 'keong-padi', 'hst_mulai': 0, 'hst_selesai': 7, 'interval': 7, 'jenis': 'pencegahan', 'kategori': 'insektisida', 'nama': 'Kendalikan keong mas (air macak-macak)', 'catatan': 'Pasang saringan di pintu masuk air.'}, {'kode': 'pupuk-padi-1', 'hst_mulai': 7, 'hst_selesai': 7, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-vegetatif', 'nama': 'Pupuk susulan 1: NPK Phonska + Urea + Zinc', 'catatan': 'Mendorong anakan dan cegah asem-aseman.'}, {'kode': 'gulma-padi', 'hst_mulai': 14, 'hst_selesai': 14, 'interval': 0, 'jenis': 'pencegahan', 'kategori': 'herbisida', 'nama': 'Kendalikan gulma sawah (herbisida selektif)', 'catatan': 'Kondisikan air macak-macak saat semprot.'}, {'kode': 'hama-padi-1', 'hst_mulai': 14, 'hst_selesai': 42, 'interval': 7, 'jenis': 'pengamatan', 'kategori': 'insektisida', 'nama': 'Pantau sundep, wereng & pelipat daun', 'catatan': 'Arahkan semprotan ke pangkal batang.'}, {'kode': 'pupuk-padi-2', 'hst_mulai': 25, 'hst_selesai': 25, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-vegetatif', 'nama': 'Pupuk susulan 2: NPK + Urea secukupnya', 'catatan': 'Kurangi Urea jika cuaca sering hujan/mendung.'}, {'kode': 'pupuk-padi-3', 'hst_mulai': 45, 'hst_selesai': 45, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-generatif', 'nama': 'Pupuk bunting: KCl / KNO3 + Silika', 'catatan': 'Memperkokoh batang dan pengisian malai.'}, {'kode': 'blas-padi', 'hst_mulai': 50, 'hst_selesai': 65, 'interval': 15, 'jenis': 'pencegahan', 'kategori': 'fungisida', 'nama': 'Fungisida cegah blas leher malai', 'catatan': 'Semprot menjelang malai keluar (bunting akhir).'}, {'kode': 'walang-padi', 'hst_mulai': 65, 'hst_selesai': 95, 'interval': 10, 'jenis': 'pengamatan', 'kategori': 'insektisida', 'nama': 'Pantau walang sangit, beluk & tikus sawah', 'catatan': 'Keringkan lahan 10-14 hari sebelum panen.'}, {'kode': 'panen-padi', 'hst_mulai': 105, 'hst_selesai': 115, 'interval': 10, 'jenis': 'panen', 'kategori': '', 'nama': 'Panen padi (90% gabah menguning)', 'catatan': 'Sesuaikan dengan umur varietas padi.'}]
PROTOKOL_JAGUNG = [{'kode': 'benih-jagung', 'hst_mulai': 0, 'hst_selesai': 0, 'interval': 0, 'jenis': 'pencegahan', 'kategori': 'fungisida', 'nama': 'Perlakuan benih cegah penyakit bulai', 'catatan': 'Campur fungisida metalaksil/dimetomorf sebelum tanam.'}, {'kode': 'pupuk-jagung-1', 'hst_mulai': 7, 'hst_selesai': 7, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-vegetatif', 'nama': 'Pupuk susulan 1: NPK Phonska + Urea', 'catatan': 'Tugal di samping tanaman lalu tutup tanah.'}, {'kode': 'faw-jagung', 'hst_mulai': 10, 'hst_selesai': 45, 'interval': 7, 'jenis': 'pengamatan', 'kategori': 'insektisida', 'nama': 'Pantau pucuk dari ulat FAW & bulai', 'catatan': 'Semprot langsung ke dalam corong pucuk daun.'}, {'kode': 'pupuk-jagung-2', 'hst_mulai': 28, 'hst_selesai': 28, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-vegetatif', 'nama': 'Pupuk susulan 2 + pembumbunan batang', 'catatan': 'Timbun pangkal batang agar akar kokoh.'}, {'kode': 'pupuk-jagung-3', 'hst_mulai': 45, 'hst_selesai': 45, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-generatif', 'nama': 'Pupuk fase berbunga: KCl / KNO3 + Boron', 'catatan': 'Membantu pengisian biji tongkol sampai ujung.'}, {'kode': 'panen-jagung', 'hst_mulai': 75, 'hst_selesai': 95, 'interval': 10, 'jenis': 'panen', 'kategori': '', 'nama': 'Panen jagung (75 HST manis / 95 HST pipil)', 'catatan': 'Cek kelobot mengering sebelum dipanen.'}]
PROTOKOL_BAWANG = [{'kode': 'bedeng-bawang', 'hst_mulai': -7, 'hst_selesai': -7, 'interval': 0, 'jenis': 'pembenah', 'kategori': 'pembenah-tanah', 'nama': 'Olah bedengan: dolomit, kohe & Trichoderma', 'catatan': 'Pastikan saluran drainase dalam.'}, {'kode': 'pupuk-bawang-1', 'hst_mulai': 10, 'hst_selesai': 10, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-vegetatif', 'nama': 'Pupuk susulan 1: NPK + ZA (anakan)', 'catatan': 'Siram bersih daun setelah tabur pupuk.'}, {'kode': 'hama-bawang', 'hst_mulai': 14, 'hst_selesai': 49, 'interval': 7, 'jenis': 'pengamatan', 'kategori': 'insektisida', 'nama': 'Pantau ulat bawang, grandong, trotol & moler', 'catatan': 'Semprot sore hari untuk ulat bawang.'}, {'kode': 'pupuk-bawang-2', 'hst_mulai': 25, 'hst_selesai': 25, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-generatif', 'nama': 'Pupuk umbi: NPK + ZK / KNO3', 'catatan': 'Kurangi Nitrogen tinggi agar umbi padat.'}, {'kode': 'pupuk-bawang-3', 'hst_mulai': 40, 'hst_selesai': 40, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-generatif', 'nama': 'Pembesaran umbi: MKP / ZK + Kalsium', 'catatan': 'Mencerahkan warna dan bobot umbi.'}, {'kode': 'panen-bawang', 'hst_mulai': 58, 'hst_selesai': 65, 'interval': 7, 'jenis': 'panen', 'kategori': '', 'nama': 'Panen bawang merah (60% leher rebah)', 'catatan': 'Lakukan penjemuran sebelum simpan.'}]
PROTOKOL_MELON = [{'kode': 'dasar-melon', 'hst_mulai': -7, 'hst_selesai': -7, 'interval': 0, 'jenis': 'pembenah', 'kategori': 'pembenah-tanah', 'nama': 'Pupuk dasar bedengan: dolomit, kompos & SP-36', 'catatan': 'Pasang mulsa plastik hitam perak.'}, {'kode': 'kocor-melon-1', 'hst_mulai': 7, 'hst_selesai': 21, 'interval': 7, 'jenis': 'pemupukan', 'kategori': 'pupuk-vegetatif', 'nama': 'Kocor NPK 16-16-16 + asam humat', 'catatan': 'Pantau kumbang oteng-oteng di daun muda.'}, {'kode': 'polinasi-melon', 'hst_mulai': 25, 'hst_selesai': 32, 'interval': 7, 'jenis': 'pengamatan', 'kategori': 'fungisida', 'nama': 'Seleksi buah, polinasi & cegah embun bulu', 'catatan': 'Hindari semprot pagi saat bunga mekar.'}, {'kode': 'buah-melon', 'hst_mulai': 35, 'hst_selesai': 52, 'interval': 7, 'jenis': 'pemupukan', 'kategori': 'pupuk-generatif', 'nama': 'Kocor kalium tinggi (KNO3 / ZK) & Kalsium', 'catatan': 'Meningkatkan rasa manis dan cegah pecah buah.'}, {'kode': 'panen-melon', 'hst_mulai': 60, 'hst_selesai': 65, 'interval': 5, 'jenis': 'panen', 'kategori': '', 'nama': 'Panen semangka / melon / mentimun', 'catatan': 'Kurangi siram 5 hari sebelum panen.'}]
PROTOKOL_TEBU = [{'kode': 'pupuk-tebu-1', 'hst_mulai': 14, 'hst_selesai': 14, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-vegetatif', 'nama': 'Pupuk tebu 1: NPK Phonska + ZA + kontrol uret', 'catatan': 'Tutup pupuk dengan tanah di alur.'}, {'kode': 'pupuk-tebu-2', 'hst_mulai': 45, 'hst_selesai': 45, 'interval': 0, 'jenis': 'pemupukan', 'kategori': 'pupuk-vegetatif', 'nama': 'Pupuk tebu 2 + pembumbunan & penyiangan', 'catatan': 'Timbun pangkal rumpun agar kokoh.'}, {'kode': 'klentek-tebu', 'hst_mulai': 120, 'hst_selesai': 210, 'interval': 45, 'jenis': 'pengamatan', 'kategori': 'insektisida', 'nama': 'Klentek daun kering & pantau penggerek batang', 'catatan': 'Meningkatkan sirkulasi udara dan rendemen.'}, {'kode': 'panen-tebu', 'hst_mulai': 320, 'hst_selesai': 350, 'interval': 15, 'jenis': 'panen', 'kategori': '', 'nama': 'Tebang panen tebu masak', 'catatan': 'Tebang mepet pangkal tanah.'}]


PROTOKOL_TOMAT = [
    {"kode": "dasar-tomat", "hst_mulai": -7, "hst_selesai": -7, "interval": 0, "jenis": "pembenah",
     "kategori": "pembenah-tanah", "nama": "Olah bedengan: dolomit/kapur (sesuai uji pH) & kompos matang",
     "catatan": "Tomat butuh tanah gembur dan drainase baik. Pastikan saluran air berfungsi."},
    {"kode": "pupuk-dasar-tomat", "hst_mulai": 0, "hst_selesai": 0, "interval": 0, "jenis": "pemupukan",
     "kategori": "pupuk-vegetatif", "nama": "Pupuk dasar saat tanam: kompos + SP-36",
     "catatan": "Campur ke lubang tanam. Pasang ajir atau turus saat tanam."},
    {"kode": "npk-tomat", "hst_mulai": 7, "hst_selesai": 35, "interval": 7, "jenis": "pemupukan",
     "kategori": "pupuk-vegetatif", "nama": "Kocor NPK 16-16-16 (vegetatif)",
     "catatan": "Berikan di sekitar perakaran, pagi hari, saat tanah lembap."},
    {"kode": "pantau-hama-tomat", "hst_mulai": 14, "hst_selesai": 70, "interval": 7, "jenis": "pengamatan",
     "kategori": "", "nama": "Pantau kutu kebul, thrips, dan ulat grayak (bawah daun)",
     "catatan": "Jika ditemukan, buka menu Hama & penyakit untuk rekomendasi produk."},
    {"kode": "fungisida-tomat", "hst_mulai": 21, "hst_selesai": 68, "interval": 10, "jenis": "pencegahan",
     "kategori": "fungisida", "nama": "Fungisida pencegahan bercak daun & busuk daun (ganti golongan)",
     "catatan": "Rotasi bahan aktif. Hentikan semprot 7 hari sebelum panen (SOP Tomat, Kementan 2021)."},
    {"kode": "bakterisida-tomat", "hst_mulai": 21, "hst_selesai": 68, "interval": 14, "jenis": "pencegahan",
     "kategori": "bakterisida", "nama": "Bakterisida pencegahan layu bakteri (berselang dengan fungisida)",
     "catatan": "Cabut dan musnahkan tanaman yang layu mendadak. Bakterisida hanya membantu pencegahan."},
    {"kode": "pemangkasan-tomat", "hst_mulai": 21, "hst_selesai": 60, "interval": 7, "jenis": "lainnya",
     "kategori": "", "nama": "Pangkas wiwilan (tunas air) & ikat ke ajir",
     "catatan": "Sisakan 1–2 batang utama agar buah lebih besar dan sehat."},
    {"kode": "peralihan-tomat", "hst_mulai": 35, "hst_selesai": 35, "interval": 0, "jenis": "pemupukan",
     "kategori": "pupuk-generatif", "nama": "Peralihan: kurangi urea, mulai pupuk kalium (NPK 13-0-46 / KNO3)",
     "catatan": "Saat bunga mulai muncul. Terlalu banyak Nitrogen membuat daun lebat tetapi buah sedikit."},
    {"kode": "kalium-tomat", "hst_mulai": 40, "hst_selesai": 90, "interval": 7, "jenis": "pemupukan",
     "kategori": "pupuk-generatif", "nama": "Kalium tinggi untuk pembentukan & kematangan buah (KNO3 / MKP)",
     "catatan": "Ikuti label produk untuk dosis dan cara aplikasi."},
    {"kode": "kalsium-tomat", "hst_mulai": 50, "hst_selesai": 90, "interval": 14, "jenis": "pemupukan",
     "kategori": "pupuk-generatif", "nama": "Kalsium nitrat (cegah busuk ujung buah)",
     "catatan": "Busuk ujung buah sering karena kekurangan kalsium saat penyiraman tidak teratur."},
    {"kode": "panen-tomat", "hst_mulai": 75, "hst_selesai": 120, "interval": 4, "jenis": "panen",
     "kategori": "", "nama": "Panen bertahap saat buah mulai memerah (75–90 HST, lalu 3–5 hari sekali)",
     "catatan": "Sumber: SOP Budidaya Tomat, Direktorat Sayuran dan Tanaman Obat, Ditjen Hortikultura, Kementan 2021. Panen saat tidak hujan."},
]

PROTOKOL_TERONG = [
    {"kode": "dasar-terong", "hst_mulai": -7, "hst_selesai": -7, "interval": 0, "jenis": "pembenah",
     "kategori": "pembenah-tanah", "nama": "Olah bedengan: dolomit/kapur (sesuai uji pH) & kompos matang",
     "catatan": "Terong menyukai tanah subur dengan drainase baik."},
    {"kode": "pupuk-dasar-terong", "hst_mulai": 0, "hst_selesai": 0, "interval": 0, "jenis": "pemupukan",
     "kategori": "pupuk-vegetatif", "nama": "Pupuk dasar saat tanam: kompos + SP-36",
     "catatan": "Campur ke lubang tanam sebelum bibit ditanam."},
    {"kode": "npk-terong", "hst_mulai": 7, "hst_selesai": 35, "interval": 7, "jenis": "pemupukan",
     "kategori": "pupuk-vegetatif", "nama": "Kocor NPK 16-16-16 (vegetatif)",
     "catatan": "Melingkar di sekitar perakaran, pagi hari."},
    {"kode": "pantau-hama-terong", "hst_mulai": 14, "hst_selesai": 70, "interval": 7, "jenis": "pengamatan",
     "kategori": "", "nama": "Pantau kutu daun, tungau, dan ulat buah (terong) di bawah daun dan pucuk",
     "catatan": "Jika ditemukan, buka menu Hama & penyakit untuk rekomendasi produk."},
    {"kode": "fungisida-terong", "hst_mulai": 21, "hst_selesai": 70, "interval": 10, "jenis": "pencegahan",
     "kategori": "fungisida", "nama": "Fungisida pencegahan bercak daun & layu (ganti golongan)",
     "catatan": "Rotasi bahan aktif agar tidak resisten."},
    {"kode": "peralihan-terong", "hst_mulai": 40, "hst_selesai": 40, "interval": 0, "jenis": "pemupukan",
     "kategori": "pupuk-generatif", "nama": "Peralihan: kurangi urea, mulai pupuk kalium (KNO3)",
     "catatan": "Saat bunga dan buah mulai terbentuk."},
    {"kode": "kalium-terong", "hst_mulai": 45, "hst_selesai": 90, "interval": 7, "jenis": "pemupukan",
     "kategori": "pupuk-generatif", "nama": "Kalium tinggi untuk pengisian buah (NPK 13-0-46 / MKP)",
     "catatan": "Ikuti label produk untuk dosis dan cara aplikasi."},
    {"kode": "panen-terong", "hst_mulai": 70, "hst_selesai": 150, "interval": 5, "jenis": "panen",
     "kategori": "", "nama": "Panen saat buah mengkilap dan ukuran sesuai varietas",
     "catatan": "Frekuensi 3–7 hari sekali (BBPP Binuang, Kementan). Umur panen tergantung varietas; cek kebiasaan setempat."},
]

PROTOKOL_UMUM = [
    {"kode": "dasar-umum", "hst_mulai": 0, "hst_selesai": 0, "interval": 0, "jenis": "pemupukan",
     "kategori": "pembenah-tanah", "nama": "Pupuk dasar saat tanam: kompos/pupuk kandang + SP-36",
     "catatan": "Panduan umum. Sesuaikan dengan hasil uji tanah dan kebiasaan setempat."},
    {"kode": "npk-umum", "hst_mulai": 7, "hst_selesai": 35, "interval": 7, "jenis": "pemupukan",
     "kategori": "pupuk-vegetatif", "nama": "Pupuk NPK seimbang (vegetatif)",
     "catatan": "Berikan di sekitar perakaran saat tanah lembap."},
    {"kode": "pantau-hama-umum", "hst_mulai": 14, "hst_selesai": 60, "interval": 7, "jenis": "pengamatan",
     "kategori": "", "nama": "Pantau hama dan penyakit di bawah daun dan pucuk",
     "catatan": "Jika ditemukan, buka menu Hama & penyakit untuk rekomendasi produk."},
    {"kode": "fungisida-umum", "hst_mulai": 21, "hst_selesai": 60, "interval": 14, "jenis": "pencegahan",
     "kategori": "fungisida", "nama": "Fungisida pencegahan penyakit daun (ganti golongan)",
     "catatan": "Rotasi bahan aktif agar tidak resisten."},
    {"kode": "kalium-umum", "hst_mulai": 45, "hst_selesai": 75, "interval": 7, "jenis": "pemupukan",
     "kategori": "pupuk-generatif", "nama": "Pupuk kalium untuk pembungaan dan pengisian hasil",
     "catatan": "Ikuti label produk untuk dosis dan cara aplikasi."},
    {"kode": "panen-umum", "hst_mulai": 75, "hst_selesai": 120, "interval": 10, "jenis": "panen",
     "kategori": "", "nama": "Panen sesuai umur dan ciri kematangan varietas",
     "catatan": "Panduan umum. Umur panen berbeda tiap jenis tanaman dan varietas."},
]

PROTOKOL_BAWANG_DAUN = [
    {"kode": "dasar-bawang-daun", "hst_mulai": -7, "hst_selesai": -7, "interval": 0, "jenis": "pembenah",
     "kategori": "pembenah-tanah", "nama": "Olah bedengan: kompos matang & pupuk kandang",
     "catatan": "Perkiraan panduan. Belum diverifikasi sumber resmi; sesuaikan dengan penyuluh setempat."},
    {"kode": "npk-bawang-daun", "hst_mulai": 7, "hst_selesai": 28, "interval": 7, "jenis": "pemupukan",
     "kategori": "pupuk-vegetatif", "nama": "Pupuk NPK / Urea susulan (vegetatif daun)",
     "catatan": "Perkiraan panduan. Berikan saat tanah lembap, lalu siram ringan."},
    {"kode": "pantau-bawang-daun", "hst_mulai": 14, "hst_selesai": 40, "interval": 7, "jenis": "pengamatan",
     "kategori": "", "nama": "Pantau ulat, thrips, dan busuk daun",
     "catatan": "Jika ditemukan, buka menu Hama & penyakit untuk rekomendasi produk."},
    {"kode": "fungisida-bawang-daun", "hst_mulai": 21, "hst_selesai": 35, "interval": 14, "jenis": "pencegahan",
     "kategori": "fungisida", "nama": "Fungisida pencegahan bercak daun (jika lembap)",
     "catatan": "Perkiraan panduan. Ikuti label produk untuk masa henti semprot."},
    {"kode": "panen-bawang-daun", "hst_mulai": 40, "hst_selesai": 60, "interval": 7, "jenis": "panen",
     "kategori": "", "nama": "Panen daun saat tinggi dan ukuran sesuai pasar",
     "catatan": "Perkiraan panduan (umur 40–60 HST). Belum diverifikasi sumber resmi; cek kebiasaan setempat."},
]

# Cabai merah (besar/keriting): panen 70–90 HST, 3–4 hari sekali atau seminggu sekali
PROTOKOL_CABAI_MERAH = []
for _st in PROTOKOL:
    _c = dict(_st)
    if _c["kode"] == "panen":
        _c.update({"hst_mulai": 70, "hst_selesai": 100, "interval": 4,
                   "nama": "Panen cabai merah bertahap (70–90 HST, lalu 3–4 hari sekali)",
                   "catatan": "Sumber: BPTP Bengkulu (Kementan) 2021. Panen pagi hari, tidak saat hujan."})
    PROTOKOL_CABAI_MERAH.append(_c)


def _buat_cabai(veg_akhir, gen_mulai, ca_mulai, panen_mulai, panen_akhir, interval_panen, label_panen, cat_panen):
    out = []
    for st in PROTOKOL:
        c = dict(st)
        if c["kode"] == "npk-vegetatif":
            c["hst_selesai"] = veg_akhir
        elif c["kode"] == "peralihan-generatif":
            c["hst_mulai"] = c["hst_selesai"] = gen_mulai
        elif c["kode"] == "kalium-generatif":
            c["hst_mulai"] = gen_mulai + 5
            c["hst_selesai"] = panen_mulai + 15
        elif c["kode"] == "kalsium-buah":
            c["hst_mulai"] = ca_mulai
            c["hst_selesai"] = panen_mulai + 20
        elif c["kode"] == "panen":
            c.update({"hst_mulai": panen_mulai, "hst_selesai": panen_akhir, "interval": interval_panen, "nama": label_panen, "catatan": cat_panen})
        out.append(c)
    return out

PROTOKOL_RAWIT_SETAN = _buat_cabai(42, 45, 55, 115, 160, 5, "Panen cabai rawit setan/merah bertahap (mulai 115 HST, petik 5 hari sekali)", "Cabai rawit tipe frutescens (Ori/Kaliber/Dewata) berumur panjang; petik tangkai buah penuh saat merah cerah.")
PROTOKOL_RAWIT_HIJAU = _buat_cabai(35, 35, 45, 80, 150, 5, "Panen cabai rawit hijau/biasa bertahap (mulai 80 HST, petik 5 hari sekali)", "Dipetik saat buah hijau tua padat bernas sebelum berubah warna.")
PROTOKOL_CABAI_KERITING = _buat_cabai(30, 30, 42, 75, 140, 4, "Panen cabai merah keriting (CMK) bertahap (mulai 75 HST, petik 4 hari sekali)", "Waspada antraknosa/patek saat tajuk rimbun; panen pagi hari.")
PROTOKOL_CABAI_BESAR = _buat_cabai(28, 28, 38, 68, 125, 4, "Panen cabai merah/hijau besar (CMB) bertahap (mulai 68 HST, petik 4 hari sekali)", "Tipe genjah berbuah besar; jaga kecukupan Kalsium dan perangkap lalat buah.")

# Pemilih protokol. Urutan aturan penting: yang lebih spesifik ditaruh lebih dulu.
ATURAN_PROTOKOL = [
    (("padi",), "Padi", "PROTOKOL_PADI"),
    (("jagung",), "Jagung", "PROTOKOL_JAGUNG"),
    (("kedelai", "kacang"), "Kacang-kacangan", "PROTOKOL_KACANG"),
    (("ubi", "singkong", "talas"), "Umbi-umbian", "PROTOKOL_UMBI"),
    (("bawang daun", "daun bawang"), "Bawang daun", "PROTOKOL_BAWANG_DAUN"),
    (("bawang",), "Bawang", "PROTOKOL_BAWANG"),
    (("semangka", "melon", "timun", "gambas", "pare", "oyong"), "Labu-labuan", "PROTOKOL_MELON"),
    (("tebu",), "Tebu", "PROTOKOL_TEBU"),
    (("tomat",), "Tomat", "PROTOKOL_TOMAT"),
    (("terong",), "Terong", "PROTOKOL_TERONG"),
    (("rawit hijau", "rawit biasa"), "Cabai rawit hijau", "PROTOKOL_RAWIT_HIJAU"),
    (("rawit setan", "rawit domba", "rawit merah"), "Cabai rawit setan / merah", "PROTOKOL_RAWIT_SETAN"),
    (("rawit",), "Cabai rawit", "PROTOKOL"),
    (("keriting", "cmk"), "Cabai merah keriting (CMK)", "PROTOKOL_CABAI_KERITING"),
    (("besar", "cmb", "hijau besar", "gendot"), "Cabai besar (CMB)", "PROTOKOL_CABAI_BESAR"),
    (("cabai", "cabe"), "Cabai merah", "PROTOKOL_CABAI_MERAH"),
]


def pilih_protokol(crop_type: str):
    """Mengembalikan (nama panduan, daftar langkah). Tanaman tak dikenal memakai panduan umum."""
    n = (crop_type or "").lower()
    for kata, nama, var in ATURAN_PROTOKOL:
        if any(k in n for k in kata):
            return nama, globals()[var]
    return "Umum", PROTOKOL_UMUM


def nama_protokol(crop_type: str) -> str:
    return pilih_protokol(crop_type)[0]


def build_timeline(planted_on: date, crop_type: str = "Cabai Rawit Merah"):
    """Mengubah protokol menjadi daftar kegiatan bertanggal. Tanpa duplikat."""
    _, langkah_langkah = pilih_protokol(crop_type)
    hasil = []
    vistas = set()
    for langkah in langkah_langkah:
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
                "kode": langkah["kode"], "hst": hst,
                "due_on": planted_on + timedelta(days=hst),
                "jenis": langkah["jenis"], "kategori": langkah["kategori"],
                "nama": langkah["nama"], "catatan": langkah["catatan"],
            })
    hasil.sort(key=lambda x: (x["due_on"], x["kode"]))
    return hasil
