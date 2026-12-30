import os

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8001"))
ROOM_GRPC_URL = os.getenv("ROOM_GRPC_URL", "room-service:50051")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "bookings")
DB_USER = os.getenv("DB_USER", "bookings")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
