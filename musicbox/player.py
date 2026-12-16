"""Playback queue, shuffle, resume position and volume, independent of the UI."""

from __future__ import annotations

import logging
import os
import random
import time
from collections.abc import Callable
from typing import Any, Protocol

log = logging.getLogger(__name__)

RESTART_THRESHOLD_S = 3.0  # "previous" restarts the track if past this point
END_GRACE_S = 0.5  # ignore "not busy" right after starting a track


class Backend(Protocol):
    def play(self, path: str, start: float) -> None: ...
    def pause(self) -> None: ...
    def unpause(self) -> None: ...
    def stop(self) -> None: ...
    def set_volume(self, v: float) -> None: ...
    def busy(self) -> bool: ...


class PygameBackend:
    def __init__(self) -> None:
        import pygame

        self._music = pygame.mixer.music
        self._volume = 1.0

    def play(self, path: str, start: float) -> None:
        self._music.load(path)
        self._music.set_volume(self._volume)  # never start a track at full volume
        if start > 0:
            self._music.play(start=start)
        else:
            self._music.play()
        self._music.set_volume(self._volume)

    def pause(self) -> None:
        self._music.pause()

    def unpause(self) -> None:
        self._music.unpause()

    def stop(self) -> None:
        self._music.stop()

    def set_volume(self, v: float) -> None:
        self._volume = v
        self._music.set_volume(v)

    def busy(self) -> bool:
        return self._music.get_busy()


class Player:
    STOPPED, PLAYING, PAUSED = "stopped", "playing", "paused"

    def __init__(
        self,
        backend: Backend,
        max_volume: float = 0.7,
        volume_steps: int = 10,
        volume_step: int = 5,
        repeat: bool = True,
        clock: Callable[[], float] = time.monotonic,
        rng: random.Random | None = None,
    ) -> None:
        self.backend = backend
        self.max_volume = max_volume
        self.volume_steps = volume_steps
        self.volume_step = volume_step
        self.repeat = repeat
        self.clock = clock
        self.rng = rng or random.Random()

        self.queue: list[str] = []
        self.order: list[int] = []
        self.pos = 0
        self.shuffle = False
        self.album = ""
        self.status = self.STOPPED
        self._base = 0.0  # seconds played before _t0
        self._t0 = 0.0
        self._fade: tuple[float, float] | None = None  # (start time, duration)
        self._cued = False  # paused at a position, but nothing loaded yet
        self._apply_volume()

    # ----- queue -----
    @property
    def current(self) -> str | None:
        if not self.queue:
            return None
        return self.queue[self.order[self.pos]]

    @property
    def index_in_queue(self) -> int:
        return self.order[self.pos] if self.queue else 0

    def set_queue(self, tracks: list[str], start: int = 0, album: str = "") -> None:
        self.queue = list(tracks)
        self.album = album
        if not self.queue:
            self.stop()
            return
        self._build_order(first=start)
        self.play_current(0.0)

    def _build_order(self, first: int) -> None:
        n = len(self.queue)
        first = min(max(0, first), max(0, n - 1))
        order = list(range(n))
        if self.shuffle and n:
            rest = [i for i in order if i != first]
            self.rng.shuffle(rest)
            order = [first, *rest]
            self.pos = 0
        else:
            self.pos = first
        self.order = order

    def jump_to(self, index: int) -> None:
        """Play queue[index] now, keeping the queue."""
        if not self.queue:
            return
        self._build_order(first=index)
        self.play_current(0.0)

    def set_shuffle(self, on: bool) -> None:
        if on == self.shuffle:
            return
        self.shuffle = on
        if self.queue:
            self._build_order(first=self.index_in_queue)

    # ----- transport -----
    def play_current(self, start: float = 0.0) -> None:
        """Start the current track; skip files that fail to load."""
        self._cued = False
        for _ in range(len(self.queue)):
            path = self.current
            assert path is not None
            try:
                self.backend.play(path, start)
            except Exception as e:  # corrupt or missing file
                log.warning("Cannot play %s: %s", path, e)
                start = 0.0
                if not self._advance():
                    break
                continue
            self._base, self._t0 = start, self.clock()
            self.status = self.PLAYING
            return
        self.stop()

    def _advance(self) -> bool:
        if self.pos + 1 < len(self.order):
            self.pos += 1
            return True
        if self.repeat and self.queue:
            if self.shuffle:
                self.rng.shuffle(self.order)
            self.pos = 0
            return True
        return False

    def toggle(self) -> None:
        if self.status == self.PLAYING:
            self.pause()
        elif self.status == self.PAUSED:
            self.resume()
        elif self.queue:
            self.play_current(0.0)

    def pause(self) -> None:
        if self.status == self.PLAYING:
            self._base = self.elapsed
            self.backend.pause()
            self.status = self.PAUSED

    def resume(self) -> None:
        if self.status != self.PAUSED:
            return
        if self._cued:
            self.play_current(self._base)
        else:
            self._t0 = self.clock()
            self.backend.unpause()
            self.status = self.PLAYING

    def next(self) -> None:
        if not self.queue:
            return
        if self._advance():
            self.play_current(0.0)
        else:
            self.stop()
            self.pos = 0

    def prev(self) -> None:
        if not self.queue:
            return
        if self.elapsed <= RESTART_THRESHOLD_S:
            if self.pos > 0:
                self.pos -= 1
            elif self.repeat:
                self.pos = len(self.order) - 1
        self.play_current(0.0)

    def stop(self) -> None:
        self.backend.stop()
        self.status = self.STOPPED
        self._base = 0.0
        self._cued = False

    @property
    def elapsed(self) -> float:
        if self.status == self.PLAYING:
            return self._base + (self.clock() - self._t0)
        return self._base

    def tick(self) -> None:
        """Call regularly: handles end-of-track and alarm fade-in."""
        if self._fade:
            self._apply_volume()
        if (
            self.status == self.PLAYING
            and self.clock() - self._t0 > END_GRACE_S
            and not self.backend.busy()
        ):
            self.next()

    # ----- volume -----
    def volume_up(self) -> None:
        self.set_volume_step(self.volume_step + 1)

    def volume_down(self) -> None:
        self.set_volume_step(self.volume_step - 1)

    def set_volume_step(self, step: int) -> None:
        self.volume_step = min(self.volume_steps, max(0, step))
        self._fade = None
        self._apply_volume()

    def fade_in(self, duration: float) -> None:
        self._fade = (self.clock(), max(0.1, duration))
        self._apply_volume()

    def output_volume(self) -> float:
        # Squared curve so the steps sound evenly spaced to the ear.
        v = self.max_volume * (self.volume_step / self.volume_steps) ** 2
        if self._fade:
            t0, dur = self._fade
            frac = (self.clock() - t0) / dur
            if frac >= 1:
                self._fade = None
            else:
                v *= max(0.05, frac)
        return v

    def _apply_volume(self) -> None:
        self.backend.set_volume(self.output_volume())

    # ----- persistence -----
    def to_state(self) -> dict[str, Any]:
        return {
            "queue": self.queue,
            "order": self.order,
            "pos": self.pos,
            "shuffle": self.shuffle,
            "album": self.album,
            "elapsed": round(self.elapsed, 1),
            "volume_step": self.volume_step,
        }

    def restore(self, st: dict[str, Any], autoplay: bool = False) -> None:
        step = int(st.get("volume_step", self.volume_step))
        self.volume_step = min(self.volume_steps, max(0, step))
        self._apply_volume()
        self.shuffle = bool(st.get("shuffle", False))
        queue = [p for p in st.get("queue", []) if isinstance(p, str)]
        if not queue or not all(os.path.exists(p) for p in queue):
            return  # library changed; start fresh
        order = st.get("order", [])
        if sorted(order) != list(range(len(queue))):
            order = list(range(len(queue)))
        self.queue, self.order = queue, list(order)
        self.album = str(st.get("album", ""))
        self.pos = min(max(0, int(st.get("pos", 0))), len(queue) - 1)
        start = max(0.0, float(st.get("elapsed", 0.0)))
        if autoplay:
            self.play_current(start)
        else:  # show it paused; load only when play is pressed (no audio blip)
            self.status, self._base, self._cued = self.PAUSED, start, True
