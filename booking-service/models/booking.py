from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class BookingData(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    room_id: int = Field(gt=0)
    title: str = Field(min_length=1)
    start: datetime
    end: datetime

    @model_validator(mode="after")
    def end_after_start(self):
        if self.end <= self.start:
            raise ValueError("end must be after start")
        return self


class Booking(BookingData):
    id: int


bookings: dict[int, Booking] = {}
next_id = 1


def list_bookings(room_id: int | None = None) -> list[Booking]:
    if room_id is None:
        return list(bookings.values())
    return [b for b in bookings.values() if b.room_id == room_id]


def get_booking(booking_id: int) -> Booking:
    return bookings[booking_id]


def _overlaps(room_id: int, start: datetime, end: datetime) -> bool:
    return any(
        b.room_id == room_id and b.start < end and b.end > start
        for b in bookings.values()
    )


def create_booking(data: BookingData) -> Booking:
    global next_id
    if _overlaps(data.room_id, data.start, data.end):
        raise ValueError("time slot overlaps an existing booking")
    booking = Booking(id=next_id, **data.model_dump())
    bookings[next_id] = booking
    next_id += 1
    return booking


def cancel_booking(booking_id: int) -> None:
    del bookings[booking_id]
