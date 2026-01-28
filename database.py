import os
from contextlib import contextmanager
from functools import cache
from typing import Iterator

import psycopg
from psycopg.rows import dict_row


@cache
def all_languages() -> list[dict[str, str]]:
    with get_db() as conn:
        return conn.execute("SELECT code, name FROM language ORDER BY name").fetchall()


@contextmanager
def get_db(row_factory=dict_row) -> Iterator[psycopg.Connection]:
    conn = psycopg.connect(
        host=os.environ["POSTGRES_HOST"],
        port=os.getenv("POSTGRES_PORT"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        dbname=os.getenv("POSTGRES_DB"),
        row_factory=row_factory,
        options="-c search_path=public,train_travel",
    )
    try:
        yield conn
    finally:
        conn.close()
