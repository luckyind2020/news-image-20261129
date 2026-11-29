"""One-day world news image: Sunday, 29 November 2026.

Renders a single 1024x1024 PNG newspaper front page that sums up the
real news of 29 November 2026 (lead: Spain votes in its general
election; plus Netanyahu's unity offer, the New Zealand deadlock, the
Afghanistan school blast, the California quake, the USAF cloud hack
and a full sport strip), and writes it to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png).

Pure Python standard library only. Deterministic by construction: fixed
layout, fixed text, fixed colours, no timestamps, no randomness, no
network, no files read. The PNG encoder uses zlib at a fixed level, so
two runs produce byte-identical output.
"""

import math
import os
import struct
import zlib
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

WIDTH = 1024
HEIGHT = 1024
MARGIN = 28
CONTENT_RIGHT = WIDTH - MARGIN  # 996

INK = (17, 17, 17)
PAPER = (250, 247, 238)
RED = (176, 32, 32)
BLUE = (31, 78, 121)
SKY = (216, 230, 242)
SAND = (201, 184, 150)
GOLD = (245, 166, 35)
SPAN_RED = (170, 21, 27)
SPAN_GOLD = (241, 191, 0)
BOX = (44, 62, 80)
GREEN = (31, 122, 63)
RULE = (120, 120, 120)
WHITE = (255, 255, 255)
BAND = (17, 17, 17)
LIGHT = (238, 232, 218)

# Output location demanded by the kit's RULES.txt. Any path inside the
# repository is resolved relative to this file, never to the cwd.
HERE = Path(__file__).resolve().parent
DEFAULT_OUTPUT_DIR = "/output"

# ---------------------------------------------------------------------------
# 5x7 bitmap font (own hand-drawn glyphs, uppercase + digits + punctuation)
# Each glyph is 7 rows of 5 pixels; "#" is on, "." is off.
# ---------------------------------------------------------------------------

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...##.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#..#", "#..##"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
}

GLYPH_W = 5
GLYPH_H = 7
CHAR_ADVANCE = 6  # glyph width + 1 pixel tracking


def text_width(text, scale):
    """Pixel width of text at the given integer scale."""
    return (len(text) * CHAR_ADVANCE - 1) * scale


def wrap_text(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        current = ""
        for word in words:
            candidate = word if not current else current + " " + word
            if len(candidate) <= max_chars:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


# ---------------------------------------------------------------------------
# Canvas: an RGB pixel buffer with tiny vector drawing helpers
# ---------------------------------------------------------------------------

class Canvas:
    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        # Exactly 3 bytes per pixel: bytes(background) is one RGB triple.
        self.pixels = bytearray(bytes(background)) * (width * height)

    def set_pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            offset = (y * self.width + x) * 3
            self.pixels[offset] = color[0]
            self.pixels[offset + 1] = color[1]
            self.pixels[offset + 2] = color[2]

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.width - 1, x1)
        y1 = min(self.height - 1, y1)
        for y in range(y0, y1 + 1):
            base = (y * self.width + x0) * 3
            for x in range(x0, x1 + 1):
                self.pixels[base] = color[0]
                self.pixels[base + 1] = color[1]
                self.pixels[base + 2] = color[2]
                base += 3

    def rect(self, x0, y0, x1, y1, color, thickness=1):
        for t in range(thickness):
            self.fill_rect(x0 + t, y0 + t, x1 - t, y0 + t, color)
            self.fill_rect(x0 + t, y1 - t, x1 - t, y1 - t, color)
            self.fill_rect(x0 + t, y0 + t, x0 + t, y1 - t, color)
            self.fill_rect(x1 - t, y0 + t, x1 - t, y1 - t, color)

    def hline(self, x0, x1, y, color, thickness=1):
        self.fill_rect(x0, y, x1, y + thickness - 1, color)

    def vline(self, x, y0, y1, color, thickness=1):
        self.fill_rect(x, y0, x + thickness - 1, y1, color)

    def line(self, x0, y0, x1, y1, color, thickness=1):
        """Bresenham line with square brush of the given thickness."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = thickness // 2
        while True:
            self.fill_rect(x0 - half, y0 - half, x0 + half, y0 + half, color)
            if x0 == x1 and y0 == y1:
                break
            err2 = 2 * err
            if err2 >= dy:
                err += dy
                x0 += sx
            if err2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, radius, color):
        for y in range(cy - radius, cy + radius + 1):
            for x in range(cx - radius, cx + radius + 1):
                if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= radius * radius:
                    self.set_pixel(x, y, color)

    def circle(self, cx, cy, radius, color, thickness=1):
        for t in range(thickness):
            r = radius - t
            for angle in range(0, 360):
                x = cx + int(r * math.cos(math.radians(angle)))
                y = cy + int(r * math.sin(math.radians(angle)))
                self.set_pixel(x, y, color)

    def draw_ellipse(self, cx, cy, rx, ry, color, thickness=1):
        for angle in range(0, 360):
            x = cx + int(rx * math.cos(math.radians(angle)))
            y = cy + int(ry * math.sin(math.radians(angle)))
            self.fill_rect(x, y, x + thickness - 1, y + thickness - 1, color)

    def fill_triangle(self, p0, p1, p2, color):
        """Filled triangle via a barycentric test over its bounding box."""
        min_x = min(p0[0], p1[0], p2[0])
        max_x = max(p0[0], p1[0], p2[0])
        min_y = min(p0[1], p1[1], p2[1])
        max_y = max(p0[1], p1[1], p2[1])
        denom = (p1[1] - p2[1]) * (p0[0] - p2[0]) + (p2[0] - p1[0]) * (p0[1] - p2[1])
        if denom == 0:
            return
        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                a = ((p1[1] - p2[1]) * (x - p2[0]) + (p2[0] - p1[0]) * (y - p2[1])) / denom
                b = ((p2[1] - p0[1]) * (x - p2[0]) + (p0[0] - p2[0]) * (y - p2[1])) / denom
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set_pixel(x, y, color)

    def draw_char(self, x, y, char, scale, color):
        glyph = FONT.get(char.upper() if char.isalpha() else char)
        if glyph is None:
            glyph = FONT[" "]
        for row in range(GLYPH_H):
            bits = glyph[row]
            for col in range(GLYPH_W):
                if bits[col] == "1" or bits[col] == "#":
                    self.fill_rect(
                        x + col * scale, y + row * scale,
                        x + col * scale + scale - 1,
                        y + row * scale + scale - 1, color)

    def draw_text(self, x, y, text, scale, color):
        cursor = x
        for char in text:
            self.draw_char(cursor, y, char, scale, color)
            cursor += CHAR_ADVANCE * scale
        return cursor

    def draw_text_centered(self, cx, y, text, scale, color):
        x = cx - text_width(text, scale) // 2
        self.draw_text(x, y, text, scale, color)

    def draw_text_right(self, right, y, text, scale, color):
        x = right - text_width(text, scale)
        self.draw_text(x, y, text, scale, color)

    def draw_wrapped(self, x, y, text, scale, color, max_chars, line_height,
                     max_lines=None):
        lines = wrap_text(text, max_chars)
        if max_lines is not None:
            lines = lines[:max_lines]
        for i, line in enumerate(lines):
            self.draw_text(x, y + i * line_height, line, scale, color)
        return y + len(lines) * line_height


# ---------------------------------------------------------------------------
# The day's news (reported on Sunday, 29 November 2026)
# ---------------------------------------------------------------------------

LEAD = {
    "kicker": "SPAIN - ELECTION DAY",
    "headline": ["SPAIN VOTES IN", "GENERAL ELECTION"],
    "body": (
        "SPANIARDS HEAD TO THE POLLS ON SUNDAY IN A GENERAL ELECTION. "
        "LIVE RESULTS ARE EXPECTED THROUGH THE NIGHT AS THE PARTIES "
        "BATTLE TO FORM THE NEXT GOVERNMENT."
    ),
    "tag": "LIVE RESULTS TONIGHT",
}

SECOND = [
    {
        "kicker": "ISRAEL - POLITICS",
        "color": BLUE,
        "headline": ["NETANYAHU OFFERS", "UNITY DEAL"],
        "body": (
            "PM NETANYAHU PROPOSED A ROTATING UNITY GOVERNMENT "
            "WITH RIVAL GADI EISENKOT TAKING THE FIRST TURN AS PM. "
            "TALKS ARE UNDER WAY IN HERZLIYA TODAY."
        ),
    },
    {
        "kicker": "NEW ZEALAND - ELECTION",
        "color": RED,
        "headline": ["DEADLOCK IN", "WELLINGTON"],
        "body": (
            "NEW ZEALAND'S ELECTION ENDED IN DEADLOCK. THE RULING "
            "COALITION IS SHORT OF A MAJORITY. AN OUTSIDER IS NOW "
            "KINGMAKER."
        ),
    },
]

BRIEFS = [
    (RED, "AFGHANISTAN: SCHOOL BLAST KILLS 7-10, INJURES 100+ IN THE EAST."),
    (BLUE, "CALIFORNIA: 5.0 QUAKE OFF THE COAST, FELT IN L.A. SMOKE AT "
            "CHEVRON EL SEGUNDO."),
    (RED, "USA: HACKERS BREACHED THE AIR FORCE CLOUD ONE. CRITICAL "
          "SYSTEMS NOT HIT."),
    (BLUE, "UK: NET MIGRATION FALLS TO ITS LOWEST LEVEL SINCE 1997."),
    (RED, "TAIWAN: CHINA TESTS NEW TAIWAN LANDING TACTICS. TAIWAN VOTES "
          "NUCLEAR BACK."),
]

SPORT = [
    (RED, "DAVIS CUP: ALCARAZ POWERS SPAIN INTO THE FINAL, 2-0 VS BRITAIN."),
    (BLUE, "CHESS: WORLD TITLE GAME 4 ENDS IN A DRAW. GUKESH-SINDAROV 2-2."),
    (RED, "FOOTBALL: BRENTFORD BEAT MAN UTD 4-0 AT OLD TRAFFORD."),
    (BLUE, "HOCKEY: INDIA 3-1 CHINA, WIN WOMEN'S ASIAN CHAMPIONS TROPHY."),
]

FOOTER = (
    "SOURCES: AP - REUTERS - BBC - AFP - ALL EVENTS REPORTED ON "
    "SUNDAY, 29 NOVEMBER 2026"
)


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

def draw_masthead(canvas):
    # Globe mark: circle, meridians and two latitude chords.
    canvas.disc(58, 64, 30, SKY)
    canvas.circle(58, 64, 30, INK, 2)
    canvas.draw_ellipse(58, 64, 13, 30, INK, 1)
    canvas.vline(58, 35, 93, INK, 1)
    canvas.hline(30, 86, 54, INK, 1)
    canvas.hline(30, 86, 74, INK, 1)
    # Title and dateline.
    canvas.draw_text(110, 36, "THE WORLD IN ONE DAY", 4, INK)
    canvas.draw_text(110, 76, "SUNDAY, 29 NOVEMBER 2026", 2, RED)
    # Small edition marker under the dateline.
    canvas.fill_rect(110, 98, 122, 110, RED)
    canvas.draw_text(130, 98, "SUNDAY EDITION - NO. 29", 1, INK)
    # Right-hand tag.
    canvas.draw_text_right(CONTENT_RIGHT, 38, "THE DAY IN", 2, INK)
    canvas.draw_text_right(CONTENT_RIGHT, 62, "ONE PICTURE", 2, INK)
    canvas.draw_text_right(CONTENT_RIGHT, 86, "ONE PAGE - ONE DAY", 2, BLUE)
    # Rules under the masthead.
    canvas.hline(MARGIN, CONTENT_RIGHT, 112, INK, 3)
    canvas.hline(MARGIN, CONTENT_RIGHT, 118, RED, 2)


def draw_ballot_scene(canvas, x0, y0, x1, y1):
    """Schematic scene: a ballot box under the Spanish flag, a ballot
    paper sliding into the slot, and a big check mark for the vote."""
    canvas.rect(x0, y0, x1, y1, INK, 2)
    canvas.fill_rect(x0 + 2, y0 + 2, x1 - 2, y1 - 62, SKY)
    canvas.fill_rect(x0 + 2, y1 - 61, x1 - 2, y1 - 2, SAND)
    # Spanish flag bands across the sky.
    canvas.fill_rect(x0 + 2, y0 + 18, x1 - 2, y0 + 42, SPAN_RED)
    canvas.fill_rect(x0 + 2, y0 + 42, x1 - 2, y0 + 90, SPAN_GOLD)
    canvas.fill_rect(x0 + 2, y0 + 90, x1 - 2, y0 + 114, SPAN_RED)
    # Ballot paper sliding into the box slot.
    canvas.fill_rect(x0 + 118, y0 + 108, x0 + 178, y0 + 168, WHITE)
    canvas.rect(x0 + 118, y0 + 108, x0 + 178, y0 + 168, INK, 2)
    canvas.hline(x0 + 130, x0 + 166, y0 + 126, INK, 2)
    canvas.hline(x0 + 130, x0 + 166, y0 + 138, INK, 2)
    canvas.hline(x0 + 130, x0 + 158, y0 + 150, INK, 2)
    # Ballot box with a slot on top and a VOTE label.
    canvas.fill_rect(x0 + 58, y0 + 168, x0 + 238, y1 - 62, BOX)
    canvas.rect(x0 + 58, y0 + 168, x0 + 238, y1 - 62, INK, 2)
    canvas.fill_rect(x0 + 118, y0 + 168, x0 + 178, y0 + 176, INK)
    canvas.draw_text(x0 + 108, y0 + 196, "VOTE", 3, WHITE)
    # Big green check mark on the box front.
    canvas.line(x0 + 78, y0 + 236, x0 + 104, y0 + 262, GREEN, 7)
    canvas.line(x0 + 104, y0 + 262, x0 + 218, y0 + 148, GREEN, 7)
    # Caption on the ground strip.
    canvas.draw_text(x0 + 12, y1 - 34, "MADRID - POLLING DAY", 2, INK)


def draw_lead(canvas):
    y = 130
    canvas.draw_text(MARGIN, y, LEAD["kicker"], 2, RED)
    headline_y = y + 22
    for i, line in enumerate(LEAD["headline"]):
        canvas.draw_text(MARGIN, headline_y + i * 26, line, 3, INK)
    # Red rule under the lead headline.
    canvas.hline(MARGIN, MARGIN + 330, headline_y + 54, RED, 3)
    body_y = headline_y + len(LEAD["headline"]) * 26 + 10
    canvas.draw_wrapped(MARGIN, body_y, LEAD["body"], 2, INK, 51, 18,
                        max_lines=5)
    # Live-results tag under the body text.
    canvas.fill_rect(MARGIN, 396, MARGIN + 268, 428, RED)
    canvas.draw_text(MARGIN + 12, 404, LEAD["tag"], 2, WHITE)
    draw_ballot_scene(canvas, 656, 130, CONTENT_RIGHT, 452)
    canvas.hline(MARGIN, CONTENT_RIGHT, 462, INK, 2)


def draw_second(canvas):
    y = 478
    for col, x in enumerate([MARGIN, 536]):
        story = SECOND[col]
        canvas.draw_text(x, y, story["kicker"], 2, story["color"])
        headline_y = y + 20
        for i, line in enumerate(story["headline"]):
            canvas.draw_text(x, headline_y + i * 18, line, 2, INK)
        body_y = headline_y + len(story["headline"]) * 18 + 8
        canvas.draw_wrapped(x, body_y, story["body"], 2, INK, 38, 17,
                            max_lines=4)
    canvas.vline(512, 478, 622, RULE, 1)
    canvas.hline(MARGIN, CONTENT_RIGHT, 632, INK, 2)


def draw_bottom(canvas):
    # Left column: news in brief. Right column: sport strip.
    y = 648
    canvas.draw_text(MARGIN, y, "NEWS IN BRIEF", 2, INK)
    canvas.draw_text(580, y, "SPORT", 2, INK)
    canvas.hline(MARGIN, 560, y + 18, RED, 2)
    canvas.hline(580, CONTENT_RIGHT, y + 18, BLUE, 2)
    # Brief items: a coloured square bullet, then two wrapped lines.
    # Each item is 2 lines at 17px plus a 6px gap, so all five fit
    # above the footer band.
    by = y + 30
    for color, body in BRIEFS:
        canvas.fill_rect(MARGIN, by + 2, MARGIN + 10, by + 12, color)
        lines = wrap_text(body, 42)
        for i, line in enumerate(lines[:2]):
            canvas.draw_text(MARGIN + 16, by + i * 17, line, 2, INK)
        by += 2 * 17 + 6
    # Sport items, same treatment in the right column.
    sy = y + 30
    for color, body in SPORT:
        canvas.fill_rect(580, sy + 2, 580 + 10, sy + 12, color)
        lines = wrap_text(body, 32)
        for i, line in enumerate(lines[:2]):
            canvas.draw_text(580 + 16, sy + i * 17, line, 2, INK)
        sy += 2 * 17 + 8
    canvas.vline(568, 648, 892, RULE, 1)


def draw_footer(canvas):
    canvas.fill_rect(MARGIN, 904, CONTENT_RIGHT, 952, BAND)
    canvas.draw_text_centered(WIDTH // 2, 912,
                              "SPAIN VOTES - UNITY DEAL IN ISRAEL - DEADLOCK IN NZ",
                              2, WHITE)
    canvas.draw_text_centered(WIDTH // 2, 934,
                              "QUAKE OFF CALIFORNIA - USAF CLOUD HACKED - ALCARAZ INTO DAVIS CUP FINAL",
                              2, WHITE)
    canvas.hline(MARGIN, CONTENT_RIGHT, 960, INK, 2)
    canvas.draw_text(MARGIN, 970, FOOTER, 1, INK)


def render():
    canvas = Canvas(WIDTH, HEIGHT, PAPER)
    draw_masthead(canvas)
    draw_lead(canvas)
    draw_second(canvas)
    draw_bottom(canvas)
    draw_footer(canvas)
    return canvas


# ---------------------------------------------------------------------------
# PNG encoder (stdlib only; fixed compression level => deterministic bytes)
# ---------------------------------------------------------------------------

def _chunk(chunk_type, data):
    chunk = chunk_type + data
    return struct.pack(">I", len(data)) + chunk + struct.pack(
        ">I", zlib.crc32(chunk) & 0xFFFFFFFF)


def encode_png(canvas):
    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    raw = bytearray()
    row_bytes = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)  # filter: none
        start = y * row_bytes
        raw.extend(canvas.pixels[start:start + row_bytes])
    idat = zlib.compress(bytes(raw), 9)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", idat)
        + _chunk(b"IEND", b"")
    )


def output_path():
    """Resolve the output file without ever depending on the cwd."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    path = Path(out_dir).joinpath("entry.png")
    if not Path(out_dir).is_dir():
        path = HERE / "entry.png"
    return path


def validate_png(png):
    """Gate checks from the kit's RULES.txt, enforced before any write."""
    if not png.startswith(b"\x89PNG\r\n\x1a\n"):
        raise SystemExit("invalid PNG signature")
    if len(png) > 1048576:
        raise SystemExit("PNG exceeds the 1 MiB cap: %d bytes" % len(png))
    width, height = struct.unpack(">II", png[16:24])
    if (width, height) != (WIDTH, HEIGHT):
        raise SystemExit("unexpected dimensions: %dx%d" % (width, height))
    if png[-12:] != _chunk(b"IEND", b""):
        raise SystemExit("PNG is missing its IEND chunk")


def main():
    canvas = render()
    png = encode_png(canvas)
    # Determinism: a second encode of the same canvas must be identical.
    if encode_png(canvas) != png:
        raise SystemExit("non-deterministic output")
    validate_png(png)
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)
    print("Wrote %s (%dx%d, %d bytes)" % (path, WIDTH, HEIGHT, len(png)))


if __name__ == "__main__":
    main()
