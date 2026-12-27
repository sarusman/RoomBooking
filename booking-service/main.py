import uvicorn
from fastapi import FastAPI

import config
from controllers.booking_controller import router

app = FastAPI(title="Booking Service", version="1.0.0")
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(app, host=config.HOST, port=config.PORT)
