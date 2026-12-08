"""Daily wake-up alarm."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any


@dataclass
class Alarm:
    enabled: bool = False
    hour: int = 7
    minute: int = 0
    last_fired: str = ""  # ISO date, so it fires once per day

    def label(self) -> str:
        return f"{self.hour:02d}:{self.minute:02d}"

    def adjust(self, hours: int = 0, minutes: int = 0) -> None:
        total = (self.hour * 60 + self.minute + hours * 60 + minutes) % (24 * 60)
        self.hour, self.minute = divmod(total, 60)

    def due(self, now: datetime) -> bool:
        """True once, during the first 5 minutes after the alarm time."""
        if not self.enabled or self.last_fired == now.date().isoformat():
            return False
        at = now.replace(hour=self.hour, minute=self.minute, second=0, microsecond=0)
        return at <= now < at + timedelta(minutes=5)

    def mark_fired(self, today: date) -> None:
        self.last_fired = today.isoformat()

    def next_time(self, now: datetime) -> datetime:
        at = now.replace(hour=self.hour, minute=self.minute, second=0, microsecond=0)
        return at if at > now else at + timedelta(days=1)

    def to_state(self) -> dict[str, Any]:
        return {
            "enabled": self.enabled,
            "hour": self.hour,
            "minute": self.minute,
            "last_fired": self.last_fired,
        }

    @classmethod
    def from_state(cls, st: dict[str, Any]) -> Alarm:
        a = cls()
        try:
            a.enabled = bool(st.get("enabled", False))
            a.hour = int(st.get("hour", 7)) % 24
            a.minute = int(st.get("minute", 0)) % 60
            a.last_fired = str(st.get("last_fired", ""))
        except (TypeError, ValueError):
            pass
        return a
