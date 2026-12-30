"""Connexion à PostgreSQL et création du schéma."""

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

import config

pool = ConnectionPool(
    kwargs={
        "host": config.DB_HOST,
        "port": config.DB_PORT,
        "dbname": config.DB_NAME,
        "user": config.DB_USER,
        "password": config.DB_PASSWORD,
        "connect_timeout": 5,
        "row_factory": dict_row,
    },
    min_size=1,
    max_size=5,
    timeout=5,
    # Remplace les connexions mortes après un redémarrage de PostgreSQL.
    check=ConnectionPool.check_connection,
    open=False,
)

INITIAL_ROOMS = [
    ("A101", 30, 1, ["Vidéoprojecteur", "Wi-Fi"], True),
    ("B205", 15, 2, ["Tableau blanc", "Wi-Fi"], True),
    ("C302", 40, 3, ["Ordinateurs", "Vidéoprojecteur"], False),
]


def init_schema() -> None:
    with pool.connection() as conn:
        conn.execute("SELECT pg_advisory_xact_lock(1)")
        if conn.execute("SELECT to_regclass('rooms') AS t").fetchone()["t"]:
            return
        conn.execute("""
            CREATE TABLE rooms (
                id        INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                name      TEXT    NOT NULL,
                capacity  INTEGER NOT NULL CHECK (capacity > 0),
                floor     INTEGER NOT NULL,
                equipment TEXT[]  NOT NULL DEFAULT '{}',
                available BOOLEAN NOT NULL DEFAULT TRUE
            )
        """)
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO rooms (name, capacity, floor, equipment, available)"
                " VALUES (%s, %s, %s, %s, %s)",
                INITIAL_ROOMS,
            )


def connect() -> None:
    pool.open()
    pool.wait(timeout=45)
    init_schema()


def is_ready() -> bool:
    with pool.connection(timeout=2) as conn:
        conn.execute("SELECT 1")
    return True
