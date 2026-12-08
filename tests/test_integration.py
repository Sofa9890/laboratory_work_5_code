"""Сервис и оба репозитория работают в одной транзакции PostgreSQL."""
from datetime import datetime

import pytest
from sqlalchemy import select

from app.models import Booking, Room
from app.repositories import BookingRepository, RoomRepository
from app.service import book_room


@pytest.mark.integration
def test_booking_is_saved(db_session):
    room = Room(name="Алтай", capacity=8)
    db_session.add(room)
    db_session.flush()
    start = datetime(2026, 1, 1, 10)
    end = datetime(2026, 1, 1, 11)
    booking = book_room(room.id, "Анна", start, end,
                        RoomRepository(db_session), BookingRepository(db_session))
    row = db_session.execute(
        select(Booking.id, Booking.start_time, Booking.end_time, Booking.organizer)
        .where(Booking.room_id == room.id)
    ).one()
    assert tuple(row) == (booking.id, start, end, "Анна")
