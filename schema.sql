-- 星語塔羅 (Starlight Tarot) — Postgres 建表 SQL
-- 適用：Supabase (SQL Editor) 或 Neon (SQL Editor)

CREATE TABLE IF NOT EXISTS tarot_readings (
    id BIGSERIAL PRIMARY KEY,
    question TEXT NOT NULL,
    spread_type VARCHAR(32) NOT NULL CHECK (spread_type IN ('single', 'three_card')),
    cards JSONB NOT NULL,
    interpretation TEXT NOT NULL,
    ai_provider VARCHAR(32) NOT NULL DEFAULT 'builtin',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 加速依時間倒序查詢歷史紀錄
CREATE INDEX IF NOT EXISTS idx_tarot_readings_created_at
    ON tarot_readings (created_at DESC);

-- 若你未來在 Supabase 開啟 RLS，可依需求建立政策：
-- ALTER TABLE tarot_readings ENABLE ROW LEVEL SECURITY;
