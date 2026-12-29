-- Monitor Palawija Pro: langganan notifikasi (pengingat jadwal di HP). Aman dijalankan ulang.
CREATE TABLE IF NOT EXISTS public.palawija_push_subscriptions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  owner_id uuid NOT NULL REFERENCES neon_auth."user"(id) ON DELETE CASCADE,
  endpoint text NOT NULL UNIQUE,
  p256dh text NOT NULL,
  auth text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS palawija_push_owner_idx ON public.palawija_push_subscriptions(owner_id);
