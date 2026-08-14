-- ============================================================
-- Schema: Adaptive Retail RAG — Tool Layer
-- ============================================================

-- Extensions for fuzzy matching
CREATE EXTENSION IF NOT EXISTS pg_trgm;

DROP TABLE IF EXISTS reward_rules CASCADE;
DROP TABLE IF EXISTS deals       CASCADE;
DROP TABLE IF EXISTS cards       CASCADE;
DROP TABLE IF EXISTS products    CASCADE;

-- ------------------------------------------------------------
-- Products
-- ------------------------------------------------------------
CREATE TABLE products (
    product_id   TEXT PRIMARY KEY,
    product      TEXT NOT NULL,
    brand        TEXT NOT NULL,
    category     TEXT NOT NULL,
    description  TEXT,

    -- Full-text search vector (auto-maintained)
    search_vector tsvector GENERATED ALWAYS AS (
        setweight(to_tsvector('english', coalesce(product, '')),  'A') ||
        setweight(to_tsvector('english', coalesce(brand, '')),    'B') ||
        setweight(to_tsvector('english', coalesce(category, '')), 'C') ||
        setweight(to_tsvector('english', coalesce(description, '')), 'C')
    ) STORED
);

-- ------------------------------------------------------------
-- Deals
-- brand / category / product come through product_id.
-- discount  = flat price reduction (deal_price = base_price - discount)
-- cashback  = amount returned after purchase (deal_price = base_price)
-- ------------------------------------------------------------
CREATE TABLE deals (
    deal_id      TEXT PRIMARY KEY,
    product_id   TEXT NOT NULL REFERENCES products(product_id),
    source       TEXT NOT NULL,
    base_price   NUMERIC NOT NULL,
    discount     NUMERIC NOT NULL DEFAULT 0,
    cashback     NUMERIC NOT NULL DEFAULT 0,
    deal_price   NUMERIC NOT NULL,
    description  TEXT
);

-- ------------------------------------------------------------
-- Cards
-- ------------------------------------------------------------
CREATE TABLE cards (
    card_id    TEXT PRIMARY KEY,
    card_name  TEXT NOT NULL,

    search_vector tsvector GENERATED ALWAYS AS (
        to_tsvector('english', coalesce(card_name, ''))
    ) STORED
);

-- ------------------------------------------------------------
-- Reward rules
-- One row per (card, category).
-- multiplier = fraction (e.g. 0.05 for 5 %)
-- cap        = maximum reward in ₹
-- ------------------------------------------------------------
CREATE TABLE reward_rules (
    rule_id    TEXT PRIMARY KEY,
    card_id    TEXT NOT NULL REFERENCES cards(card_id),
    category   TEXT NOT NULL,
    multiplier NUMERIC NOT NULL,
    cap        NUMERIC NOT NULL,
    UNIQUE (card_id, category)
);

-- ============================================================
-- Indexes
-- ============================================================

-- FTS indexes
CREATE INDEX idx_products_search   ON products  USING GIN (search_vector);
CREATE INDEX idx_cards_search      ON cards     USING GIN (search_vector);

-- Trigram indexes (fuzzy matching)
CREATE INDEX idx_products_name_trgm  ON products USING GIN (product  gin_trgm_ops);
CREATE INDEX idx_products_brand_trgm ON products USING GIN (brand    gin_trgm_ops);
CREATE INDEX idx_cards_name_trgm     ON cards    USING GIN (card_name gin_trgm_ops);

-- Standard lookup indexes
CREATE INDEX idx_products_brand    ON products(brand);
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_deals_product_id  ON deals(product_id);
CREATE INDEX idx_reward_rules_card ON reward_rules(card_id);
CREATE INDEX idx_reward_rules_cat  ON reward_rules(category);
