"""Draw straight to the Linux framebuffer (/dev/fb0) without the GPU.

Used on the Pi when SDL's kmsdrm/EGL path shows nothing. SDL runs with the
"evdev" video driver (no display, but touch and keys still arrive as events),
and every frame is copied into the framebuffer here.
"""

from __future__ import annotations

import fcntl
import logging
import os
from pathlib import Path

import pygame

log = logging.getLogger(__name__)

KDSETMODE = 0x4B3A
KD_TEXT = 0
KD_GRAPHICS = 1


def _sysfs(name: str, key: str) -> str | None:
    try:
        return (Path("/sys/class/graphics") / name / key).read_text().strip()
    except OSError:
        return None


class Framebuffer:
    def __init__(self, path: str, size: tuple[int, int], tty: str | None = "/dev/tty1") -> None:
        name = os.path.basename(path)
        vsize = _sysfs(name, "virtual_size")
        bpp = _sysfs(name, "bits_per_pixel")
        stride = _sysfs(name, "stride")
        self.width, self.height = (int(v) for v in vsize.split(",")) if vsize else size
        self.bpp = int(bpp) if bpp else 32
        if self.bpp not in (16, 32):
            raise ValueError(f"{path}: unsupported {self.bpp} bits per pixel")
        self.stride = int(stride) if stride else self.width * self.bpp // 8
        self.fd = os.open(path, os.O_RDWR)
        self._tmp16: pygame.Surface | None = None
        self._tty_fd: int | None = None
        if tty:
            self._console_graphics(tty)
        log.info("Framebuffer %s: %dx%d %d bpp", path, self.width, self.height, self.bpp)

    def _console_graphics(self, tty: str) -> None:
        """Stop the text console from drawing over us (best effort)."""
        try:
            fd = os.open(tty, os.O_WRONLY | os.O_NOCTTY)
        except OSError as e:
            log.debug("console %s: %s", tty, e)
            return
        try:
            fcntl.ioctl(fd, KDSETMODE, KD_GRAPHICS)
            self._tty_fd = fd
        except OSError as e:
            log.debug("console %s KD_GRAPHICS: %s", tty, e)
            os.close(fd)

    def _pixels(self, surf: pygame.Surface) -> tuple[bytes, int]:
        if self.bpp == 32:
            return pygame.image.tobytes(surf, "BGRA"), surf.get_width() * 4
        if self._tmp16 is None or self._tmp16.get_size() != surf.get_size():
            self._tmp16 = pygame.Surface(surf.get_size(), 0, 16, (0xF800, 0x07E0, 0x001F, 0))
        self._tmp16.blit(surf, (0, 0))
        return self._tmp16.get_buffer().raw, self._tmp16.get_pitch()

    def present(self, surf: pygame.Surface) -> None:
        w = min(surf.get_width(), self.width)
        h = min(surf.get_height(), self.height)
        data, pitch = self._pixels(surf)
        row = w * self.bpp // 8
        if pitch == self.stride and row == pitch:
            os.pwrite(self.fd, data[: pitch * h], 0)
            return
        for y in range(h):
            os.pwrite(self.fd, data[y * pitch : y * pitch + row], y * self.stride)

    def close(self) -> None:
        if self._tty_fd is not None:
            try:
                fcntl.ioctl(self._tty_fd, KDSETMODE, KD_TEXT)
            except OSError:
                pass
            os.close(self._tty_fd)
            self._tty_fd = None
        os.close(self.fd)
