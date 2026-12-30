from fastapi import APIRouter, HTTPException, Response

import database
from models.booking import BookingData, cancel_booking, create_booking, get_booking, list_bookings
from room_client import check_room
from views.booking_view import BookingView

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/ready")
def ready():
    """Prêt à recevoir du trafic : la base répond (sinon 503, voir main.py)."""
    database.is_ready()
    return {"status": "ready"}


@router.get("/bookings", response_model=list[BookingView])
def get_bookings(room_id: int | None = None):
    return list_bookings(room_id)


@router.get("/bookings/{booking_id}", response_model=BookingView)
def get_booking_by_id(booking_id: int):
    try:
        return get_booking(booking_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Réservation introuvable") from None


@router.post("/bookings", response_model=BookingView, status_code=201)
def add_booking(data: BookingData):
    try:
        exists, available = check_room(data.room_id)
    except ConnectionError as e:
        raise HTTPException(status_code=503, detail=str(e)) from None
    if not exists:
        raise HTTPException(status_code=404, detail="Salle introuvable")
    if not available:
        raise HTTPException(status_code=409, detail="Salle indisponible")
    try:
        return create_booking(data)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e)) from None


@router.delete("/bookings/{booking_id}", status_code=204)
def remove_booking(booking_id: int):
    try:
        cancel_booking(booking_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Réservation introuvable") from None
    return Response(status_code=204)
