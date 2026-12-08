"""Проверки правил бронирования без базы данных."""
from datetime import datetime

import pytest

from app.models import Booking
from app.service import book_room

pytestmark = pytest.mark.unit


def at(time):
    return datetime.fromisoformat(f"2026-01-01T{time}")


def test_free_slot(room, fake_rooms, fake_bookings):
    start, end = at("10:00"), at("11:00")
    booking = book_room(room.id, "Анна", start, end, fake_rooms, fake_bookings)
    assert fake_bookings.added == [booking]
    assert (booking.room_id, booking.organizer) == (room.id, "Анна")
    assert (booking.start_time, booking.end_time) == (start, end)


def test_missing_room(fake_rooms, fake_bookings):
    before = fake_bookings.added.copy()
    with pytest.raises(LookupError):
        book_room(404, "Анна", at("10:00"), at("11:00"), fake_rooms, fake_bookings)
    assert fake_bookings.added == before


@pytest.mark.parametrize("end", ["10:00", "09:59"], ids=["empty", "reversed"])
def test_invalid_interval(end, room, fake_rooms, fake_bookings):
    before = fake_bookings.added.copy()
    with pytest.raises(ValueError):
        book_room(room.id, "Анна", at("10:00"), at(end), fake_rooms, fake_bookings)
    assert fake_bookings.added == before


@pytest.mark.parametrize(("start", "end", "overlaps"), [
    ("09:00", "10:00", False),
    ("11:00", "12:00", False),
    ("10:30", "11:30", True),
    ("09:30", "10:30", True),
    ("10:00", "11:00", True),
    ("09:00", "12:00", True),
    ("10:15", "10:45", True),
    ("10:00", "10:30", True),
    ("10:30", "11:00", True),
    ("09:00", "10:00:01", True),
    ("11:00:01", "12:00", False),
])
def test_interval_boundaries(start, end, overlaps, room, fake_rooms, fake_bookings):
    existing = Booking(room_id=room.id, organizer="Анна",
                       start_time=at("10:00"), end_time=at("11:00"))
    fake_bookings.add(existing)
    before = fake_bookings.added.copy()
    if overlaps:
        with pytest.raises(ValueError, match="уже забронирована"):
            book_room(room.id, "Борис", at(start), at(end), fake_rooms, fake_bookings)
        assert fake_bookings.added == before
    else:
        booking = book_room(room.id, "Борис", at(start), at(end), fake_rooms, fake_bookings)
        assert fake_bookings.added == [existing, booking]
