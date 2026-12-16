"""Draw the boot splash picture: a 1950s radio dial with a name on it.

python3 deploy/make_splash.py "Melody" splash.png
"""

from __future__ import annotations

import math
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame  # noqa: E402

W, H = 800, 480
WOOD = (74, 42, 20)
WOOD_DARK = (40, 22, 10)
CREAM = (239, 226, 194)
GOLD = (201, 162, 74)
GOLD_DARK = (150, 115, 45)
INK = (60, 40, 22)
RED = (170, 50, 35)

SERIF = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSerif-Bold.ttf",
]


def font(size: int, serif: bool = True) -> pygame.font.Font:
    for path in SERIF if serif else []:
        if os.path.exists(path):
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, int(size * 1.35))


def fit_font(text: str, max_w: int, size: int) -> pygame.font.Font:
    while size > 20 and font(size).size(text)[0] > max_w:
        size -= 2
    return font(size)


def draw(name: str) -> pygame.Surface:
    s = pygame.Surface((W, H))
    # wood background, darker towards the edges
    for y in range(H):
        t = abs(y - H / 2) / (H / 2)
        c = [int(a + (b - a) * t * t) for a, b in zip(WOOD, WOOD_DARK, strict=True)]
        pygame.draw.line(s, c, (0, y), (W, y))

    # cream dial with a gold frame
    dial = pygame.Rect(0, 0, 560, 330)
    dial.center = (W // 2, H // 2 - 6)
    pygame.draw.rect(s, GOLD_DARK, dial.inflate(22, 22), border_radius=34)
    pygame.draw.rect(s, GOLD, dial.inflate(14, 14), border_radius=30)
    pygame.draw.rect(s, CREAM, dial, border_radius=26)

    # tuning scale: an arc of ticks with numbers
    cx, cy, r = dial.centerx, dial.top + 230, 190
    for i in range(41):
        a = math.radians(200 + i * 3.5)
        long = i % 5 == 0
        r0 = r - (22 if long else 12)
        p0 = (cx + r0 * math.cos(a), cy + r0 * math.sin(a))
        p1 = (cx + r * math.cos(a), cy + r * math.sin(a))
        pygame.draw.line(s, INK, p0, p1, 3 if long else 2)
        if long:
            label = font(15, serif=False).render(str(55 + i * 2), True, INK)
            lp = (cx + (r + 16) * math.cos(a), cy + (r + 16) * math.sin(a))
            s.blit(label, label.get_rect(center=lp))
    # needle
    a = math.radians(200 + 26 * 3.5)
    p0 = (cx + (r - 85) * math.cos(a), cy + (r - 85) * math.sin(a))
    pygame.draw.line(s, RED, p0, (cx + (r + 4) * math.cos(a), cy + (r + 4) * math.sin(a)), 4)

    # name and subtitle
    f = fit_font(name, dial.width - 80, 76)
    text = f.render(name, True, INK)
    s.blit(text, text.get_rect(center=(dial.centerx, dial.top + 182)))
    sub = font(26).render("Tuning in...", True, GOLD_DARK)
    s.blit(sub, sub.get_rect(center=(dial.centerx, dial.bottom - 42)))
    return s


def main() -> None:
    name = sys.argv[1] if len(sys.argv) > 1 else "Music Box"
    out = sys.argv[2] if len(sys.argv) > 2 else "splash.png"
    pygame.font.init()  # fonts only: leave the sound card alone
    pygame.image.save(draw(name), out)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
