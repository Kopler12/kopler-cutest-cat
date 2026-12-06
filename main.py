#!/usr/bin/env python3
"""Mochi, the cutest cream-orange kitten, painted from scratch.

This program draws one adorable kitten portrait procedurally and saves it
as a 1024x1024 PNG at /output/entry.png.  It uses only the Python standard
library -- no Pillow, no NumPy, no network, no image files anywhere.

The picture is built from simple shapes on a small span-based rasterizer:
warm gradient background, a soft glow, a big round kitten face with
pointy ears, huge glossy eyes, a tiny pink nose, blush cheeks, whiskers,
little paws, a toy fish and a heart.  The PNG itself is encoded by hand
with zlib, one filter byte per scanline.
"""

import math
import os
import struct
import zlib

W = H = 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- palette
CREAM_TOP = (255, 246, 232)     # warm cream, top of the background
CREAM_BOT = (255, 224, 196)     # soft peach, bottom of the background
GLOW = (255, 233, 184)          # sunny halo behind the kitten
FUR = (247, 185, 85)            # main orange-cream fur
FUR_LIGHT = (255, 214, 150)     # lighter fur on the chest and muzzle
FUR_DARK = (232, 137, 43)       # deeper orange for stripes and ears
PINK = (255, 158, 187)          # pink inner ears
PINK_DEEP = (242, 125, 141)     # nose and mouth pink
BLUSH = (255, 159, 178)         # cheek blush
EYE_BROWN = (59, 42, 32)        # dark glossy pupils
IRIS = (201, 123, 45)           # warm amber iris ring
WHITE = (255, 255, 255)
WHISKER = (138, 109, 75)        # soft brown whiskers
MOUTH = (107, 74, 47)
FISH = (255, 150, 80)           # the little toy fish


def lerp(a, b, t):
    """Blend two RGB colours by t (0 -> a, 1 -> b)."""
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


class Canvas:
    """A tiny RGB canvas with span fills, circles, ellipses and polygons."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.rows = [bytearray(w * 3) for _ in range(h)]

    def span(self, y, x0, x1, color, alpha=1.0):
        """Fill pixels [x0, x1) on row y with a colour, optionally blended."""
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w, x1)
        if x0 >= x1:
            return
        row = self.rows[y]
        if alpha >= 1.0:
            row[x0 * 3:x1 * 3] = bytes(color) * (x1 - x0)
        else:
            r, g, b = color
            for x in range(x0, x1):
                i = x * 3
                row[i] = int(row[i] + (r - row[i]) * alpha)
                row[i + 1] = int(row[i + 1] + (g - row[i + 1]) * alpha)
                row[i + 2] = int(row[i + 2] + (b - row[i + 2]) * alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        """Filled circle centred at (cx, cy) with radius r."""
        r2 = r * r
        for y in range(max(0, cy - r), min(self.h, cy + r + 1)):
            dy = y - cy
            dx = int(math.sqrt(max(0, r2 - dy * dy)))
            self.span(y, cx - dx, cx + dx + 1, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        """Filled ellipse centred at (cx, cy)."""
        for y in range(max(0, cy - ry), min(self.h, cy + ry + 1)):
            dy = (y - cy) / ry
            dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
            self.span(y, cx - dx, cx + dx + 1, color, alpha)

    def polygon(self, points, color, alpha=1.0):
        """Filled polygon from a list of (x, y) vertices."""
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            hits = []
            n = len(points)
            for i in range(n):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    hits.append(x1 + t * (x2 - x1))
            hits.sort()
            for k in range(0, len(hits) - 1, 2):
                self.span(y, int(hits[k]), int(hits[k + 1]) + 1, color, alpha)

    def line(self, x1, y1, x2, y2, width, color, alpha=1.0):
        """A soft line drawn as a chain of tiny circles."""
        length = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(length / 2) + 1)
        for i in range(steps + 1):
            t = i / steps
            self.circle(int(x1 + (x2 - x1) * t),
                        int(y1 + (y2 - y1) * t),
                        max(1, width // 2), color, alpha)

    def png_bytes(self):
        """Encode the canvas as a PNG (colour type 2, filter 0 per row)."""
        raw = bytearray()
        for row in self.rows:
            raw.append(0)          # filter type: none
            raw.extend(row)
        def chunk(kind, data):
            out = struct.pack(">I", len(data)) + kind + data
            out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
            return out
        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
                + chunk(b"IEND", b""))


# ------------------------------------------------------------------ drawing
def draw_background(cv):
    """Warm vertical gradient, a sunny glow, and soft polka dots."""
    for y in range(H):
        cv.span(y, 0, W, lerp(CREAM_TOP, CREAM_BOT, y / (H - 1)))
    # Concentric glow rings behind the kitten's head, brightest in the middle.
    for r in range(430, 0, -14):
        t = 1.0 - r / 430.0
        cv.circle(512, 480, r, lerp(CREAM_TOP, GLOW, t * 0.55))
    # Gentle dots scattered around the edges, kept away from the face.
    dots = [(90, 120, 26), (930, 110, 30), (80, 880, 30), (940, 900, 26),
            (150, 480, 18), (880, 470, 18), (512, 90, 20), (300, 950, 16),
            (720, 960, 16), (60, 300, 16), (970, 300, 16)]
    for x, y, r in dots:
        cv.circle(x, y, r, (255, 255, 255), 0.35)


def draw_body(cv):
    """Fluffy chest and two little front paws at the bottom."""
    cv.ellipse(512, 950, 340, 190, FUR)
    cv.ellipse(512, 930, 250, 150, FUR_LIGHT)
    for px in (392, 632):
        # A soft shadow grounds each paw, then a pale paw on top.
        cv.ellipse(px, 884, 92, 60, FUR_DARK, 0.25)
        cv.ellipse(px, 878, 88, 56, (255, 240, 214))
        # Three tiny toe beans along the bottom edge of each paw.
        for tx in (px - 34, px, px + 34):
            cv.circle(tx, 906, 9, PINK_DEEP, 0.85)


def draw_ears(cv):
    """Pointy ears with pink insides, drawn before the head covers their base."""
    # Left ear, right ear (mirrored).
    cv.polygon([(268, 310), (322, 138), (478, 262)], FUR)
    cv.polygon([(756, 310), (702, 138), (546, 262)], FUR)
    cv.polygon([(308, 282), (338, 182), (436, 252)], PINK)
    cv.polygon([(716, 282), (686, 182), (588, 252)], PINK)


def draw_head(cv):
    """The big round face, forehead stripes and a pale muzzle patch."""
    cv.circle(512, 480, 290, FUR)
    # Three soft stripes on the forehead.
    for sx in (468, 512, 556):
        cv.ellipse(sx, 238, 15, 36, FUR_DARK, 0.8)
    # Pale muzzle area so the nose and mouth pop.
    cv.ellipse(512, 600, 150, 105, FUR_LIGHT)


def draw_eye(cv, cx, cy):
    """One huge glossy eye: soft outline, white, amber iris, dark pupil."""
    cv.circle(cx, cy, 72, FUR_DARK, 0.35)   # gentle rim so the eye pops
    cv.circle(cx, cy, 70, WHITE)
    cv.circle(cx, cy, 53, IRIS)
    cv.circle(cx, cy, 33, EYE_BROWN)
    cv.circle(cx - 17, cy - 19, 16, WHITE)  # big sparkle, top left
    cv.circle(cx + 15, cy + 17, 8, WHITE)   # small sparkle, bottom right


def draw_face(cv):
    """Eyes, nose, mouth, blush and whiskers."""
    draw_eye(cv, 402, 468)
    draw_eye(cv, 622, 468)
    # Tiny pink nose, a soft upside-down triangle.
    cv.polygon([(490, 574), (534, 574), (512, 600)], PINK_DEEP)
    cv.circle(504, 582, 6, (255, 255, 255), 0.6)
    # A little "w" mouth under the nose, with a tiny tongue peeking out.
    cv.line(512, 600, 486, 622, 4, MOUTH)
    cv.line(486, 622, 470, 610, 4, MOUTH)
    cv.line(512, 600, 538, 622, 4, MOUTH)
    cv.line(538, 622, 554, 610, 4, MOUTH)
    cv.ellipse(512, 642, 17, 13, PINK_DEEP, 0.9)
    # Rosy blush on both cheeks.
    cv.ellipse(356, 586, 56, 32, BLUSH, 0.55)
    cv.ellipse(668, 586, 56, 32, BLUSH, 0.55)
    # Three whiskers fanning out from each cheek.
    for (x1, y1, x2, y2) in [(318, 540, 168, 508), (316, 568, 166, 566),
                             (318, 596, 176, 626)]:
        cv.line(x1, y1, x2, y2, 4, WHISKER, 0.8)
    for (x1, y1, x2, y2) in [(706, 540, 856, 508), (708, 568, 858, 566),
                             (706, 596, 848, 626)]:
        cv.line(x1, y1, x2, y2, 4, WHISKER, 0.8)


def draw_props(cv):
    """A toy fish by the right paw and a little heart on the left."""
    # Fish body, tail, stripes and eye.
    cv.ellipse(796, 872, 72, 42, FISH)
    cv.polygon([(862, 872), (916, 838), (916, 906)], FISH)
    for sx in (772, 800, 828):
        cv.ellipse(sx, 872, 7, 40, (255, 255, 255), 0.35)
    cv.circle(762, 862, 9, EYE_BROWN)
    cv.circle(759, 859, 3, WHITE)
    # Heart: two circles plus a triangle, soft pink.
    cv.circle(218, 812, 26, PINK)
    cv.circle(266, 812, 26, PINK)
    cv.polygon([(196, 824), (288, 824), (242, 872)], PINK)


def main():
    cv = Canvas(W, H)
    draw_background(cv)
    draw_body(cv)
    draw_ears(cv)
    draw_head(cv)
    draw_face(cv)
    draw_props(cv)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(cv.png_bytes())
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
