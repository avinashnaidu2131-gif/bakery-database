-- Made-up sample data.
INSERT INTO customers VALUES
 (1, 'Ravi Kumar',  '9000000001'),
 (2, 'Meena Selvi', '9000000002'),
 (3, 'Joseph Raj',  '9000000003');
INSERT INTO categories VALUES (1, 'Cakes'), (2, 'Bread');
INSERT INTO products VALUES
 (1, 1, 'Plum cake',       35000),
 (2, 1, 'Chocolate cake',  50000),
 (3, 2, 'Milk bread',       4500),
 (4, 2, 'Wheat bread',      5000);
INSERT INTO orders (order_id, customer_id, order_date, due_date, status) VALUES
 (1, 1, '2026-12-01', '2026-12-05', 'delivered'),
 (2, 2, '2026-12-10', '2026-12-20', 'placed'),
 (3, 3, '2026-12-11', '2026-12-12', 'cancelled'),
 (4, 1, '2026-12-12', '2026-12-24', 'placed');
INSERT INTO order_items VALUES
 (1, 1, 2, 35000), (1, 3, 1, 4500), (2, 2, 1, 50000),
 (3, 4, 3, 5000),  (4, 1, 1, 35000), (4, 2, 1, 50000);
INSERT INTO payments VALUES
 (1, 1, 74500, 'cash', '2026-12-05'),
 (2, 2, 20000, 'upi',  '2026-12-10');
