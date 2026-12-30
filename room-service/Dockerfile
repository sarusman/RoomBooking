FROM python:3.12-slim AS proto
WORKDIR /proto
COPY proto/room.proto .
RUN pip install --no-cache-dir grpcio-tools==1.68.1 \
    && python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. room.proto

FROM python:3.12-slim
WORKDIR /app
COPY room-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --from=proto /proto/room_pb2.py /proto/room_pb2_grpc.py ./
COPY room-service/config.py room-service/database.py room-service/main.py room-service/grpc_server.py ./
COPY room-service/models/ ./models/
COPY room-service/views/ ./views/
COPY room-service/controllers/ ./controllers/
EXPOSE 8000 50051
CMD ["python", "main.py"]
