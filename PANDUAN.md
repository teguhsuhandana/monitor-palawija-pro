# Panduan mudah menjalankan Monitor Palawija Pro

## Apa yang sudah disiapkan?
- Database PostgreSQL di Neon.
- Sistem login Neon Auth (Better Auth).
- Struktur data tanaman, jadwal, catatan, pemeriksaan daun, dan pengamatan pertumbuhan.
- Backend API yang membatasi setiap akun hanya melihat data miliknya.

## Menyiapkan aplikasi online
1. Buka Render.com dan masuk menggunakan akun Anda.
2. Pilih **New +** lalu **Blueprint**.
3. Hubungkan repository GitHub **teguhsuhandana/monitor-palawija-pro**.
4. Render akan membaca file render.yaml.
5. Pada pengaturan Environment, isi tiga nilai dari Neon:
   - DATABASE_URL: connection string PostgreSQL (pilih pooled connection string).
   - NEON_AUTH_URL: alamat Auth yang berakhiran /auth.
   - NEON_AUTH_JWKS_URL: alamat JWKS yang berakhiran /.well-known/jwks.json.
6. Simpan lalu deploy.

## Satu langkah terakhir untuk login
Setelah Render memberi alamat aplikasi, alamat tersebut harus ditambahkan ke Neon Auth > Trusted Origins. Kirim alamat Render itu ke ChatGPT agar saya bantu memasukkannya. Contoh: https://monitor-palawija-pro.onrender.com

## Menjalankan di komputer
Salin .env.example menjadi .env, isi nilainya, lalu jalankan:
```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```
Buka http://localhost:8000.

## Catatan
Jangan pernah mengirim password database atau file .env melalui chat atau mengunggahnya ke GitHub. Jika lupa password database, buat ulang/reset dari Neon Console.
