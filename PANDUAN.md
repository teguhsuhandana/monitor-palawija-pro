# Panduan mudah menjalankan Monitor Palawija Pro

## Yang sudah disiapkan
- Database PostgreSQL di Neon (Singapore).
- Neon Auth / Better Auth untuk daftar dan login email.
- Tabel kebun, jadwal perawatan, catatan, pemeriksaan daun, dan pengamatan pertumbuhan.
- API yang mewajibkan login dan membatasi data berdasarkan pemilik akun.
- Dashboard responsif untuk HP dan komputer.

## Menyiapkan aplikasi online di Render
1. Masuk ke https://render.com menggunakan akun Anda.
2. Pilih **New +** > **Blueprint**.
3. Hubungkan GitHub, lalu pilih **teguhsuhandana/monitor-palawija-pro**.
4. Render membaca file render.yaml dan membuat layanan web.
5. Pada bagian Environment, isi:
   - DATABASE_URL: dari Neon Console > project monitor-palawija-pro > Connect > pilih pooled connection.
   - NEON_AUTH_URL: alamat Auth di Neon Console (lihat nilai contoh pada .env.example).
   - NEON_AUTH_JWKS_URL: alamat JWKS di Neon Console (lihat nilai contoh pada .env.example).
6. Simpan perubahan dan tunggu deployment selesai.
7. Kirim URL Render yang diberikan kepada saya. URL itu harus didaftarkan sebagai Trusted Origin Neon Auth agar login dari website online diizinkan.

## Menjalankan di komputer
1. Salin .env.example menjadi .env.
2. Isi DATABASE_URL dengan pooled connection string Neon.
3. Buka terminal di folder proyek.
4. Jalankan:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn main:app --reload --port 8000
   ```
5. Buka http://localhost:8000.

## Keamanan penting
- Jangan kirim password database melalui chat.
- Jangan unggah .env ke GitHub.
- Jangan masukkan DATABASE_URL ke file HTML atau kode yang dikirim ke browser.
- Login menggunakan email dan password; email harus diverifikasi sesuai pengaturan Neon Auth.
