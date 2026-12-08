from dataclasses import dataclass


@dataclass(frozen=True)
class Room:
    number: str
    kind: str
    nightly_rate: int
