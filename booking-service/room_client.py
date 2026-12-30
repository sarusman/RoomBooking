import config


def check_room(room_id: int) -> tuple[bool, bool]:
    try:
        import grpc
        import room_pb2
        import room_pb2_grpc
    except ImportError:
        raise ConnectionError("gRPC stubs not available — run: make proto")

    try:
        with grpc.insecure_channel(config.ROOM_GRPC_URL) as channel:
            stub = room_pb2_grpc.RoomCheckerStub(channel)
            resp = stub.Check(room_pb2.RoomCheckRequest(room_id=room_id), timeout=3)
            return resp.exists, resp.available
    except grpc.RpcError:
        raise ConnectionError("room-service unreachable")
