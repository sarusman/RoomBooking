from concurrent import futures

import config


def serve():
    try:
        import grpc
        import room_pb2
        import room_pb2_grpc
    except ImportError:
        return

    from models.room import get_room

    class RoomCheckerServicer(room_pb2_grpc.RoomCheckerServicer):
        def Check(self, request, context):
            try:
                room = get_room(request.room_id)
                return room_pb2.RoomCheckResponse(exists=True, available=room.available)
            except KeyError:
                return room_pb2.RoomCheckResponse(exists=False, available=False)

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
    room_pb2_grpc.add_RoomCheckerServicer_to_server(RoomCheckerServicer(), server)
    server.add_insecure_port(f"[::]:{config.GRPC_PORT}")
    server.start()
    server.wait_for_termination()
