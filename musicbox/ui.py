"""Touch UI: album grid, now-playing screen and a parent-locked settings screen.

Everything is drawn with pygame shapes so no icon files are needed.
Layout is for 800x480 but scales with the configured size.
"""

from __future__ import annotations

import hashlib
import io
import logging
import math
import os
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

import pygame

from musicbox.library import Album, embedded_cover, track_title

if TYPE_CHECKING:
    from musicbox.app import App

log = logging.getLogger(__name__)

BG = (24, 26, 44)
PANEL = (40, 44, 72)
PANEL_HI = (70, 76, 120)
TEXT = (245, 245, 250)
DIM = (160, 165, 190)
ACCENT = (255, 176, 59)
GOOD = (90, 210, 120)
BAD = (240, 80, 80)
TILE_COLORS = [
    (239, 83, 80), (255, 167, 38), (255, 213, 79), (102, 187, 106),
    (38, 198, 218), (66, 165, 245), (126, 87, 194), (236, 64, 122),
]  # fmt: skip

TOP_H = 60
SWIPE_PX = 80


# --------------------------------------------------------------------- text
_fonts: dict[int, pygame.font.Font] = {}


def font(size: int) -> pygame.font.Font:
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(None, size)
    return _fonts[size]


def fit(text: str, size: int, width: int) -> str:
    f = font(size)
    if f.size(text)[0] <= width:
        return text
    while text and f.size(text + "…")[0] > width:
        text = text[:-1]
    return text.rstrip() + "…"


def wrap(text: str, size: int, width: int, max_lines: int) -> list[str]:
    f = font(size)
    lines: list[str] = []
    cur = ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if f.size(trial)[0] <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = fit(lines[-1] + " …", size, width)
    return [fit(line, size, width) for line in lines]


def blit_text(
    surf: pygame.Surface, text: str, size: int, color, pos, anchor: str = "topleft"
) -> pygame.Rect:
    img = font(size).render(text, True, color)
    r = img.get_rect(**{anchor: pos})
    surf.blit(img, r)
    return r


def fmt_time(s: float) -> str:
    s = max(0, int(s))
    return f"{s // 60}:{s % 60:02d}"


# -------------------------------------------------------------------- icons
def icon_play(s, r: pygame.Rect, c) -> None:
    w = r.w * 0.42
    cx, cy = r.centerx + w * 0.12, r.centery
    pygame.draw.polygon(
        s, c, [(cx - w / 2, cy - w / 1.7), (cx - w / 2, cy + w / 1.7), (cx + w / 1.6, cy)]
    )


def icon_pause(s, r: pygame.Rect, c) -> None:
    h, w = r.h * 0.42, r.w * 0.12
    for dx in (-w * 1.1, w * 1.1):
        pygame.draw.rect(
            s,
            c,
            pygame.Rect(0, 0, w, h).move(r.centerx + dx - w / 2, r.centery - h / 2),
            border_radius=4,
        )


def icon_skip(s, r: pygame.Rect, c, forward: bool) -> None:
    w = r.w * 0.22
    sign = 1 if forward else -1
    cx, cy = r.centerx, r.centery
    for off in (-w * 0.55, w * 0.45):
        x0 = cx + sign * off
        pygame.draw.polygon(
            s,
            c,
            [
                (x0 - sign * w / 2, cy - w * 0.7),
                (x0 - sign * w / 2, cy + w * 0.7),
                (x0 + sign * w / 2, cy),
            ],
        )
    bx = cx + sign * w * 1.0
    pygame.draw.rect(s, c, pygame.Rect(bx - 3, cy - w * 0.7, 6, w * 1.4))


def icon_shuffle(s, r: pygame.Rect, c) -> None:
    x0, x1 = r.centerx - r.w * 0.25, r.centerx + r.w * 0.25
    y0, y1 = r.centery - r.h * 0.18, r.centery + r.h * 0.18
    for a, b in (((x0, y0), (x1, y1)), ((x0, y1), (x1, y0))):
        pygame.draw.line(s, c, a, b, 5)
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        for d in (2.5, -2.5):
            p = (b[0] - 12 * math.cos(ang + d / 6), b[1] - 12 * math.sin(ang + d / 6))
            pygame.draw.line(s, c, b, p, 5)


def icon_speaker(s, r: pygame.Rect, c) -> None:
    cx, cy, u = r.centerx - r.w * 0.08, r.centery, r.h * 0.12
    pygame.draw.polygon(
        s,
        c,
        [
            (cx - 2 * u, cy - u),
            (cx - u, cy - u),
            (cx + u, cy - 2.4 * u),
            (cx + u, cy + 2.4 * u),
            (cx - u, cy + u),
            (cx - 2 * u, cy + u),
        ],
    )


def icon_grid(s, r: pygame.Rect, c) -> None:
    u = r.w * 0.16
    for dx in (-1, 1):
        for dy in (-1, 1):
            sq = pygame.Rect(0, 0, u * 1.6, u * 1.6)
            sq.center = (int(r.centerx + dx * u), int(r.centery + dy * u))
            pygame.draw.rect(s, c, sq, border_radius=3)


def icon_gear(s, r: pygame.Rect, c) -> None:
    cx, cy, rad = r.centerx, r.centery, r.w * 0.22
    for i in range(8):
        a = i * math.pi / 4
        pygame.draw.line(
            s, c, (cx, cy), (cx + math.cos(a) * rad * 1.45, cy + math.sin(a) * rad * 1.45), 7
        )
    pygame.draw.circle(s, c, (cx, cy), rad)
    pygame.draw.circle(s, PANEL, (cx, cy), rad * 0.45)


def icon_arrow(s, r: pygame.Rect, c, right: bool) -> None:
    w = r.w * 0.22
    sign = 1 if right else -1
    cx, cy = r.centerx, r.centery
    pts = [(cx - sign * w / 2, cy - w), (cx + sign * w / 2, cy), (cx - sign * w / 2, cy + w)]
    pygame.draw.lines(s, c, False, pts, 8)


def draw_battery(s, pos: tuple[int, int], pct: float | None, charging: bool | None) -> None:
    x, y = pos
    body = pygame.Rect(x, y, 52, 26)
    pygame.draw.rect(s, TEXT, body, 3, border_radius=5)
    pygame.draw.rect(s, TEXT, (body.right, y + 8, 5, 10), border_radius=2)
    if pct is None:
        blit_text(s, "--", 24, DIM, body.center, "center")
        return
    color = BAD if pct < 15 else ACCENT if pct < 35 else GOOD
    inner = body.inflate(-10, -10)
    inner.w = max(3, int(inner.w * pct / 100))
    pygame.draw.rect(s, color, inner, border_radius=2)
    if charging:
        cx, cy = body.center
        bolt = [
            (cx + 3, cy - 12),
            (cx - 7, cy + 2),
            (cx, cy + 2),
            (cx - 3, cy + 12),
            (cx + 7, cy - 2),
            (cx, cy - 2),
        ]
        pygame.draw.polygon(s, TEXT, bolt)
        pygame.draw.polygon(s, BG, bolt, 2)


# ------------------------------------------------------------------ covers
class Covers:
    """Album art: cover file, else embedded art, else a coloured letter tile.
    Scaled thumbnails are cached on disk so later boots are fast."""

    def __init__(self, cache_dir: Path) -> None:
        self.cache_dir = cache_dir
        self.mem: dict[tuple[str, int], pygame.Surface] = {}

    def get(self, album: Album, size: int) -> pygame.Surface:
        key = (album.path, size)
        if key not in self.mem:
            self.mem[key] = self._load(album, size) or self._placeholder(album, size)
        return self.mem[key]

    def _disk_key(self, album: Album, size: int) -> Path:
        src = album.cover or (album.tracks[0] if album.tracks else album.path)
        try:
            mtime = os.path.getmtime(src)
        except OSError:
            mtime = 0
        h = hashlib.sha1(f"{src}|{mtime}|{size}".encode()).hexdigest()[:20]
        return self.cache_dir / f"{h}.png"

    def _load(self, album: Album, size: int) -> pygame.Surface | None:
        if album.path.startswith("<"):  # virtual album such as "All songs"
            return None
        cached = self._disk_key(album, size)
        if cached.exists():
            try:
                return pygame.image.load(str(cached)).convert()
            except pygame.error:
                pass
        img = None
        try:
            if album.cover:
                img = pygame.image.load(album.cover)
            elif album.tracks:
                data = embedded_cover(album.tracks[0])
                if data:
                    img = pygame.image.load(io.BytesIO(data))
        except (pygame.error, OSError) as e:
            log.info("No cover for %s: %s", album.name, e)
        if img is None:
            return None
        # Centre-crop to a square, then scale.
        w, h = img.get_size()
        side = min(w, h)
        img = img.subsurface(pygame.Rect((w - side) // 2, (h - side) // 2, side, side))
        thumb = pygame.transform.smoothscale(img.convert(), (size, size))
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            pygame.image.save(thumb, str(cached))
        except (OSError, pygame.error):
            pass
        return thumb

    def _placeholder(self, album: Album, size: int) -> pygame.Surface:
        idx = int(hashlib.md5(album.name.encode()).hexdigest(), 16) % len(TILE_COLORS)
        surf = pygame.Surface((size, size))
        surf.fill(TILE_COLORS[idx])
        letters = (
            "ALL"
            if album.path == "<all>"
            else "".join(w[0] for w in album.name.split()[:2]).upper() or "?"
        )
        blit_text(surf, letters, int(size * 0.5), (255, 255, 255), (size // 2, size // 2), "center")
        return surf


# ----------------------------------------------------------------- widgets
@dataclass
class Button:
    rect: pygame.Rect
    on_tap: Callable[[], None] | None = None
    draw: Callable[[pygame.Surface, pygame.Rect, bool], None] | None = None
    on_hold: Callable[[], None] | None = None  # fires after the hold time
    on_tap_at: Callable[[tuple[int, int]], None] | None = None  # tap with position


def round_button(icon: Callable, fill=PANEL, color=TEXT, active: bool = False):
    def draw(s: pygame.Surface, r: pygame.Rect, pressed: bool) -> None:
        bg = PANEL_HI if pressed else (ACCENT if active else fill)
        pygame.draw.ellipse(s, bg, r)
        icon(s, r, BG if active and not pressed else color)

    return draw


def pill_button(label: str, fill=PANEL, color=TEXT, size: int = 34):
    def draw(s: pygame.Surface, r: pygame.Rect, pressed: bool) -> None:
        pygame.draw.rect(s, PANEL_HI if pressed else fill, r, border_radius=r.h // 2)
        blit_text(s, label, size, color, r.center, "center")

    return draw


# ----------------------------------------------------------------- screens
class Screen:
    def __init__(self, app: App) -> None:
        self.app = app
        self.buttons: list[Button] = []

    def layout(self) -> None:
        self.buttons = []

    def draw(self, s: pygame.Surface, pressed: Button | None) -> None:
        raise NotImplementedError

    def swipe(self, dx: int) -> None:
        pass

    def draw_buttons(self, s: pygame.Surface, pressed: Button | None) -> None:
        for b in self.buttons:
            if b.draw:
                b.draw(s, b.rect, b is pressed)

    def draw_top_bar(self, s: pygame.Surface, title: str) -> None:
        w = s.get_width()
        pygame.draw.rect(s, PANEL, (0, 0, w, TOP_H))
        blit_text(s, fit(title, 38, w - 400), 38, TEXT, (w // 2, TOP_H // 2), "center")
        app = self.app
        draw_battery(s, (w - 70, TOP_H // 2 - 13), app.battery_pct, app.charging)
        blit_text(s, datetime.now().strftime("%H:%M"), 34, TEXT, (w - 84, TOP_H // 2), "midright")
        if app.alarm.enabled:
            blit_text(
                s, "Alarm " + app.alarm.label(), 24, ACCENT, (w - 160, TOP_H // 2), "midright"
            )


class LibraryScreen(Screen):
    COLS, ROWS = 4, 2

    def __init__(self, app: App) -> None:
        super().__init__(app)
        self.page = 0

    @property
    def per_page(self) -> int:
        return self.COLS * self.ROWS

    def pages(self) -> int:
        return max(1, math.ceil(len(self.app.albums) / self.per_page))

    def show_album_page(self, album_name: str) -> None:
        for i, a in enumerate(self.app.albums):
            if a.name == album_name:
                self.page = i // self.per_page

    def layout(self) -> None:
        app = self.app
        w, h = app.size
        self.buttons = []
        # Top bar: settings (hold), now playing
        self.buttons.append(
            Button(
                pygame.Rect(8, 6, 48, 48), draw=round_button(icon_gear), on_hold=app.open_settings
            )
        )
        if app.player.queue:
            self.buttons.append(
                Button(
                    pygame.Rect(66, 8, 150, 44),
                    app.show_now_playing,
                    pill_button("Playing", ACCENT, BG, 30),
                )
            )
        # Paging arrows
        arrow_w = 56
        if self.pages() > 1:
            self.buttons.append(
                Button(
                    pygame.Rect(0, TOP_H, arrow_w, h - TOP_H),
                    lambda: self.swipe(1),
                    self._arrow(False),
                )
            )
            self.buttons.append(
                Button(
                    pygame.Rect(w - arrow_w, TOP_H, arrow_w, h - TOP_H),
                    lambda: self.swipe(-1),
                    self._arrow(True),
                )
            )
        # Album tiles
        gap = 16
        tile = min(
            (w - 2 * arrow_w - (self.COLS - 1) * gap) // self.COLS,
            (h - TOP_H - 20 - self.ROWS * 34) // self.ROWS,
        )
        grid_w = self.COLS * tile + (self.COLS - 1) * gap
        x0 = (w - grid_w) // 2
        y0 = TOP_H + 10
        start = self.page * self.per_page
        for i, album in enumerate(app.albums[start : start + self.per_page]):
            r, c = divmod(i, self.COLS)
            rect = pygame.Rect(x0 + c * (tile + gap), y0 + r * (tile + 34 + 8), tile, tile + 34)
            self.buttons.append(
                Button(rect, lambda a=album: app.play_album(a), self._tile(album, tile))
            )

    def _arrow(self, right: bool):
        def draw(s, r, pressed):
            c = ACCENT if pressed else DIM
            icon_arrow(s, pygame.Rect(r.x, r.centery - 40, r.w, 80), c, right)

        return draw

    def _tile(self, album: Album, size: int):
        def draw(s: pygame.Surface, r: pygame.Rect, pressed: bool) -> None:
            img = self.app.covers.get(album, size)
            s.blit(img, (r.x, r.y))
            playing = album.name == self.app.player.album
            if pressed or playing:
                pygame.draw.rect(
                    s, ACCENT, (r.x - 3, r.y - 3, size + 6, size + 6), 5, border_radius=6
                )
            blit_text(
                s,
                fit(album.name, 28, size),
                28,
                ACCENT if playing else TEXT,
                (r.centerx, r.y + size + 6),
                "midtop",
            )

        return draw

    def swipe(self, dx: int) -> None:
        n = self.pages()
        self.page = (self.page + (1 if dx < 0 else -1)) % n
        self.layout()

    def draw(self, s: pygame.Surface, pressed: Button | None) -> None:
        s.fill(BG)
        title = "My Music"
        if self.pages() > 1:
            title += f"  {self.page + 1}/{self.pages()}"
        self.draw_top_bar(s, title)
        if not self.app.albums:
            w, h = self.app.size
            blit_text(s, "No music found", 48, TEXT, (w // 2, h // 2 - 20), "center")
            dirs = ", ".join(self.app.cfg.music_dirs)
            blit_text(
                s,
                fit("Copy songs into: " + dirs, 26, w - 40),
                26,
                DIM,
                (w // 2, h // 2 + 30),
                "center",
            )
        self.draw_buttons(s, pressed)


class NowPlayingScreen(Screen):
    def layout(self) -> None:
        app, p = self.app, self.app.player
        w, h = app.size
        self.buttons = [
            Button(pygame.Rect(8, 6, 48, 48), app.show_library, round_button(icon_grid))
        ]
        if not p.queue:
            return
        cover = min(300, h - TOP_H - 100)
        self.cover_rect = pygame.Rect(36, TOP_H + 24, cover, cover)
        rx = self.cover_rect.right + 36
        self.info_x, self.info_w = rx, w - rx - 30
        self.bar_rect = pygame.Rect(rx, TOP_H + 160, self.info_w, 34)
        self.buttons.append(Button(self.bar_rect, on_tap_at=self._seek))
        # Transport
        cy = TOP_H + 260
        big, small = 116, 88
        mid = rx + self.info_w // 2
        play_icon = icon_pause if p.status == p.PLAYING else icon_play
        self.buttons += [
            Button(
                pygame.Rect(0, 0, small, small).move(mid - big // 2 - 30 - small, cy - small // 2),
                p.prev,
                round_button(lambda s, r, c: icon_skip(s, r, c, False)),
            ),
            Button(
                pygame.Rect(0, 0, big, big).move(mid - big // 2, cy - big // 2),
                app.toggle_play,
                round_button(play_icon, active=True),
            ),
            Button(
                pygame.Rect(0, 0, small, small).move(mid + big // 2 + 30, cy - small // 2),
                p.next,
                round_button(lambda s, r, c: icon_skip(s, r, c, True)),
            ),
        ]
        # Bottom row: shuffle, volume
        by = h - 80
        self.buttons += [
            Button(
                pygame.Rect(36, by, 72, 72),
                app.toggle_shuffle,
                round_button(icon_shuffle, active=p.shuffle),
            ),
            Button(pygame.Rect(rx, by, 72, 72), p.volume_down, pill_button("−", size=56)),
            Button(pygame.Rect(w - 30 - 72, by, 72, 72), p.volume_up, pill_button("+", size=56)),
        ]
        self.vol_rect = pygame.Rect(rx + 90, by + 14, self.info_w - 180, 44)

    def _seek(self, pos: tuple[int, int]) -> None:
        dur = self.app.duration()
        if dur:
            frac = (pos[0] - self.bar_rect.x) / self.bar_rect.w
            self.app.player.play_current(max(0.0, min(0.98, frac)) * dur)

    def draw(self, s: pygame.Surface, pressed: Button | None) -> None:
        app, p = self.app, self.app.player
        s.fill(BG)
        self.draw_top_bar(s, "")
        if not p.queue:
            w, h = app.size
            blit_text(s, "Pick some music!", 48, TEXT, (w // 2, h // 2), "center")
            self.draw_buttons(s, pressed)
            return
        album = app.album_for_track(cur := p.current or "") or app.album_for(p.album)
        if album:
            s.blit(app.covers.get(album, self.cover_rect.w), self.cover_rect)
        x, y = self.info_x, TOP_H + 22
        blit_text(s, fit(p.album, 30, self.info_w), 30, ACCENT, (x, y))
        for i, line in enumerate(wrap(track_title(cur), 46, self.info_w, 2)):
            blit_text(s, line, 46, TEXT, (x, y + 36 + i * 42))
        blit_text(s, f"Song {p.index_in_queue + 1} of {len(p.queue)}", 26, DIM, (x, y + 126))
        # Progress bar
        dur = app.duration() or 0
        frac = min(1.0, p.elapsed / dur) if dur else 0
        bar = self.bar_rect.inflate(0, -22)
        pygame.draw.rect(s, PANEL, bar, border_radius=6)
        pygame.draw.rect(
            s, ACCENT, (bar.x, bar.y, max(6, int(bar.w * frac)), bar.h), border_radius=6
        )
        blit_text(s, fmt_time(p.elapsed), 24, DIM, (bar.x, bar.bottom + 8))
        if dur:
            blit_text(s, fmt_time(dur), 24, DIM, (bar.right, bar.bottom + 8), "topright")
        # Volume segments
        vr, steps = self.vol_rect, p.volume_steps
        seg_w = vr.w / steps
        for i in range(steps):
            on = i < p.volume_step
            hgt = vr.h * (0.35 + 0.65 * (i + 1) / steps)
            seg = pygame.Rect(vr.x + i * seg_w + 3, vr.bottom - hgt, seg_w - 6, hgt)
            pygame.draw.rect(s, ACCENT if on else PANEL, seg, border_radius=3)
        self.draw_buttons(s, pressed)


class SettingsScreen(Screen):
    def layout(self) -> None:
        app = self.app
        a = app.alarm
        w, h = app.size

        def change(hours: int = 0, minutes: int = 0):
            def f():
                a.adjust(hours, minutes)
                app.alarm_changed()

            return f

        def toggle():
            a.enabled = not a.enabled
            app.alarm_changed()
            self.layout()

        cx = w // 2
        y = TOP_H + 120
        self.time_center = (cx, y)
        self.buttons = [
            Button(pygame.Rect(8, 6, 140, 48), app.show_library, pill_button("Done", ACCENT, BG)),
            Button(
                pygame.Rect(cx - 300, y - 40, 80, 80), change(hours=-1), pill_button("−", size=56)
            ),
            Button(
                pygame.Rect(cx - 210, y - 40, 80, 80), change(hours=1), pill_button("+", size=56)
            ),
            Button(
                pygame.Rect(cx + 130, y - 40, 80, 80), change(minutes=-5), pill_button("−", size=56)
            ),
            Button(
                pygame.Rect(cx + 220, y - 40, 80, 80), change(minutes=5), pill_button("+", size=56)
            ),
            Button(
                pygame.Rect(cx - 150, y + 70, 300, 70),
                toggle,
                pill_button(
                    "Alarm ON" if a.enabled else "Alarm OFF",
                    GOOD if a.enabled else PANEL,
                    BG if a.enabled else TEXT,
                    40,
                ),
            ),
            Button(
                pygame.Rect(cx - 150, h - 90, 300, 64),
                app.rescan,
                pill_button("Rescan music", size=32),
            ),
        ]

    def draw(self, s: pygame.Surface, pressed: Button | None) -> None:
        app = self.app
        s.fill(BG)
        self.draw_top_bar(s, "Grown-up settings")
        cx, y = self.time_center
        blit_text(s, "Wake-up alarm", 32, DIM, (cx, y - 80), "center")
        blit_text(s, f"{app.alarm.hour:02d}", 80, TEXT, (cx - 20, y), "midright")
        blit_text(s, ":", 80, TEXT, (cx, y), "center")
        blit_text(s, f"{app.alarm.minute:02d}", 80, TEXT, (cx + 20, y), "midleft")
        blit_text(s, "hour", 24, DIM, (cx - 210, y + 56), "center")
        blit_text(s, "minute", 24, DIM, (cx + 210, y + 56), "center")
        pct = app.battery_pct
        info = f"Battery {pct:.0f}%" if pct is not None else "Battery: no PiSugar found"
        info += f"   ·   {len(app.albums)} albums"
        blit_text(s, info, 26, DIM, (cx, app.size[1] - 110), "center")
        self.draw_buttons(s, pressed)
