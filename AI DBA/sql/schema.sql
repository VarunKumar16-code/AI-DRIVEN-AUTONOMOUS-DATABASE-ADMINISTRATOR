CREATE TABLE IF NOT EXISTS region (r_regionkey INTEGER PRIMARY KEY, r_name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS nation (n_nationkey INTEGER PRIMARY KEY, n_name TEXT NOT NULL, n_regionkey INTEGER REFERENCES region(r_regionkey));
CREATE TABLE IF NOT EXISTS customer (c_custkey BIGINT PRIMARY KEY, c_name TEXT NOT NULL, c_nationkey INTEGER REFERENCES nation(n_nationkey), c_acctbal NUMERIC(12,2));
CREATE TABLE IF NOT EXISTS orders (o_orderkey BIGINT PRIMARY KEY, o_custkey BIGINT REFERENCES customer(c_custkey), o_orderdate DATE NOT NULL, o_totalprice NUMERIC(12,2), o_status CHAR(1));
CREATE TABLE IF NOT EXISTS lineitem (l_orderkey BIGINT REFERENCES orders(o_orderkey), l_linenumber INTEGER, l_quantity NUMERIC(12,2), l_extendedprice NUMERIC(12,2), l_discount NUMERIC(5,2), l_shipdate DATE, PRIMARY KEY (l_orderkey, l_linenumber));

INSERT INTO region VALUES (1,'AFRICA'),(2,'AMERICA'),(3,'ASIA'),(4,'EUROPE'),(5,'MIDDLE EAST') ON CONFLICT DO NOTHING;
INSERT INTO nation VALUES (1,'INDIA',3),(2,'UNITED STATES',2),(3,'GERMANY',4),(4,'BRAZIL',2),(5,'JAPAN',3) ON CONFLICT DO NOTHING;
INSERT INTO customer SELECT i, 'Customer ' || i, ((i % 5) + 1), ((i * 17) % 100000)::numeric / 10 FROM generate_series(1,5000) AS g(i) ON CONFLICT DO NOTHING;
INSERT INTO orders SELECT i, ((i % 5000) + 1), DATE '2020-01-01' + ((i % 1800)::int), ((i * 31) % 100000)::numeric / 10, (ARRAY['O','F','P'])[(i % 3) + 1] FROM generate_series(1,30000) AS g(i) ON CONFLICT DO NOTHING;
INSERT INTO lineitem SELECT o.o_orderkey, n, ((o.o_orderkey+n)%50+1)::numeric, (((o.o_orderkey*n)%100000)+100)::numeric/10, ((n%10)::numeric/100), o.o_orderdate+(n*3) FROM orders o CROSS JOIN generate_series(1,3) AS x(n) ON CONFLICT DO NOTHING;
CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(o_custkey);
CREATE INDEX IF NOT EXISTS idx_orders_date ON orders(o_orderdate);
CREATE INDEX IF NOT EXISTS idx_customer_nation ON customer(c_nationkey);
CREATE INDEX IF NOT EXISTS idx_nation_region ON nation(n_regionkey);
ANALYZE;
