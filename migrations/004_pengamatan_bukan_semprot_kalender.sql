-- Convert calendar-based pesticide reminders into scouting reminders.
-- Preserve completed/history records; only pending protocol tasks are updated.
UPDATE public.palawija_tasks
SET jenis = 'pengamatan',
    kategori = '',
    nama = CASE
      WHEN kode = 'fungisida-pencegahan' THEN 'Pengamatan risiko penyakit daun dan buah'
      WHEN kode = 'insektisida-buah' THEN 'Pengamatan ulat dan lalat buah'
      ELSE nama
    END,
    catatan = CASE
      WHEN kode = 'fungisida-pencegahan' THEN 'Periksa gejala, kelembapan tajuk, hujan, dan sanitasi. Fungisida hanya dipertimbangkan bila pemantauan dan label produk mendukung; bukan semprot otomatis.'
      WHEN kode = 'insektisida-buah' THEN 'Periksa pucuk, bunga, dan buah; kumpulkan buah terserang. Insektisida hanya bila hasil pemantauan menunjukkan kebutuhan dan label produk mengizinkan.'
      ELSE catatan
    END,
    updated_at = now()
WHERE sumber = 'protokol'
  AND status = 'terjadwal'
  AND kode IN ('fungisida-pencegahan', 'insektisida-buah');
