CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('user','admin')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY,
    category_name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    brand TEXT NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    description TEXT NOT NULL DEFAULT '',
    image_url TEXT NOT NULL DEFAULT '',
    specifications TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS sellers (
    id INTEGER PRIMARY KEY,
    seller_name TEXT NOT NULL UNIQUE,
    seller_website TEXT NOT NULL DEFAULT '',
    seller_logo TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS product_prices (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    seller_id INTEGER NOT NULL REFERENCES sellers(id) ON DELETE CASCADE,
    price INTEGER NOT NULL CHECK (price > 0),          -- whole rupees
    original_price INTEGER CHECK (original_price IS NULL OR original_price >= price),
    offer_description TEXT NOT NULL DEFAULT '',
    delivery_info TEXT,
    stock_status TEXT NOT NULL DEFAULT 'in_stock'
        CHECK (stock_status IN ('in_stock','limited','out_of_stock')),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (product_id, seller_id)
);
CREATE TABLE IF NOT EXISTS price_history (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    seller_id INTEGER NOT NULL REFERENCES sellers(id) ON DELETE CASCADE,
    price INTEGER NOT NULL CHECK (price > 0),
    recorded_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS offers (
    id INTEGER PRIMARY KEY,
    product_price_id INTEGER NOT NULL REFERENCES product_prices(id) ON DELETE CASCADE,
    offer_type TEXT NOT NULL,
    offer_description TEXT NOT NULL,
    eligibility TEXT NOT NULL DEFAULT '',
    valid_until TEXT
);
CREATE TABLE IF NOT EXISTS benchmark_results (
    id INTEGER PRIMARY KEY,
    workload TEXT NOT NULL,
    algorithm TEXT NOT NULL,
    size INTEGER NOT NULL,
    repetitions INTEGER NOT NULL,
    build_ms REAL NOT NULL,
    operation_ms REAL NOT NULL,
    total_ms REAL NOT NULL,
    memory_kb REAL NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id);
CREATE INDEX IF NOT EXISTS idx_prices_product ON product_prices(product_id);
CREATE INDEX IF NOT EXISTS idx_prices_price ON product_prices(price);
CREATE INDEX IF NOT EXISTS idx_history_product ON price_history(product_id, recorded_at);
CREATE INDEX IF NOT EXISTS idx_offers_price ON offers(product_price_id);
