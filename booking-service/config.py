import os

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8001"))
ROOM_GRPC_URL = os.getenv("ROOM_GRPC_URL", "room-service:50051")
