# Monitor Palawija Pro (Chili Monitor) - Panduan Mudah

## 1. Ambil kode dari GitHub (Linux terminal)
    cd ~
    git clone https://github.com/teguhsuhandana/monitor-palawija-pro.git
    cd monitor-palawija-pro

## 2. Jalankan aplikasi
    bash run.sh
Buka browser: http://localhost:8000  (berhenti: Ctrl + C)

## 3. Jalankan tes dan backtest
    bash test.sh
Hasil akhir yang benar: "7 passed" dan baris [BACKTEST] 75 hari ... hari terlambat: 0

## 4. Pasang di HP Android (tanpa coding)
1. Unggah repo ini ke Render.com atau Railway.app (paket gratis). Perintah start:
       uvicorn main:app --host 0.0.0.0 --port $PORT
2. Di HP, buka alamat server di Chrome.
3. Menu (titik tiga) > "Tambahkan ke layar utama" / "Install app".
4. File APK: buka pwabuilder.com, masukkan alamat server, pilih Android, unduh APK.

## Catatan penting
- Data disimpan di file data.json. Di paket gratis Render, file ini bisa hilang saat server dimulai ulang. Untuk data permanen, langkah berikutnya adalah database.
- Tombol "Analisis Kesehatan Daun (AI)" belum aktif; itu tahap pengembangan berikutnya.
- Ambang "Vegetatif/Generatif" di 30 HST adalah asumsi umum; sesuaikan dengan pengalaman kebun Anda.
