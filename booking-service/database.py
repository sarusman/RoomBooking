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

SCHEMA = """
    CREATE EXTENSION IF NOT EXISTS btree_gist;
    CREATE TABLE IF NOT EXISTS bookings (
        id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        room_id  INTEGER   NOT NULL,
        title    TEXT      NOT NULL,
        start_at TIMESTAMP NOT NULL,
        end_at   TIMESTAMP NOT NULL,
        CHECK (end_at > start_at),
        -- Garantie par la base : deux replicas ne peuvent pas réserver
        -- le même créneau, même au même instant.
        CONSTRAINT no_overlap EXCLUDE USING gist (
            room_id WITH =, tsrange(start_at, end_at) WITH &&
        )
    );
"""


def init_schema() -> None:
    with pool.connection() as conn:
        # Verrou : plusieurs replicas peuvent démarrer en même temps.
        conn.execute("SELECT pg_advisory_xact_lock(1)")
        conn.execute(SCHEMA)


def connect() -> None:
    pool.open()
    pool.wait(timeout=45)
    init_schema()


def is_ready() -> bool:
    with pool.connection(timeout=2) as conn:
        conn.execute("SELECT 1")
    return True
