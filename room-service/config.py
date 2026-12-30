import os

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
GRPC_PORT = int(os.getenv("GRPC_PORT", "50051"))

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "rooms")
DB_USER = os.getenv("DB_USER", "rooms")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
