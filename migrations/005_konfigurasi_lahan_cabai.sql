-- Store plot and planting configuration needed by the Cabai Mas Udin SOP.
ALTER TABLE public.palawija_plants
  ADD COLUMN IF NOT EXISTS land_type varchar(24),
  ADD COLUMN IF NOT EXISTS variety varchar(120),
  ADD COLUMN IF NOT EXISTS soil_ph numeric(4,2) CHECK (soil_ph IS NULL OR soil_ph BETWEEN 3 AND 10),
  ADD COLUMN IF NOT EXISTS bed_width_cm numeric(7,2) CHECK (bed_width_cm IS NULL OR bed_width_cm BETWEEN 50 AND 200),
  ADD COLUMN IF NOT EXISTS bed_height_cm numeric(7,2) CHECK (bed_height_cm IS NULL OR bed_height_cm BETWEEN 10 AND 100),
  ADD COLUMN IF NOT EXISTS ditch_width_cm numeric(7,2) CHECK (ditch_width_cm IS NULL OR ditch_width_cm BETWEEN 20 AND 150),
  ADD COLUMN IF NOT EXISTS spacing_row_cm numeric(7,2) CHECK (spacing_row_cm IS NULL OR spacing_row_cm BETWEEN 20 AND 100),
  ADD COLUMN IF NOT EXISTS spacing_plant_cm numeric(7,2) CHECK (spacing_plant_cm IS NULL OR spacing_plant_cm BETWEEN 20 AND 100),
  ADD COLUMN IF NOT EXISTS planting_pattern varchar(16),
  ADD COLUMN IF NOT EXISTS stake_length_cm integer CHECK (stake_length_cm IS NULL OR stake_length_cm BETWEEN 50 AND 300),
  ADD COLUMN IF NOT EXISTS gendong_distance_cm numeric(7,2) CHECK (gendong_distance_cm IS NULL OR gendong_distance_cm BETWEEN 5 AND 40);
