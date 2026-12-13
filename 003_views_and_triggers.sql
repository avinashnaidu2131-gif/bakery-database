-- Total, paid and balance for each order, so the application never repeats this sum.
CREATE VIEW order_summary AS
SELECT o.order_id, c.full_name, c.phone, o.due_date, o.status,
       COALESCE((SELECT SUM(quantity * unit_price_paise) FROM order_items i
                 WHERE i.order_id = o.order_id), 0) AS total_paise,
       COALESCE((SELECT SUM(amount_paise) FROM payments p
                 WHERE p.order_id = o.order_id), 0) AS paid_paise,
       COALESCE((SELECT SUM(quantity * unit_price_paise) FROM order_items i
                 WHERE i.order_id = o.order_id), 0)
     - COALESCE((SELECT SUM(amount_paise) FROM payments p
                 WHERE p.order_id = o.order_id), 0) AS balance_paise,
       CASE WHEN o.status = 'cancelled' THEN 0 ELSE
           COALESCE((SELECT SUM(quantity * unit_price_paise) FROM order_items i
                     WHERE i.order_id = o.order_id), 0)
         - COALESCE((SELECT SUM(amount_paise) FROM payments p
                     WHERE p.order_id = o.order_id), 0)
       END AS due_paise   -- what the customer still has to pay
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id;

-- Units and revenue per product, ignoring cancelled orders.
CREATE VIEW product_sales AS
SELECT p.product_name,
       SUM(i.quantity)                      AS units,
       SUM(i.quantity * i.unit_price_paise) AS revenue_paise
FROM order_items i
JOIN orders   o ON o.order_id   = i.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.status <> 'cancelled'
GROUP BY p.product_id, p.product_name;

-- An order can never be paid more than it costs. A CHECK cannot look at other tables.
CREATE TRIGGER payment_insert_limit AFTER INSERT ON payments
WHEN (SELECT balance_paise FROM order_summary WHERE order_id = NEW.order_id) < 0
BEGIN SELECT RAISE(ABORT, 'payment exceeds order total'); END;

CREATE TRIGGER payment_update_limit AFTER UPDATE ON payments
WHEN (SELECT balance_paise FROM order_summary WHERE order_id = NEW.order_id) < 0
BEGIN SELECT RAISE(ABORT, 'payment exceeds order total'); END;

CREATE TRIGGER item_update_limit AFTER UPDATE ON order_items
WHEN (SELECT balance_paise FROM order_summary WHERE order_id = OLD.order_id) < 0
BEGIN SELECT RAISE(ABORT, 'order total would fall below amount paid'); END;

CREATE TRIGGER item_delete_limit AFTER DELETE ON order_items
WHEN (SELECT balance_paise FROM order_summary WHERE order_id = OLD.order_id) < 0
BEGIN SELECT RAISE(ABORT, 'order total would fall below amount paid'); END;
