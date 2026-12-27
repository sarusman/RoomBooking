from datetime import datetime

from pydantic import BaseModel


class BookingView(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    room_id: int
    title: str
    start: datetime
    end: datetime
