"""Volume knob: an EC11 rotary encoder on two GPIO pins (its push switch is unused).

gpiozero reads the encoder in a background thread; the main loop collects the
clicks with take(), so the screen buttons and the knob change the same volume
and whichever was used last wins.
"""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from typing import Any

log = logging.getLogger(__name__)


def _gpiozero_encoder(pin_a: int, pin_b: int) -> Any:
    from gpiozero import RotaryEncoder

    return RotaryEncoder(pin_a, pin_b, max_steps=0)


class VolumeKnob:
    def __init__(
        self,
        pin_a: int,
        pin_b: int,
        make_encoder: Callable[[int, int], Any] = _gpiozero_encoder,
    ) -> None:
        self._lock = threading.Lock()
        self._clicks = 0
        self.encoder: Any = None
        try:
            self.encoder = make_encoder(pin_a, pin_b)
        except Exception as e:  # no gpiozero, not a Pi, pins busy, no permission
            log.info("No volume knob (GPIO%d/GPIO%d): %s", pin_a, pin_b, e)
            return
        self.encoder.when_rotated_clockwise = lambda: self._add(1)
        self.encoder.when_rotated_counter_clockwise = lambda: self._add(-1)
        log.info("Volume knob on GPIO%d/GPIO%d", pin_a, pin_b)

    def _add(self, n: int) -> None:
        with self._lock:
            self._clicks += n

    def take(self) -> int:
        """Clicks since the last call: + is clockwise (louder)."""
        with self._lock:
            n, self._clicks = self._clicks, 0
        return n

    def close(self) -> None:
        if self.encoder is not None:
            self.encoder.close()
