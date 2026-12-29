-- Monitor Palawija Pro: timeline kegiatan, produk milik pengguna, dan kategori herbisida.
-- Aman dijalankan ulang (IF NOT EXISTS). Tidak mengubah tabel yang sudah ada.

CREATE TABLE IF NOT EXISTS public.palawija_tasks (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  plant_id uuid NOT NULL REFERENCES public.palawija_plants(id) ON DELETE CASCADE,
  owner_id uuid NOT NULL REFERENCES neon_auth."user"(id) ON DELETE CASCADE,
  sumber varchar(20) NOT NULL DEFAULT 'manual' CHECK (sumber IN ('protokol','manual')),
  kode varchar(60),
  hst integer,
  jenis varchar(40) NOT NULL DEFAULT 'pemupukan',
  kategori varchar(40) NOT NULL DEFAULT '',
  nama varchar(160) NOT NULL,
  catatan varchar(500) NOT NULL DEFAULT '',
  due_on date NOT NULL,
  status varchar(20) NOT NULL DEFAULT 'terjadwal' CHECK (status IN ('terjadwal','selesai','dilewati')),
  done_on date,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX IF NOT EXISTS palawija_tasks_protokol_uniq
  ON public.palawija_tasks(plant_id, kode, hst) WHERE sumber = 'protokol';
CREATE INDEX IF NOT EXISTS palawija_tasks_plant_due_idx ON public.palawija_tasks(plant_id, due_on);

CREATE TABLE IF NOT EXISTS public.palawija_products (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  owner_id uuid NOT NULL REFERENCES neon_auth."user"(id) ON DELETE CASCADE,
  kategori varchar(40) NOT NULL CHECK (kategori IN ('pembenah-tanah','pupuk-vegetatif','pupuk-generatif','pupuk-mikro','insektisida','fungisida','bakterisida','akarisida','herbisida','biologis')),
  nama varchar(120) NOT NULL,
  bahan_aktif varchar(300) NOT NULL DEFAULT '',
  sasaran varchar(300) NOT NULL DEFAULT '',
  kegunaan varchar(500) NOT NULL DEFAULT '',
  catatan varchar(500) NOT NULL DEFAULT '',
  label_dosis varchar(200) NOT NULL DEFAULT '',
  phi_hari integer CHECK (phi_hari IS NULL OR phi_hari BETWEEN 0 AND 365),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS palawija_products_owner_idx ON public.palawija_products(owner_id, kategori);
