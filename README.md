# Monitor Palawija Pro

Aplikasi pemantauan kebun palawija multi-pengguna: data kebun/tanaman, umur HST, jadwal perawatan, catatan, observasi pertumbuhan, laporan dan ekspor.

## Stack
- FastAPI (Python)
- Neon PostgreSQL
- Neon Auth (Managed Better Auth)
- PWA responsif

## Menjalankan lokal
1. Salin `.env.example` menjadi `.env` dan isi DATABASE_URL.
2. `python -m venv .venv && source .venv/bin/activate`
3. `pip install -r requirements.txt`
4. `uvicorn main:app --reload --port 8000`
5. Buka http://localhost:8000.

## Deploy
Blueprint Render tersedia di `render.yaml`. Isi DATABASE_URL, NEON_AUTH_URL, dan NEON_AUTH_JWKS_URL sebagai Environment Variables di Render. Tambahkan URL Render ke Neon Auth Trusted Origins setelah domain tersedia.

## Keamanan
Semua endpoint data memerlukan JWT Neon Auth. Query data selalu memfilter owner_id berdasarkan identitas JWT. Kredensial database hanya disimpan sebagai environment variable di server.

## Status pengembangan
Database dan Neon Auth sudah dibuat. Dashboard multi-kebun, jadwal, catatan, pengamatan, laporan JSON, dan API terlindungi sudah ditambahkan. Analisis penyakit AI, unggah foto, serta grafik laporan lanjutan belum diaktifkan dan tidak ditampilkan sebagai fitur aktif.
