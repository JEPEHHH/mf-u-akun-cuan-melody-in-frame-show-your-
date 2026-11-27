#!/usr/bin/env python3
"""SYMPHONY Prelude - Your Melody presentation renderer.

Writes a single deterministic 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png
(or /output/entry.png). Pure standard library: no pip, no network, no secrets.
The artwork is a framed "Your Melody" panel: eight notes written on a staff,
a large Melody No badge, and a tidy caption. All pixels are computed here.
"""

from __future__ import annotations

import os
import struct
import zlib
from pathlib import Path

WIDTH = 1024
HEIGHT = 1024

# Palette (RGB). Deep ink on warm paper, with a restrained brass accent.
PAPER = (247, 244, 236)
INK = (24, 28, 38)
MUTED = (96, 104, 120)
ACCENT = (176, 128, 42)
SOFT = (218, 212, 198)
STAFF = (68, 76, 92)
BADGE = (35, 42, 58)

# 5x7 bitmap font, authored here. Each glyph is seven rows of five bits.
FONT: dict[str, tuple[int, ...]] = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x12, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1E, 0x01, 0x01, 0x0E, 0x01, 0x01, 0x1E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x0E, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x01, 0x0E),
    "#": (0x0A, 0x1F, 0x0A, 0x0A, 0x1F, 0x0A, 0x00),
    "-": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    " ": (0, 0, 0, 0, 0, 0, 0),
}

# Eight notes of the Prelude melody: letter, accidental, staff step, octave dot.
MELODY = [
    ("C", "#", 0, False),
    ("E", "", 1, False),
    ("G", "", 2, False),
    ("A", "", 3, True),
    ("G", "", 2, False),
    ("E", "", 1, False),
    ("D", "", 0, False),
    ("C", "#", -1, False),
]
MELODY_NO = "000842"

# Layout constants, kept in one place so the frame stays balanced.
MARGIN = 24
HEADER_Y = 64
HEADER_H = 96
STAFF_X = 120
STAFF_Y = 300
STAFF_GAP = 32
STAFF_W = 784
BADGE_Y = 600
NOTE_LABELS = "C#4 E4 G4 A4 G4 E4 D4 C#5"


def output_path() -> Path:
    """Resolve destination, falling back beside this file when /output is RO."""
    preferred = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.png"
    try:
        preferred.parent.mkdir(parents=True, exist_ok=True)
        probe = preferred.parent / ".write_probe"
        probe.write_bytes(b"")
        probe.unlink()
        return preferred
    except OSError:
        return Path(__file__).resolve().parent / "entry.png"


class Canvas:
    """Simple RGB canvas with rectangles, ellipses, lines and bitmap text."""

    def __init__(self, width: int, height: int, fill: tuple[int, int, int]) -> None:
        self.w = width
        self.h = height
        self.buf = bytearray(fill * (width * height))

    def pixel(self, x: int, y: int, color: tuple[int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def rect(self, x: int, y: int, w: int, h: int,
             color: tuple[int, int, int]) -> None:
        for row in range(max(0, y), min(self.h, y + h)):
            start = max(0, x)
            end = min(self.w, x + w)
            i = (row * self.w + start) * 3
            chunk = bytes(color) * (end - start)
            self.buf[i:i + len(chunk)] = chunk

    def frame(self, x: int, y: int, w: int, h: int,
              color: tuple[int, int, int], t: int = 1) -> None:
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def ellipse(self, cx: int, cy: int, rx: int, ry: int,
                color: tuple[int, int, int], fill: bool = True) -> None:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                v = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if fill and v <= 1.0:
                    self.pixel(x, y, color)
                elif not fill and 0.82 <= v <= 1.0:
                    self.pixel(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int,
             color: tuple[int, int, int]) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        if steps == 0:
            self.pixel(x0, y0, color)
            return
        for k in range(steps + 1):
            x = round(x0 + (x1 - x0) * k / steps)
            y = round(y0 + (y1 - y0) * k / steps)
            self.pixel(x, y, color)

    def text(self, x: int, y: int, message: str, scale: int,
             color: tuple[int, int, int]) -> None:
        cursor = x
        for char in message.upper():
            glyph = FONT.get(char, FONT[" "])
            for row, bits in enumerate(glyph):
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cursor + col * scale, y + row * scale,
                                  scale, scale, color)
            cursor += 6 * scale

    def text_width(self, message: str, scale: int) -> int:
        return len(message) * 6 * scale - scale


def draw_header(c: Canvas) -> None:
    """Top band: section title and a small ornament."""
    c.rect(64, HEADER_Y, 896, HEADER_H, BADGE)
    c.rect(64, HEADER_Y, 896, 4, ACCENT)
    c.text(96, HEADER_Y + 24, "YOUR MELODY", 6, PAPER)
    c.text(760, HEADER_Y + 32, "PRELUDE", 3, SOFT)
    c.rect(64, HEADER_Y + HEADER_H, 896, 3, ACCENT)


def draw_staff(c: Canvas) -> None:
    """Five-line staff with the eight notes spaced evenly across it."""
    top = STAFF_Y
    gap = STAFF_GAP
    for k in range(5):
        c.rect(STAFF_X, top + k * gap, STAFF_W, 2, STAFF)
    c.line(STAFF_X, top, STAFF_X, top + 4 * gap, INK)
    c.rect(STAFF_X, top + 4 * gap, 4, 2, INK)

    xs = [STAFF_X + 48 + i * 96 for i in range(8)]
    for (letter, sharp, step, dot), x in zip(MELODY, xs):
        y = top + 2 * gap - step * (gap // 2)
        if sharp:
            c.text(x - 30, y - 34, "#", 3, ACCENT)
        c.ellipse(x, y, 12, 9, INK)
        c.ellipse(x, y, 6, 4, PAPER, fill=False)
        c.line(x + 11, y, x + 11, y - 62, INK)
        if dot:
            c.ellipse(x + 22, y - 6, 3, 3, INK)
        c.text(x - 9, 470, letter, 3, MUTED)
    c.text(STAFF_X, 512, "EIGHT NOTES", 2, MUTED)
    c.text(STAFF_X + 168, 512, NOTE_LABELS, 2, INK)


def draw_badge(c: Canvas) -> None:
    """Melody No panel at the bottom of the section."""
    c.rect(STAFF_X, BADGE_Y, STAFF_W, 200, PAPER)
    c.frame(STAFF_X, BADGE_Y, STAFF_W, 200, ACCENT, t=3)
    c.text(STAFF_X + 32, BADGE_Y + 32, "MELODY NO", 4, MUTED)
    c.rect(STAFF_X + 32, BADGE_Y + 76, 340, 2, SOFT)
    c.text(STAFF_X + 32, BADGE_Y + 104, MELODY_NO, 10, INK)
    c.text(STAFF_X + 480, BADGE_Y + 100, "PRELUDE PASS", 3, MUTED)
    c.text(STAFF_X + 480, BADGE_Y + 140, "NO. " + MELODY_NO, 2, ACCENT)


def draw_footer(c: Canvas) -> None:
    c.rect(64, 860, 896, 2, SOFT)
    c.text(96, 892, "SYMPHONY  /  OPUS PRELUDE", 3, MUTED)
    c.text(96, 940, "YOUR MELODY  -  EIGHT NOTES, ONE PASS", 2, MUTED)


def render() -> Canvas:
    c = Canvas(WIDTH, HEIGHT, PAPER)
    c.frame(MARGIN, MARGIN, WIDTH - 2 * MARGIN, HEIGHT - 2 * MARGIN, INK, t=2)
    c.frame(40, 40, WIDTH - 80, HEIGHT - 80, SOFT, t=2)
    draw_header(c)
    draw_staff(c)
    draw_badge(c)
    draw_footer(c)
    return c


def png_chunk(tag: bytes, payload: bytes) -> bytes:
    body = tag + payload
    return (struct.pack(">I", len(payload)) + body
            + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))


def save_png(c: Canvas, path: Path) -> None:
    raw = bytearray()
    for y in range(c.h):
        raw.append(0)
        raw.extend(c.buf[y * c.w * 3:(y + 1) * c.w * 3])
    data = (b"\x89PNG\r\n\x1a\n"
            + png_chunk(b"IHDR", struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0))
            + png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + png_chunk(b"IEND", b""))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def main() -> None:
    save_png(render(), output_path())


if __name__ == "__main__":
    main()
