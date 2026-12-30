FROM python:3.12-slim AS proto
WORKDIR /proto
COPY proto/room.proto .
RUN pip install --no-cache-dir grpcio-tools==1.68.1 \
    && python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. room.proto

FROM python:3.12-slim
WORKDIR /app
COPY booking-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --from=proto /proto/room_pb2.py /proto/room_pb2_grpc.py ./
COPY booking-service/config.py booking-service/database.py booking-service/main.py booking-service/room_client.py ./
COPY booking-service/models/ ./models/
COPY booking-service/views/ ./views/
COPY booking-service/controllers/ ./controllers/
EXPOSE 8001
CMD ["python", "main.py"]
