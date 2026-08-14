"""
Shared PostgreSQL connection pool and context manager for deterministic tools.
"""

import logging
from contextlib import contextmanager
from psycopg2 import pool as pg_pool
from config.settings import settings

logger = logging.getLogger(__name__)

_pool: pg_pool.SimpleConnectionPool | None = None


def get_connection_pool() -> pg_pool.SimpleConnectionPool:
    global _pool
    if _pool is None:
        _pool = pg_pool.SimpleConnectionPool(
            minconn=1, maxconn=10, dsn=settings.postgres_url
        )
    return _pool


@contextmanager
def get_db_cursor():
    """Context manager that yields an active database cursor and manages connection checkout/release."""
    pool = get_connection_pool()
    conn = pool.getconn()
    try:
        with conn.cursor() as cur:
            yield cur
        conn.rollback()
    finally:
        pool.putconn(conn)
