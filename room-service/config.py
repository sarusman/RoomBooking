import os

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
GRPC_PORT = int(os.getenv("GRPC_PORT", "50051"))
