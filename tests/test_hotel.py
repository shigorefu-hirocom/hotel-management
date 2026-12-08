from concurrent.futures import ThreadPoolExecutor
from datetime import date

import pytest

from hotel.booking import BookingError
from hotel.database import Database
from hotel.pricing import Pricing
from seed import seed


@pytest.fixture
def hotel(tmp_path):
    database = Database(tmp_path / "test.db")
    seed(database)
    return database


@pytest.mark.parametrize("start,end", [
    ("2026-02-30", "2026-03-03"),
    ("20261210", "2026-12-12"),
    ("2026-12-12", "2026-12-12"),
    ("2026-12-13", "2026-12-12"),
])
def test_invalid_stay(start, end):
    with pytest.raises(BookingError):
        Pricing.for_stay(start, end, 6000)


def test_seed_is_repeatable(hotel):
    assert seed(hotel) is False
    assert len(hotel.rooms()) == 10
    assert len(hotel.bookings()) == 40
    assert sum(booking.status == "paid" for booking in hotel.bookings()) == 28


def test_booking_keeps_its_price(hotel):
    booking = hotel.create_booking("101", "架空", "2026-12-10", "2026-12-12")
    assert booking.total_yen == 12000
    with hotel.connection(write=True) as connection:
        connection.execute("UPDATE rooms SET nightly_rate = ? WHERE number = ?", (8000, "101"))
    assert hotel.bookings()[0] == booking


def test_overlap_and_checkout_day(hotel):
    hotel.create_booking("101", "架空", "2026-12-10", "2026-12-12")
    with pytest.raises(BookingError):
        hotel.create_booking("101", "架空", "2026-12-11", "2026-12-13")
    booking = hotel.create_booking("101", "架空", "2026-12-12", "2026-12-13")
    assert booking.total_yen == 6000


def test_unpaid_cancellation_releases_room(hotel):
    booking = hotel.create_booking("101", "架空", "2026-12-10", "2026-12-12")
    hotel.cancel(booking.id)
    assert hotel.bookings()[0].status == "cancelled"
    assert "101" in {room.number for room in hotel.available_rooms("2026-12-10", "2026-12-12")}
    with pytest.raises(BookingError):
        hotel.mark_paid(booking.id)


def test_paid_booking_cannot_be_cancelled_or_paid_again(hotel):
    booking = hotel.create_booking("101", "架空", "2026-12-10", "2026-12-12")
    hotel.mark_paid(booking.id)
    assert hotel.bookings()[0].paid_on == date.today().isoformat()
    with pytest.raises(BookingError):
        hotel.cancel(booking.id)
    with pytest.raises(BookingError):
        hotel.mark_paid(booking.id)


def test_stale_quote_is_rejected(hotel):
    quote = Pricing.for_stay("2026-12-10", "2026-12-12", 5000)
    with pytest.raises(BookingError, match="料金が変わりました"):
        hotel.create_booking("101", "架空", "2026-12-10", "2026-12-12", expected_price=quote)
    assert len(hotel.bookings()) == 40


def test_two_concurrent_requests_cannot_book_the_same_room(hotel):
    def reserve():
        try:
            hotel.create_booking("101", "架空", "2026-12-10", "2026-12-12")
            return True
        except BookingError:
            return False

    with ThreadPoolExecutor(max_workers=2) as workers:
        results = list(workers.map(lambda _: reserve(), range(2)))
    assert results.count(True) == 1
