from dataclasses import dataclass

from .booking import nights_between


@dataclass(frozen=True)
class Pricing:
    nights: int
    nightly_rate: int
    total_yen: int

    @classmethod
    def for_stay(cls, check_in: str, check_out: str, nightly_rate: int) -> "Pricing":
        nights = nights_between(check_in, check_out)
        return cls(nights, nightly_rate, nights * nightly_rate)
