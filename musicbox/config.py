"""Settings, loaded from a JSON file that overrides the defaults below."""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass, field, fields
from pathlib import Path

log = logging.getLogger(__name__)

DEFAULT_PATH = Path.home() / ".config" / "musicbox" / "config.json"


@dataclass
class Config:
    # Folders to scan. Each sub-folder with audio files becomes an album.
    music_dirs: list[str] = field(default_factory=lambda: [str(Path.home() / "Music")])
    state_file: str = str(Path.home() / ".local" / "share" / "musicbox" / "state.json")

    # Volume: the kid picks a step 0..volume_steps; the top step equals max_volume.
    # max_volume (0..1) is the kid-safe cap on the real output level.
    max_volume: float = 0.7
    volume_steps: int = 10
    start_volume_step: int = 5

    # Volume knob: EC11 rotary encoder pins (BCM numbers). Swap them if the knob
    # turns the wrong way. Set volume_knob to false if no knob is fitted.
    volume_knob: bool = True
    knob_pin_a: int = 17
    knob_pin_b: int = 27

    # Display
    width: int = 800
    height: int = 480
    fullscreen: bool = True
    # Draw to this framebuffer (e.g. /dev/fb0) instead of using the GPU. The
    # MUSICBOX_FRAMEBUFFER environment variable (set by the service) overrides it.
    framebuffer: str = ""
    screen_timeout_s: int = 60  # 0 = never blank
    # Optional shell commands to turn the backlight off/on (screen-specific).
    screen_off_cmd: str = ""
    screen_on_cmd: str = ""

    # Pick up music copied in while running: check the folders this often
    # (seconds; 0 = only the "Rescan music" button).
    auto_rescan_s: int = 15

    # Playback
    autoplay_on_boot: bool = False
    repeat_queue: bool = True
    alarm_ramp_s: int = 30

    # Settings screen opens only after holding the gear this long (parent lock).
    parent_hold_s: float = 2.0

    # PiSugar battery/RTC server
    pisugar_host: str = "127.0.0.1"
    pisugar_port: int = 8423


def load(path: str | os.PathLike[str] | None = None) -> Config:
    path = Path(path or os.environ.get("MUSICBOX_CONFIG") or DEFAULT_PATH)
    cfg = Config()
    if not path.exists():
        return cfg
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        log.warning("Ignoring unreadable config %s: %s", path, e)
        return cfg
    known = {f.name for f in fields(Config)}
    for key, value in data.items():
        if key in known:
            setattr(cfg, key, value)
        elif not key.startswith("_"):
            log.warning("Unknown config key %r ignored", key)
    cfg.music_dirs = [os.path.expanduser(d) for d in cfg.music_dirs]
    cfg.state_file = os.path.expanduser(cfg.state_file)
    cfg.max_volume = min(1.0, max(0.0, float(cfg.max_volume)))
    cfg.volume_steps = max(1, int(cfg.volume_steps))
    cfg.start_volume_step = min(cfg.volume_steps, max(0, int(cfg.start_volume_step)))
    return cfg
