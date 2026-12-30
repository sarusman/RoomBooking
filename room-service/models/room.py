"""Données des salles et opérations sur le stockage dans PostgreSQL."""

from pydantic import BaseModel, ConfigDict, Field

from database import pool


class RoomData(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: str = Field(min_length=1)
    capacity: int = Field(gt=0)
    floor: int
    equipment: list[str] = Field(default_factory=list)
    available: bool = True


class Room(RoomData):
    id: int


def _one(row) -> Room:
    if row is None:
        raise KeyError("room not found")
    return Room(**row)


def list_rooms(min_capacity: int = 1, available: bool | None = None) -> list[Room]:
    with pool.connection() as conn:
        rows = conn.execute(
            "SELECT * FROM rooms WHERE capacity >= %(capacity)s"
            " AND (%(available)s::boolean IS NULL OR available = %(available)s)"
            " ORDER BY id",
            {"capacity": min_capacity, "available": available},
        ).fetchall()
    return [Room(**row) for row in rows]


def get_room(room_id: int) -> Room:
    with pool.connection() as conn:
        return _one(conn.execute(
            "SELECT * FROM rooms WHERE id = %s", (room_id,)
        ).fetchone())


def create_room(data: RoomData) -> Room:
    with pool.connection() as conn:
        return _one(conn.execute(
            "INSERT INTO rooms (name, capacity, floor, equipment, available)"
            " VALUES (%(name)s, %(capacity)s, %(floor)s, %(equipment)s, %(available)s)"
            " RETURNING *",
            data.model_dump(),
        ).fetchone())


def update_room(room_id: int, data: RoomData) -> Room:
    with pool.connection() as conn:
        return _one(conn.execute(
            "UPDATE rooms SET name = %(name)s, capacity = %(capacity)s,"
            " floor = %(floor)s, equipment = %(equipment)s, available = %(available)s"
            " WHERE id = %(id)s RETURNING *",
            {**data.model_dump(), "id": room_id},
        ).fetchone())


def delete_room(room_id: int) -> None:
    with pool.connection() as conn:
        _one(conn.execute(
            "DELETE FROM rooms WHERE id = %s RETURNING *", (room_id,)
        ).fetchone())
