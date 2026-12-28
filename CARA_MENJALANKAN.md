# Menyiapkan database Supabase (langkah mudah)

Catatan: project BANAFSHA SMART CENTRE saat ini INACTIVE (dijeda).
Anda harus mengaktifkannya dulu sebelum skema bisa dijalankan.

1. Buka https://supabase.com/dashboard , pilih project BANAFSHA SMART CENTRE.
2. Jika status "Paused", klik "Restore project" dan tunggu sampai statusnya Active.
3. Di menu kiri, pilih SQL Editor > New query.
4. Buka file supabase/schema.sql, salin seluruh isinya, tempel, lalu klik Run.
5. Hasil "Success" berarti tabel palawija_* sudah dibuat. Tabel Banafsha tidak tersentuh.
6. Ambil kunci server: Project Settings > API > service_role (JANGAN dibagikan atau diunggah ke GitHub).
   Simpan di file .env (lihat .env.example), bukan di kode.
