-- =====================================================================
-- Skema Chili Monitor Pro untuk Supabase
-- Semua tabel diberi awalan palawija_ agar tidak bercampur dengan
-- tabel aplikasi Banafsha yang sudah ada di project yang sama.
-- Jalankan di: Supabase Dashboard > SQL Editor > New query > Run
-- =====================================================================

-- 1. Data tanaman (satu baris per kebun/tanaman)
create table if not exists public.palawija_plants (
  id          bigint generated always as identity primary key,
  name        text        not null check (char_length(name) between 1 and 80),
  planted_on  date        not null,
  healthy     int         not null default 0 check (healthy >= 0),
  total       int         not null default 0 check (total >= 0 and healthy <= total),
  created_at  timestamptz not null default now()
);

-- 2. Jadwal pupuk, nutrisi, dan pencegahan
create table if not exists public.palawija_schedules (
  id          bigint generated always as identity primary key,
  plant_id    bigint      not null references public.palawija_plants(id) on delete cascade,
  name        text        not null check (char_length(name) between 1 and 80),
  note        text        not null default '' check (char_length(note) <= 160),
  every_days  int         not null check (every_days between 1 and 365),
  last_done   date        not null,
  created_at  timestamptz not null default now()
);
create index if not exists palawija_schedules_plant_idx on public.palawija_schedules(plant_id);

-- 3. Catatan kebun
create table if not exists public.palawija_logs (
  id          bigint generated always as identity primary key,
  plant_id    bigint      not null references public.palawija_plants(id) on delete cascade,
  log_date    date        not null default (now() at time zone 'Asia/Jakarta')::date,
  text        text        not null check (char_length(text) between 1 and 500),
  created_at  timestamptz not null default now()
);
create index if not exists palawija_logs_plant_idx on public.palawija_logs(plant_id, log_date desc);

-- 4. Riwayat pemeriksaan daun dengan AI (dipakai pada tahap 3)
create table if not exists public.palawija_leaf_checks (
  id          bigint generated always as identity primary key,
  plant_id    bigint      not null references public.palawija_plants(id) on delete cascade,
  checked_at  timestamptz not null default now(),
  result      text        not null default '' check (char_length(result) <= 2000),
  confidence  numeric(4,3) check (confidence between 0 and 1),
  image_path  text        -- lokasi foto di Supabase Storage (opsional)
);
create index if not exists palawija_leaf_checks_plant_idx on public.palawija_leaf_checks(plant_id, checked_at desc);

-- Keamanan: aktifkan RLS. Aplikasi (server) memakai service_role key
-- yang melewati RLS, sehingga tabel tidak bisa dibaca publik lewat kunci anon.
alter table public.palawija_plants      enable row level security;
alter table public.palawija_schedules   enable row level security;
alter table public.palawija_logs        enable row level security;
alter table public.palawija_leaf_checks enable row level security;

-- Data awal (sama dengan data default di aplikasi)
insert into public.palawija_plants (name, planted_on, healthy, total)
select 'Cabai Rawit Merah', date '2026-11-23', 24, 25
where not exists (select 1 from public.palawija_plants where name = 'Cabai Rawit Merah');

insert into public.palawija_schedules (plant_id, name, note, every_days, last_done)
select p.id, 'Tabur / Kocor NPK 16-16-16', 'Melingkar di sekitar perakaran pagi hari', 7, date '2026-12-28'
from public.palawija_plants p
where p.name = 'Cabai Rawit Merah'
  and not exists (select 1 from public.palawija_schedules s where s.plant_id = p.id and s.name = 'Tabur / Kocor NPK 16-16-16');

insert into public.palawija_schedules (plant_id, name, note, every_days, last_done)
select p.id, 'Semprot Gandasil B & Mikro', 'Semprot bawah daun agar bunga kuat dan tidak rontok', 3, date '2026-12-20'
from public.palawija_plants p
where p.name = 'Cabai Rawit Merah'
  and not exists (select 1 from public.palawija_schedules s where s.plant_id = p.id and s.name = 'Semprot Gandasil B & Mikro');
