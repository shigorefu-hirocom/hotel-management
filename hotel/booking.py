from dataclasses import dataclass
from datetime import date


class BookingError(ValueError):
    """画面に表示できる予約エラー。"""


def nights_between(check_in: str, check_out: str) -> int:
    try:
        start = date.fromisoformat(check_in)
        end = date.fromisoformat(check_out)
        if start.isoformat() != check_in or end.isoformat() != check_out:
            raise ValueError
    except ValueError as exc:
        raise BookingError("日付は YYYY-MM-DD で入力してください。") from exc
    nights = (end - start).days
    if nights <= 0:
        raise BookingError("チェックアウトはチェックインより後にしてください。")
    return nights


@dataclass(frozen=True)
class Booking:
    id: int
    room_number: str
    guest_name: str
    check_in: str
    check_out: str
    nightly_rate: int
    total_yen: int
    status: str
    paid_on: str | None
