"""Talk to pisugar-server (battery %, charging, RTC). Every call is best-effort:
on a PC or without a PiSugar, methods return None and the UI shows "--"."""

from __future__ import annotations

import logging
import socket
from datetime import datetime

log = logging.getLogger(__name__)


class PiSugar:
    def __init__(self, host: str = "127.0.0.1", port: int = 8423, timeout: float = 0.5):
        self.addr = (host, port)
        self.timeout = timeout
        self.available = True

    def _cmd(self, cmd: str) -> str | None:
        if not self.available:
            return None
        try:
            with socket.create_connection(self.addr, timeout=self.timeout) as s:
                s.sendall(cmd.encode() + b"\n")
                data = b""
                while not data.endswith(b"\n"):
                    chunk = s.recv(256)
                    if not chunk:
                        break
                    data += chunk
        except ConnectionRefusedError:
            log.info("pisugar-server not running; battery info disabled")
            self.available = False
            return None
        except OSError as e:
            log.debug("pisugar %r failed: %s", cmd, e)
            return None
        text = data.decode(errors="replace").strip()
        # Replies look like "battery: 87.5"
        return text.split(":", 1)[1].strip() if ":" in text else text

    def battery(self) -> float | None:
        v = self._cmd("get battery")
        try:
            return max(0.0, min(100.0, float(v))) if v is not None else None
        except ValueError:
            return None

    def plugged_in(self) -> bool | None:
        v = self._cmd("get battery_power_plugged")
        return None if v is None else v.lower() == "true"

    def sync_clock_from_rtc(self) -> None:
        """Set the Pi's clock from the battery-backed RTC (no Wi-Fi needed)."""
        self._cmd("rtc_rtc2pi")

    def set_wake_alarm(self, when: datetime) -> None:
        """Ask the PiSugar to power the Pi on at this time every day."""
        self._cmd(f"rtc_alarm_set {when.astimezone().isoformat()} 127")

    def disable_wake_alarm(self) -> None:
        self._cmd("rtc_alarm_disable")
