import threading
from contextlib import asynccontextmanager

import psycopg
import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse

import config
import database
from controllers.room_controller import router
from grpc_server import serve


@asynccontextmanager
async def lifespan(app):
    database.connect()
    threading.Thread(target=serve, daemon=True).start()
    yield
    database.pool.close()


app = FastAPI(title="Room Service", version="3.0.0", lifespan=lifespan)
app.include_router(router)


@app.exception_handler(psycopg.OperationalError)
def database_unavailable(request, exc):
    return JSONResponse({"detail": "Base de données indisponible"}, status_code=503)


@app.exception_handler(psycopg.DataError)
def invalid_data(request, exc):
    return JSONResponse({"detail": "Valeur refusée par la base de données"}, status_code=422)

if __name__ == "__main__":
    uvicorn.run(app, host=config.HOST, port=config.PORT)
