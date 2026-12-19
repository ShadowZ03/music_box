"""Main loop: wires together library, player, UI, battery and alarm."""

from __future__ import annotations

import argparse
import logging
import os
import random
import signal
import subprocess
import time
from datetime import datetime
from pathlib import Path

import pygame

from musicbox import config, library, state
from musicbox.alarm import Alarm
from musicbox.fbdev import Framebuffer
from musicbox.knob import VolumeKnob
from musicbox.library import Album
from musicbox.pisugar import PiSugar
from musicbox.player import Backend, Player, PygameBackend
from musicbox.ui import (
    PANEL_HI,
    SWIPE_PX,
    TEXT,
    TOP_H,
    Button,
    Covers,
    LibraryScreen,
    NowPlayingScreen,
    Screen,
    SettingsScreen,
    SongListScreen,
    blit_text,
    font,
)

log = logging.getLogger("musicbox")

ALL_SONGS = "All songs"
BATTERY_POLL_S = 30
SAVE_EVERY_S = 10
LOW_BATTERY_PCT = 10


class NullBackend:
    """Used when no sound card is available (e.g. testing the UI on a PC)."""

    def play(self, path: str, start: float) -> None: ...
    def pause(self) -> None: ...
    def unpause(self) -> None: ...
    def stop(self) -> None: ...
    def set_volume(self, v: float) -> None: ...
    def busy(self) -> bool:
        return True


class App:
    def __init__(self, cfg: config.Config, windowed: bool = False) -> None:
        self.cfg = cfg
        self.size = (cfg.width, cfg.height)

        fb_path = "" if windowed else (os.environ.get("MUSICBOX_FRAMEBUFFER") or cfg.framebuffer)
        if fb_path:
            # No GPU: SDL only reads touch/keys ("evdev" driver); we copy frames to fb_path.
            os.environ.setdefault("SDL_VIDEODRIVER", "evdev")

        pygame.mixer.pre_init(44100, -16, 2, 4096)  # big buffer: no stutter on a Pi Zero
        pygame.init()
        self.fb: Framebuffer | None = None
        if fb_path:
            if not pygame.display.get_init():
                log.warning("SDL 'evdev' driver unavailable; touch input will not work")
                os.environ["SDL_VIDEODRIVER"] = "dummy"
                pygame.display.init()
            self.screen = pygame.display.set_mode(self.size)
            self.fb = Framebuffer(fb_path, self.size)
        else:
            fullscreen = cfg.fullscreen and not windowed
            flags = pygame.FULLSCREEN if fullscreen else 0
            self.screen = pygame.display.set_mode(self.size, flags)
            pygame.display.set_caption("Music Box")
            pygame.mouse.set_visible(not fullscreen)

        backend: Backend
        try:
            pygame.mixer.init()
            backend = PygameBackend()
        except pygame.error as e:
            log.warning("No audio device (%s); running silent", e)
            backend = NullBackend()

        self.sugar = PiSugar(cfg.pisugar_host, cfg.pisugar_port)
        self.sugar.sync_clock_from_rtc()
        self.battery_pct: float | None = None
        self.charging: bool | None = None
        self._next_battery = 0.0
        self._low_warned = False

        self.covers = Covers(Path.home() / ".cache" / "musicbox" / "covers")
        self.albums: list[Album] = []
        self._lib_sig = library.signature(cfg.music_dirs)
        self._pending_sig: frozenset | None = None
        self._next_lib_check = time.monotonic() + cfg.auto_rescan_s
        self.scan_library()

        saved = state.load(cfg.state_file)
        self.alarm = Alarm.from_state(saved.get("alarm", {}))
        self.player = Player(
            backend,
            max_volume=cfg.max_volume,
            volume_steps=cfg.volume_steps,
            volume_step=cfg.start_volume_step,
            repeat=cfg.repeat_queue,
        )
        self.player.restore(saved.get("player", {}), autoplay=cfg.autoplay_on_boot)
        self._durations: dict[str, float | None] = {}
        self.knob = VolumeKnob(cfg.knob_pin_a, cfg.knob_pin_b) if cfg.volume_knob else None

        self.library_screen = LibraryScreen(self)
        self.now_playing = NowPlayingScreen(self)
        self.settings = SettingsScreen(self)
        self.song_list = SongListScreen(self)
        self.current: Screen = self.now_playing if self.player.queue else self.library_screen
        self.library_screen.show_album_page(self.player.album)

        self.running = True
        self.last_input = time.monotonic()
        self.blanked = False
        self._down: tuple[tuple[int, int], float, int | None] | None = None
        self._held = False
        self._swallow = False
        self._toast: tuple[str, float] | None = None
        self._last_save = time.monotonic()
        self._last_alarm_check = 0.0

        signal.signal(signal.SIGTERM, lambda *_: setattr(self, "running", False))

    # ------------------------------------------------------------ library
    def scan_library(self) -> None:
        self.albums = library.scan(self.cfg.music_dirs)
        self.all_songs = sorted(
            {t for a in self.albums if not a.playlist for t in a.tracks},
            key=lambda t: library.natural_key(library.track_title(t)),
        )
        if len(self.albums) > 1:
            self.albums.insert(0, Album(ALL_SONGS, "<all>", self.all_songs))
        log.info("Found %d albums", len(self.albums))

    def album_for(self, name: str) -> Album | None:
        return next((a for a in self.albums if a.name == name), None)

    def album_for_track(self, track: str) -> Album | None:
        """The real folder album a track lives in (used for its cover art)."""
        folder = os.path.dirname(track)
        return next((a for a in self.albums if a.path == folder), None)

    def duration(self) -> float | None:
        cur = self.player.current
        if cur is None:
            return None
        if cur not in self._durations:
            self._durations[cur] = library.track_length(cur)
        return self._durations[cur]

    # ------------------------------------------------------------- actions
    def show_library(self) -> None:
        self.library_screen.show_album_page(self.player.album)
        self.current = self.library_screen

    def show_now_playing(self) -> None:
        self.current = self.now_playing

    def show_all_songs(self) -> None:
        songs = self.all_songs

        def pick(i: int) -> None:
            self.player.set_queue(songs, i, ALL_SONGS)
            self.current = self.now_playing
            self.save()

        def play_all() -> None:
            all_album = self.album_for(ALL_SONGS) or Album(ALL_SONGS, "<all>", songs)
            self.play_album(all_album)

        self.song_list.open(
            ALL_SONGS, songs, pick, self.library_screen, show_album=True, on_play_all=play_all
        )
        self.current = self.song_list

    def show_queue(self) -> None:
        def pick(i: int) -> None:
            self.player.jump_to(i)
            self.current = self.now_playing
            self.save()

        p = self.player
        self.song_list.open(p.album or "Songs", p.queue, pick, self.now_playing)
        self.current = self.song_list

    def open_settings(self) -> None:
        self.current = self.settings

    def play_album(self, album: Album) -> None:
        start = random.randrange(len(album.tracks)) if self.player.shuffle else 0
        self.player.set_queue(album.tracks, start, album.name)
        self.current = self.now_playing
        self.save()

    def toggle_play(self) -> None:
        if not self.player.queue and self.albums:
            self.play_album(self.albums[0])
        else:
            self.player.toggle()
        self.save()

    def toggle_shuffle(self) -> None:
        self.player.set_shuffle(not self.player.shuffle)
        self.toast("Shuffle on" if self.player.shuffle else "Shuffle off")
        self.save()

    def rescan(self) -> None:
        self._lib_sig = library.signature(self.cfg.music_dirs)
        self._pending_sig = None
        self.scan_library()
        self.covers.mem.clear()
        self.library_screen.page = 0
        self.toast(f"Found {len(self.albums)} albums")

    def check_library(self) -> None:
        """Rescan by itself when the music folders change, once a copy has
        finished (the folders look the same on two checks in a row)."""
        every = self.cfg.auto_rescan_s
        now = time.monotonic()
        if every <= 0 or now < self._next_lib_check:
            return
        self._next_lib_check = now + every
        sig = library.signature(self.cfg.music_dirs)
        if sig == self._lib_sig:
            self._pending_sig = None
            return
        if sig != self._pending_sig:
            self._pending_sig = sig  # still changing, or just changed: wait one more check
            return
        before = {a.path for a in self.albums if a.path != "<all>"}
        self._lib_sig = sig
        self._pending_sig = None
        self.scan_library()
        self.covers.mem.clear()
        pages = self.library_screen.pages()
        self.library_screen.page = min(self.library_screen.page, pages - 1)
        new = len({a.path for a in self.albums if a.path != "<all>"} - before)
        log.info("Music folders changed: %d albums (%d new)", len(self.albums), new)
        if new:
            self.toast("New music!" if new == 1 else f"{new} new albums!")

    def check_knob(self) -> None:
        """Apply volume-knob clicks. The knob and the screen's -/+ change the
        same volume, so whichever was used last wins."""
        clicks = self.knob.take() if self.knob else 0
        if not clicks:
            return
        p = self.player
        p.set_volume_step(p.volume_step + clicks)
        if not self.blanked and self.current is not self.now_playing:
            self.toast(f"Volume {p.volume_step}/{p.volume_steps}", 1.0)

    def alarm_changed(self) -> None:
        if self.alarm.enabled:
            self.sugar.set_wake_alarm(self.alarm.next_time(datetime.now()))
        else:
            self.sugar.disable_wake_alarm()
        self.save()

    def fire_alarm(self) -> None:
        log.info("Alarm!")
        self.alarm.mark_fired(datetime.now().date())
        self.wake_screen()
        p = self.player
        p.fade_in(self.cfg.alarm_ramp_s)  # set quiet volume before sound starts
        if not p.queue and self.albums:
            self.play_album(self.albums[0])
        elif p.status != p.PLAYING:
            p.toggle()
        p.fade_in(self.cfg.alarm_ramp_s)
        self.current = self.now_playing
        self.save()

    def toast(self, text: str, secs: float = 2.0) -> None:
        self._toast = (text, time.monotonic() + secs)

    def save(self) -> None:
        state.save(
            self.cfg.state_file, {"player": self.player.to_state(), "alarm": self.alarm.to_state()}
        )
        self._last_save = time.monotonic()

    # -------------------------------------------------------------- screen
    def blank_screen(self) -> None:
        self.blanked = True
        self.screen.fill((0, 0, 0))
        self.present()
        self._run(self.cfg.screen_off_cmd)

    def present(self) -> None:
        if self.fb:
            self.fb.present(self.screen)
        else:
            pygame.display.flip()

    def wake_screen(self) -> None:
        self.last_input = time.monotonic()
        if self.blanked:
            self.blanked = False
            self._run(self.cfg.screen_on_cmd)

    @staticmethod
    def _run(cmd: str) -> None:
        if cmd:
            try:
                subprocess.Popen(cmd, shell=True)
            except OSError as e:
                log.warning("Command failed %r: %s", cmd, e)

    # --------------------------------------------------------------- input
    def _hit(self, pos: tuple[int, int]) -> int | None:
        for i in range(len(self.current.buttons) - 1, -1, -1):
            if self.current.buttons[i].rect.collidepoint(pos):
                return i
        return None

    def _button(self, idx: int | None) -> Button | None:
        bs = self.current.buttons
        return bs[idx] if idx is not None and idx < len(bs) else None

    def pointer_down(self, pos: tuple[int, int]) -> None:
        if self.blanked:
            self.wake_screen()
            self._swallow = True  # first touch only wakes the screen
            return
        self.last_input = time.monotonic()
        self._down = (pos, time.monotonic(), self._hit(pos))
        self._held = False

    def pointer_up(self, pos: tuple[int, int]) -> None:
        down, self._down = self._down, None
        if self._swallow or down is None:
            self._swallow = False
            return
        self.last_input = time.monotonic()
        if self._held:
            return
        (x0, y0), _, idx = down
        dx, dy = pos[0] - x0, pos[1] - y0
        if abs(dx) > SWIPE_PX and abs(dx) > abs(dy):
            self.current.swipe(dx)
            return
        b = self._button(idx)
        if b is None or not b.rect.collidepoint(pos):
            return
        if b.on_tap_at:
            b.on_tap_at(pos)
        elif b.on_tap:
            b.on_tap()
        elif b.on_hold:
            self.toast("Grown-ups: hold to open")

    def check_hold(self) -> None:
        if not self._down or self._held:
            return
        _, t, idx = self._down
        b = self._button(idx)
        if b and b.on_hold and time.monotonic() - t >= self.cfg.parent_hold_s:
            self._held = True
            b.on_hold()

    def handle(self, e: pygame.event.Event) -> None:
        w, h = self.size
        if e.type == pygame.QUIT:
            self.running = False
        elif e.type == pygame.FINGERDOWN:
            self.pointer_down((int(e.x * w), int(e.y * h)))
        elif e.type == pygame.FINGERUP:
            self.pointer_up((int(e.x * w), int(e.y * h)))
        elif e.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            if getattr(e, "touch", False) or e.button != 1:
                return  # touch already handled via FINGER events
            (self.pointer_down if e.type == pygame.MOUSEBUTTONDOWN else self.pointer_up)(e.pos)
        elif e.type == pygame.KEYDOWN:  # handy when testing on a PC
            self.wake_screen()
            keys = {
                pygame.K_SPACE: self.toggle_play,
                pygame.K_RIGHT: self.player.next,
                pygame.K_LEFT: self.player.prev,
                pygame.K_UP: self.player.volume_up,
                pygame.K_DOWN: self.player.volume_down,
                pygame.K_s: self.toggle_shuffle,
                pygame.K_a: self.fire_alarm,
                pygame.K_ESCAPE: lambda: setattr(self, "running", False),
            }
            if e.key in keys:
                keys[e.key]()

    # ---------------------------------------------------------------- loop
    def poll_battery(self) -> None:
        now = time.monotonic()
        if now < self._next_battery:
            return
        self._next_battery = now + BATTERY_POLL_S
        self.battery_pct = self.sugar.battery()
        self.charging = self.sugar.plugged_in()
        low = (
            self.battery_pct is not None
            and self.battery_pct < LOW_BATTERY_PCT
            and not self.charging
        )
        if low and not self._low_warned:
            self.wake_screen()
            self.toast("Battery low - please charge me!", 5)
        self._low_warned = low

    def draw(self) -> None:
        self.current.layout()
        pressed = self._button(self._down[2]) if self._down and not self._held else None
        self.current.draw(self.screen, pressed)
        if self._toast:
            text, until = self._toast
            if time.monotonic() > until:
                self._toast = None
            else:
                w, h = self.size
                r = pygame.Rect((0, 0), font(34).size(text))
                r.center = (w // 2, TOP_H + 36)
                pygame.draw.rect(self.screen, PANEL_HI, r.inflate(40, 24), border_radius=20)
                blit_text(self.screen, text, 34, TEXT, (w // 2, TOP_H + 36), "center")
        self.present()

    def run(self) -> None:
        clock = pygame.time.Clock()
        next_draw = 0.0
        try:
            while self.running:
                events = pygame.event.get()
                for e in events:
                    self.handle(e)
                self.check_hold()
                self.check_knob()
                self.player.tick()
                self.poll_battery()
                self.check_library()

                now = time.monotonic()
                if now - self._last_alarm_check > 5:
                    self._last_alarm_check = now
                    if self.alarm.due(datetime.now()):
                        self.fire_alarm()
                if (
                    self.player.status == self.player.PLAYING
                    and now - self._last_save > SAVE_EVERY_S
                ):
                    self.save()

                timeout = self.cfg.screen_timeout_s
                if (
                    not self.blanked
                    and timeout > 0
                    and now - self.last_input > timeout
                    and self.current is not self.settings
                ):
                    self.blank_screen()

                if not self.blanked and (events or self._down or now >= next_draw):
                    self.draw()
                    next_draw = now + 0.5
                clock.tick(30 if not self.blanked else 5)
        finally:
            self.save()
            if self.knob:
                self.knob.close()
            if self.fb:
                self.fb.close()
            pygame.quit()


def main() -> None:
    ap = argparse.ArgumentParser(description="Touch-screen music box")
    ap.add_argument("--config", help="path to config.json")
    ap.add_argument("--music", action="append", help="music folder (repeatable)")
    ap.add_argument("--windowed", action="store_true", help="run in a window (PC testing)")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    cfg = config.load(args.config)
    if args.music:
        cfg.music_dirs = args.music
    windowed = args.windowed or bool(os.environ.get("MUSICBOX_WINDOWED"))
    App(cfg, windowed=windowed).run()
