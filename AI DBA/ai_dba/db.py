import os, time
from contextlib import contextmanager
import psycopg2
from psycopg2.extras import RealDictCursor

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "aidba"),
    "user": os.getenv("DB_USER", "aidba"),
    "password": os.getenv("DB_PASSWORD", "local_dev_password"),
}

@contextmanager
def connection(autocommit=True):
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = autocommit
    try:
        yield conn
    finally:
        conn.close()

def run_join_query(conn):
    sql = """
    SELECT n.n_name, r.r_name, COUNT(DISTINCT o.o_orderkey) AS order_count,
           SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
    FROM lineitem l
    JOIN orders o ON o.o_orderkey = l.l_orderkey
    JOIN customer c ON c.c_custkey = o.o_custkey
    JOIN nation n ON n.n_nationkey = c.c_nationkey
    JOIN region r ON r.r_regionkey = n.n_regionkey
    WHERE o.o_orderdate >= DATE '2022-01-01'
      AND o.o_orderdate < DATE '2024-01-01'
    GROUP BY n.n_name, r.r_name ORDER BY revenue DESC
    """
    start = time.perf_counter()
    with conn.cursor() as cur:
        cur.execute(sql)
        cur.fetchall()
    return time.perf_counter() - start

def read_telemetry(conn, last_latency=0.0):
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("""
          SELECT
            (SELECT blks_hit FROM pg_stat_database WHERE datname=current_database()) AS blks_hit,
            (SELECT blks_read FROM pg_stat_database WHERE datname=current_database()) AS blks_read,
            (SELECT xact_commit FROM pg_stat_database WHERE datname=current_database()) AS xact_commit,
            (SELECT numbackends FROM pg_stat_database WHERE datname=current_database()) AS numbackends,
            (SELECT count(*) FROM pg_stat_activity WHERE state='active') AS active_queries,
            (SELECT count(*) FROM pg_locks WHERE NOT granted) AS waiting_locks
        """)
        m = dict(cur.fetchone())
        cur.execute("SELECT current_setting('work_mem') AS work_mem, current_setting('maintenance_work_mem') AS maintenance_work_mem, current_setting('random_page_cost') AS random_page_cost, current_setting('max_parallel_workers_per_gather') AS parallel_workers")
        m.update(dict(cur.fetchone()))
    hit, read = float(m.get("blks_hit") or 0), float(m.get("blks_read") or 0)
    m["cache_hit_ratio"] = hit / (hit + read) if hit + read else 0.0
    m["last_latency"] = float(last_latency)
    return m

def apply_safe_action(action):
    # Apply bounded settings at session scope only; no automatic server restart.
    work_mem = int(max(4, min(64, round(float(action[0]) * 30 + 34))))
    maintenance = int(max(16, min(128, round(float(action[1]) * 56 + 72))))
    rpc = max(1.1, min(4.0, 1.1 + (float(action[2]) + 1) * 1.45))
    parallel = int(max(0, min(4, round((float(action[3]) + 1) * 2))))
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('work_mem', %s, false)", (f"{work_mem}MB",))
            cur.execute("SELECT set_config('maintenance_work_mem', %s, false)", (f"{maintenance}MB",))
            cur.execute("SELECT set_config('random_page_cost', %s, false)", (str(rpc),))
            cur.execute("SELECT set_config('max_parallel_workers_per_gather', %s, false)", (str(parallel),))
    return {"work_mem_mb": work_mem, "maintenance_work_mem_mb": maintenance, "random_page_cost": round(rpc,2), "parallel_workers": parallel}
