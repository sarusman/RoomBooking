from psycopg.errors import ExclusionViolation
from pydantic import BaseModel, ConfigDict, Field, NaiveDatetime, model_validator

from database import pool


class BookingData(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    room_id: int = Field(gt=0, le=2_147_483_647)  # int32 en gRPC
    title: str = Field(min_length=1)
    # Heure locale du bâtiment, sans fuseau.
    start: NaiveDatetime
    end: NaiveDatetime

    @model_validator(mode="after")
    def end_after_start(self):
        if self.end <= self.start:
            raise ValueError("end must be after start")
        return self


class Booking(BookingData):
    id: int


COLUMNS = 'id, room_id, title, start_at AS "start", end_at AS "end"'


def list_bookings(room_id: int | None = None) -> list[Booking]:
    with pool.connection() as conn:
        rows = conn.execute(
            f"SELECT {COLUMNS} FROM bookings"
            " WHERE %(room_id)s::bigint IS NULL OR room_id = %(room_id)s"
            " ORDER BY start_at, id",
            {"room_id": room_id},
        ).fetchall()
    return [Booking(**row) for row in rows]


def get_booking(booking_id: int) -> Booking:
    with pool.connection() as conn:
        row = conn.execute(
            f"SELECT {COLUMNS} FROM bookings WHERE id = %s", (booking_id,)
        ).fetchone()
    if row is None:
        raise KeyError(booking_id)
    return Booking(**row)


def create_booking(data: BookingData) -> Booking:
    try:
        with pool.connection() as conn:
            # Une insertion à la fois par salle : sans ce verrou, des demandes
            # simultanées s'interbloquent en vérifiant la contrainte no_overlap.
            conn.execute("SELECT pg_advisory_xact_lock(2, %s::int)", (data.room_id,))
            row = conn.execute(
                "INSERT INTO bookings (room_id, title, start_at, end_at)"
                " VALUES (%(room_id)s, %(title)s, %(start)s, %(end)s)"
                f" RETURNING {COLUMNS}",
                data.model_dump(),
            ).fetchone()
    except ExclusionViolation:
        raise ValueError("Ce créneau est déjà réservé") from None
    return Booking(**row)


def cancel_booking(booking_id: int) -> None:
    with pool.connection() as conn:
        deleted = conn.execute("DELETE FROM bookings WHERE id = %s", (booking_id,))
    if deleted.rowcount == 0:
        raise KeyError(booking_id)
