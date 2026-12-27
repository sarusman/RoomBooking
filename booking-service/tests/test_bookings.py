import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import main
from models import booking as booking_model


class BookingServiceTests(unittest.TestCase):
    def setUp(self):
        self.original_bookings = booking_model.bookings.copy()
        self.original_next_id = booking_model.next_id
        self.client = TestClient(main.app)

    def tearDown(self):
        self.client.close()
        booking_model.bookings = self.original_bookings
        booking_model.next_id = self.original_next_id

    def test_health(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_list_empty(self):
        self.assertEqual(self.client.get("/bookings").json(), [])

    @patch("controllers.booking_controller.check_room", return_value=(True, True))
    def test_create_and_read(self, _):
        payload = {
            "room_id": 1, "title": "Sprint Review",
            "start": "2027-02-01T09:00:00", "end": "2027-02-01T10:00:00",
        }
        created = self.client.post("/bookings", json=payload)
        self.assertEqual(created.status_code, 201)
        bid = created.json()["id"]
        self.assertEqual(self.client.get(f"/bookings/{bid}").json()["title"], "Sprint Review")

    @patch("controllers.booking_controller.check_room", return_value=(True, True))
    def test_overlap_rejected(self, _):
        self.client.post("/bookings", json={
            "room_id": 1, "title": "A",
            "start": "2027-02-01T09:00:00", "end": "2027-02-01T11:00:00",
        })
        r = self.client.post("/bookings", json={
            "room_id": 1, "title": "B",
            "start": "2027-02-01T10:00:00", "end": "2027-02-01T12:00:00",
        })
        self.assertEqual(r.status_code, 409)

    @patch("controllers.booking_controller.check_room", return_value=(True, True))
    def test_no_overlap_different_rooms(self, _):
        self.client.post("/bookings", json={
            "room_id": 1, "title": "A",
            "start": "2027-02-01T09:00:00", "end": "2027-02-01T11:00:00",
        })
        r = self.client.post("/bookings", json={
            "room_id": 2, "title": "B",
            "start": "2027-02-01T10:00:00", "end": "2027-02-01T12:00:00",
        })
        self.assertEqual(r.status_code, 201)

    @patch("controllers.booking_controller.check_room", return_value=(False, False))
    def test_room_not_found(self, _):
        r = self.client.post("/bookings", json={
            "room_id": 99, "title": "X",
            "start": "2027-02-01T09:00:00", "end": "2027-02-01T10:00:00",
        })
        self.assertEqual(r.status_code, 404)

    @patch("controllers.booking_controller.check_room", return_value=(True, False))
    def test_room_unavailable(self, _):
        r = self.client.post("/bookings", json={
            "room_id": 3, "title": "X",
            "start": "2027-02-01T09:00:00", "end": "2027-02-01T10:00:00",
        })
        self.assertEqual(r.status_code, 409)

    @patch("controllers.booking_controller.check_room", return_value=(True, True))
    def test_cancel(self, _):
        r = self.client.post("/bookings", json={
            "room_id": 1, "title": "A",
            "start": "2027-02-01T09:00:00", "end": "2027-02-01T10:00:00",
        })
        bid = r.json()["id"]
        self.assertEqual(self.client.delete(f"/bookings/{bid}").status_code, 204)
        self.assertEqual(self.client.get(f"/bookings/{bid}").status_code, 404)

    def test_unknown_booking(self):
        self.assertEqual(self.client.get("/bookings/999").status_code, 404)
        self.assertEqual(self.client.delete("/bookings/999").status_code, 404)

    def test_invalid_dates(self):
        r = self.client.post("/bookings", json={
            "room_id": 1, "title": "X",
            "start": "2027-02-01T10:00:00", "end": "2027-02-01T09:00:00",
        })
        self.assertEqual(r.status_code, 422)

    def test_invalid_body(self):
        self.assertEqual(self.client.post("/bookings", json={}).status_code, 422)
        for bad in ({"room_id": 0}, {"title": " "}, {"room_id": "abc"}):
            with self.subTest(bad=bad):
                data = {"room_id": 1, "title": "X",
                        "start": "2027-02-01T09:00:00", "end": "2027-02-01T10:00:00",
                        **bad}
                self.assertEqual(self.client.post("/bookings", json=data).status_code, 422)


if __name__ == "__main__":
    unittest.main()
