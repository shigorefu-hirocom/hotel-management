import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from .booking import Booking, BookingError, nights_between
from .pricing import Pricing
from .room import Room


DEFAULT_DB = Path(__file__).resolve().parents[1] / "data" / "hotel.db"
SCHEMA = (
    """CREATE TABLE rooms (
        number TEXT PRIMARY KEY,
        kind TEXT NOT NULL,
        nightly_rate INTEGER NOT NULL CHECK (nightly_rate > 0)
    )""",
    """CREATE TABLE bookings (
        id INTEGER PRIMARY KEY,
        room_number TEXT NOT NULL REFERENCES rooms(number),
        guest_name TEXT NOT NULL,
        check_in TEXT NOT NULL,
        check_out TEXT NOT NULL CHECK (check_in < check_out),
        nightly_rate INTEGER NOT NULL CHECK (nightly_rate > 0),
        total_yen INTEGER NOT NULL CHECK (total_yen > 0),
        status TEXT NOT NULL DEFAULT 'unpaid'
            CHECK (status IN ('unpaid', 'paid', 'cancelled')),
        paid_on TEXT,
        CHECK ((status = 'paid' AND paid_on IS NOT NULL)
            OR (status != 'paid' AND paid_on IS NULL))
    )""",
    "CREATE INDEX booking_room_dates ON bookings(room_number, check_in, check_out)",
)
OVERLAP = """
    SELECT 1 FROM bookings
    WHERE room_number = rooms.number AND status != 'cancelled'
      AND check_in < ? AND check_out > ?
"""


class Database:
    def __init__(self, path: Path = DEFAULT_DB):
        self.path = Path(path)

    @contextmanager
    def connection(self, *, write: bool = False) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, timeout=5, isolation_level=None)
        connection.row_factory = sqlite3.Row
        try:
            connection.execute("PRAGMA foreign_keys = ON")
            if write:
                connection.execute("BEGIN IMMEDIATE")
            yield connection
            if write:
                connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection(write=True) as connection:
            version = connection.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                for statement in SCHEMA:
                    connection.execute(statement)
                connection.execute("PRAGMA user_version = 1")
            elif version != 1:
                raise BookingError("対応していないデータベースのバージョンです。")

    def rooms(self) -> list[Room]:
        with self.connection() as connection:
            rows = connection.execute("SELECT * FROM rooms ORDER BY number")
            return [Room(**row) for row in rows]

    def available_rooms(self, check_in: str, check_out: str) -> list[Room]:
        nights_between(check_in, check_out)
        with self.connection() as connection:
            rows = connection.execute(
                f"SELECT * FROM rooms WHERE NOT EXISTS ({OVERLAP}) ORDER BY number",
                (check_out, check_in),
            )
            return [Room(**row) for row in rows]

    def bookings(self) -> list[Booking]:
        with self.connection() as connection:
            rows = connection.execute("SELECT * FROM bookings ORDER BY id DESC")
            return [Booking(**row) for row in rows]

    def create_booking(
        self,
        room_number: str,
        guest_name: str,
        check_in: str,
        check_out: str,
        *,
        expected_price: Pricing | None = None,
    ) -> Booking:
        guest_name = guest_name.strip()
        if not guest_name or len(guest_name) > 60:
            raise BookingError("お名前は1〜60文字で入力してください。")
        nights_between(check_in, check_out)
        with self.connection(write=True) as connection:
            room = connection.execute(
                f"SELECT * FROM rooms WHERE number = ? AND NOT EXISTS ({OVERLAP})",
                (room_number, check_out, check_in),
            ).fetchone()
            if room is None:
                raise BookingError("この客室は予約できません。空室を再検索してください。")
            price = Pricing.for_stay(check_in, check_out, room["nightly_rate"])
            if expected_price is not None and expected_price != price:
                raise BookingError("料金が変わりました。空室を再検索してください。")
            cursor = connection.execute(
                """INSERT INTO bookings
                   (room_number, guest_name, check_in, check_out, nightly_rate, total_yen)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (room_number, guest_name, check_in, check_out, price.nightly_rate,
                 price.total_yen),
            )
            return Booking(cursor.lastrowid, room_number, guest_name, check_in,
                           check_out, price.nightly_rate, price.total_yen, "unpaid", None)

    def mark_paid(self, booking_id: int) -> None:
        with self.connection(write=True) as connection:
            result = connection.execute(
                """UPDATE bookings SET status = 'paid', paid_on = ?
                   WHERE id = ? AND status = 'unpaid'""",
                (date.today().isoformat(), booking_id),
            )
            if result.rowcount != 1:
                raise BookingError("未払いの予約だけ支払登録できます。")

    def cancel(self, booking_id: int) -> None:
        with self.connection(write=True) as connection:
            result = connection.execute(
                """UPDATE bookings SET status = 'cancelled'
                   WHERE id = ? AND status = 'unpaid'""",
                (booking_id,),
            )
            if result.rowcount != 1:
                raise BookingError("未払いの予約だけ取り消せます。")
