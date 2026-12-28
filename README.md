# Monitor Palawija Pro

Aplikasi pemantauan kebun palawija multi-pengguna: data tanaman, HST, jadwal perawatan, catatan, observasi pertumbuhan, laporan, dan ekspor data.

## Teknologi
- FastAPI (Python)
- Neon PostgreSQL
- Neon Auth (Managed Better Auth)
- Frontend PWA responsif

## Menjalankan lokal
1. Salin `.env.example` menjadi `.env`, lalu isi 3 variabel rahasia dari Neon.
2. Buat virtual environment dan install paket:
   `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
3. Jalankan: `uvicorn main:app --reload --port 8000`
4. Buka http://localhost:8000

## Deploy ke Render
Gunakan tombol New > Blueprint, pilih repository ini. Isi DATABASE_URL, NEON_AUTH_URL, NEON_AUTH_JWKS_URL dari Neon Console. Setelah URL aplikasi dibuat, tambahkan URL tersebut sebagai Trusted Origin di Neon Auth.

## Keamanan
- Semua endpoint data mewajibkan token Neon Auth.
- API hanya mengambil data dengan owner_id dari identitas token.
- DATABASE_URL dan kredensial server hanya disimpan pada Environment Variables hosting, bukan GitHub.
- Gunakan pooled connection string pada produksi.

## Status
Database Neon dan Neon Auth telah diprovisikan. Pendaftaran memakai email/password dan verifikasi email OTP. Fitur analisis penyakit AI masih perlu integrasi model dan validasi agronomi sebelum dinyatakan aktif.
