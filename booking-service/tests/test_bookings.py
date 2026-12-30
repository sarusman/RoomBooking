import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from fastapi.testclient import TestClient

# Ces tests vident les tables : ils ne visent que la base de test (make test-db).
os.environ.update(
    DB_HOST=os.getenv("TEST_DB_HOST", "localhost"),
    DB_PORT=os.getenv("TEST_DB_PORT", "5433"),
    DB_NAME="bookings_test", DB_USER="postgres", DB_PASSWORD="test",
)

import database
import main


class BookingServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = cls.enterClassContext(TestClient(main.app))

    def setUp(self):
        with database.pool.connection() as conn:
            conn.execute("TRUNCATE bookings")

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

    @patch("controllers.booking_controller.check_room", return_value=(True, True))
    def test_simultaneous_requests_book_once(self, _):
        def book(day):
            return self.client.post("/bookings", json={
                "room_id": 1, "title": "A",
                "start": f"2027-02-{day:02}T09:00:00", "end": f"2027-02-{day:02}T10:00:00",
            }).status_code

        with ThreadPoolExecutor(16) as threads:
            for day in range(1, 11):
                codes = list(threads.map(book, [day] * 16))
                self.assertEqual(sorted(codes), [201] + [409] * 15)

    @patch("controllers.booking_controller.check_room", return_value=(True, True))
    def test_adjacent_slots_and_room_filter(self, _):
        for room, start, end in ((1, "10", "11"), (1, "09", "10"), (2, "09", "10")):
            r = self.client.post("/bookings", json={
                "room_id": room, "title": "A",
                "start": f"2027-02-01T{start}:00:00", "end": f"2027-02-01T{end}:00:00",
            })
            self.assertEqual(r.status_code, 201)
        starts = [b["start"] for b in self.client.get("/bookings?room_id=1").json()]
        self.assertEqual(starts, ["2027-02-01T09:00:00", "2027-02-01T10:00:00"])

    def test_timezone_rejected(self):
        r = self.client.post("/bookings", json={
            "room_id": 1, "title": "X",
            "start": "2027-02-01T09:00:00Z", "end": "2027-02-01T10:00:00Z",
        })
        self.assertEqual(r.status_code, 422)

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
