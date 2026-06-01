from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Generator

import psycopg2
import psycopg2.extras
from psycopg2 import pool as pg_pool

DATABASE_URL: str = os.environ.get("DATABASE_URL", "")

_pool: pg_pool.SimpleConnectionPool | None = None


def _get_pool() -> pg_pool.SimpleConnectionPool:
    global _pool
    if _pool is None:
        if not DATABASE_URL:
            raise RuntimeError(
                "DATABASE_URL is not set. Start Postgres via docker-compose or "
                "set DATABASE_URL=postgresql://user:pass@host/dbname in .env"
            )
        _pool = pg_pool.SimpleConnectionPool(
            minconn=1,
            maxconn=10,
            dsn=DATABASE_URL,
        )
    return _pool


@contextmanager
def get_cursor() -> Generator:
    """Yield a dict-cursor, auto-commit, and return the connection to the pool."""
    pool = _get_pool()
    conn = pool.getconn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        pool.putconn(conn)


def is_available() -> bool:
    """Return True if a DB connection can be established."""
    try:
        with get_cursor():
            return True
    except Exception:
        return False
