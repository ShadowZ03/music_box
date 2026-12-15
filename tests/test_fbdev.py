import os

import pygame
import pytest

from musicbox import fbdev


@pytest.fixture(autouse=True)
def _no_sysfs(monkeypatch):
    monkeypatch.setattr(fbdev, "_sysfs", lambda name, key: None)


def _surface():
    s = pygame.Surface((4, 2))
    s.fill((255, 0, 0))
    s.set_at((1, 0), (0, 0, 255))
    return s


def test_present_32bpp(tmp_path):
    path = tmp_path / "fb"
    path.write_bytes(b"\0" * 4 * 2 * 4)
    fb = fbdev.Framebuffer(str(path), (4, 2), tty=None)
    fb.present(_surface())
    fb.close()
    data = path.read_bytes()
    assert data[0:3] == b"\x00\x00\xff"  # BGR(A): red
    assert data[4:7] == b"\xff\x00\x00"  # blue


def test_present_16bpp_with_wider_stride(tmp_path, monkeypatch):
    vals = {"bits_per_pixel": "16", "virtual_size": "8,2", "stride": "16"}
    monkeypatch.setattr(fbdev, "_sysfs", lambda name, key: vals[key])
    path = tmp_path / "fb"
    path.write_bytes(b"\0" * 16 * 2)
    fb = fbdev.Framebuffer(str(path), (4, 2), tty=None)
    fb.present(_surface())
    fb.close()
    data = path.read_bytes()
    px = lambda off: int.from_bytes(data[off : off + 2], "little")  # noqa: E731
    assert px(0) == 0xF800  # red, row 0
    assert px(2) == 0x001F  # blue
    assert px(16) == 0xF800  # row 1 starts at the stride
    assert data[8:16] == b"\0" * 8  # untouched beyond the picture


def test_unsupported_depth(tmp_path, monkeypatch):
    vals = {"bits_per_pixel": "24"}
    monkeypatch.setattr(fbdev, "_sysfs", lambda name, key: vals.get(key))
    path = tmp_path / "fb"
    path.write_bytes(b"")
    with pytest.raises(ValueError):
        fbdev.Framebuffer(str(path), (4, 2), tty=None)
    assert os.path.exists(path)
