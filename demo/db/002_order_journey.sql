ALTER TABLE inventory.items ADD COLUMN IF NOT EXISTS unit_price_cents integer NOT NULL DEFAULT 0
    CHECK (unit_price_cents >= 0);
UPDATE inventory.items SET unit_price_cents = CASE sku
    WHEN 'DEMO-001' THEN 1200 WHEN 'DEMO-002' THEN 4500 WHEN 'DEMO-003' THEN 800
    ELSE unit_price_cents END
    WHERE sku IN ('DEMO-001', 'DEMO-002', 'DEMO-003');
CREATE TABLE IF NOT EXISTS inventory.reservations (
    order_id uuid PRIMARY KEY,
    lines jsonb NOT NULL,
    state text NOT NULL CHECK (state IN ('reserved', 'committed', 'released')),
    total_cents bigint NOT NULL CHECK (total_cents >= 0)
);
CREATE SCHEMA IF NOT EXISTS payment;
CREATE TABLE IF NOT EXISTS payment.results (
    order_id uuid PRIMARY KEY,
    amount_cents bigint NOT NULL CHECK (amount_cents >= 0),
    currency text NOT NULL,
    method text NOT NULL,
    state text NOT NULL CHECK (state IN ('approved', 'declined'))
);
CREATE SCHEMA IF NOT EXISTS orders;
CREATE TABLE IF NOT EXISTS orders.records (
    order_id uuid PRIMARY KEY,
    idempotency_key text NOT NULL UNIQUE,
    payload jsonb NOT NULL,
    state text NOT NULL CHECK (state IN ('pending', 'completed', 'insufficient_inventory', 'payment_declined')),
    total_cents bigint
);
