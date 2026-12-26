CREATE SCHEMA IF NOT EXISTS inventory;

CREATE TABLE inventory.items (
    sku text PRIMARY KEY,
    name text NOT NULL,
    available integer NOT NULL CHECK (available >= 0)
);

INSERT INTO inventory.items (sku, name, available) VALUES
    ('DEMO-001', 'Notebook', 100),
    ('DEMO-002', 'Desk lamp', 50),
    ('DEMO-003', 'Cable', 200);
