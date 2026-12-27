import threading
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

import config
from controllers.room_controller import router
from grpc_server import serve


@asynccontextmanager
async def lifespan(app):
    threading.Thread(target=serve, daemon=True).start()
    yield


app = FastAPI(title="Room Service", version="2.0.0", lifespan=lifespan)
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(app, host=config.HOST, port=config.PORT)
