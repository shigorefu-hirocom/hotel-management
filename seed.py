"""架空の客室10室と予約40件を初回だけ登録する。"""
import argparse
from datetime import date, timedelta
from pathlib import Path

from hotel.database import DEFAULT_DB, Database
from hotel.pricing import Pricing


def seed(database: Database) -> bool:
    database.initialize()
    with database.connection(write=True) as connection:
        if connection.execute("SELECT 1 FROM rooms LIMIT 1").fetchone():
            return False
        rooms = [
            (str(101 + i), kind, rate)
            for i, (kind, rate) in enumerate(
                [("シングル", 6000)] * 5 + [("ダブル", 9000)] * 3 + [("スイート", 18000)] * 2
            )
        ]
        connection.executemany("INSERT INTO rooms VALUES (?, ?, ?)", rooms)
        for month, day in [(9, 5), (9, 19), (10, 10), (11, 14)]:
            for index, (number, _, rate) in enumerate(rooms):
                start = date(2026, month, day) + timedelta(days=index % 3)
                end = start + timedelta(days=1 + index % 4)
                check_in, check_out = start.isoformat(), end.isoformat()
                price = Pricing.for_stay(check_in, check_out, rate)
                status = ("cancelled" if index == 9 else "unpaid" if index in (1, 6)
                          else "paid")
                paid_on = (start - timedelta(days=3)).isoformat() if status == "paid" else None
                connection.execute(
                    """INSERT INTO bookings
                       (room_number, guest_name, check_in, check_out, nightly_rate,
                        total_yen, status, paid_on)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (number, f"架空のお客様 {month:02}{day:02}-{number}", check_in,
                     check_out, rate, price.total_yen, status, paid_on),
                )
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    created = seed(Database(args.db))
    print("登録しました（10室、40件）。" if created else "登録済みです。")
