-- A later change to a database that already holds data.
ALTER TABLE orders ADD COLUMN notes TEXT NOT NULL DEFAULT '';

-- Indexes for the lookups the application makes often.
CREATE INDEX idx_orders_customer ON orders (customer_id);
CREATE INDEX idx_orders_due      ON orders (due_date, status);
CREATE INDEX idx_payments_order  ON payments (order_id);
