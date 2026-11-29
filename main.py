"""THE WORLD IN ONE DAY - Sunday, 29 November 2026.
Newspaper front page summarising real world news of 29 Nov 2026.
Pure Python 3.13 stdlib only. Deterministic: no network, no time,
no randomness. Writes one 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR
(or /output) as entry.png. PNG chunks are written by hand with
zlib + struct, using a small built-in 5x7 bitmap font.
"""
import math
import os
import struct
import zlib
from pathlib import Path

W = 1024
H = 1024
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK = (28, 28, 28)
RED = (178, 0, 0)
GREY = (110, 110, 110)
LIGHT = (238, 238, 238)

# 5x7 bitmap font: each glyph is 7 rows of 5 cells ('#' = ink).
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": (" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
}

FONT.update({
    "N": ("#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "  #  ", " #   ", " #   ", " #   "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    "-": ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    "/": ("    #", "   # ", "   # ", "  #  ", " #   ", "#    ", "#    "),
    "(": ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ")": (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    "%": ("#   #", "#  # ", "   # ", "  #  ", " #   ", "#  # ", "#   #"),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "&": (" ##  ", "#  # ", "#  # ", " #   ", "# # #", "#  # ", " ## #"),
    "+": ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    "=": ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
})


class Canvas:
    """Plain RGB buffer with rectangle and bitmap-text drawing."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set_pixel(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def text_width(self, text, scale):
        return len(text) * 6 * scale - scale

    def draw_text(self, text, x, y, scale, color):
        cx = x
        for ch in text.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                line = glyph[row]
                for col in range(5):
                    if line[col] == "#":
                        self.fill_rect(
                            cx + col * scale, y + row * scale,
                            scale, scale, color)
            cx += 6 * scale
        return cx

    def draw_centered(self, text, cx, y, scale, color):
        x = cx - self.text_width(text, scale) // 2
        return self.draw_text(text, x, y, scale, color)


def wrap_lines(text, max_width, scale, canvas):
    """Greedy word wrap; every returned line fits max_width pixels."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if canvas.text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(canvas, text, x, y, max_width, scale, color, leading):
    """Draw a wrapped paragraph; return the y just below it."""
    yy = y
    for line in wrap_lines(text, max_width, scale, canvas):
        canvas.draw_text(line, x, yy, scale, color)
        yy += 7 * scale + leading
    return yy


def draw_masthead(c):
    c.fill_rect(0, 0, W, 10, BLACK)
    c.draw_centered("THE WORLD IN ONE DAY", W // 2, 30, 5, BLACK)
    c.hline(32, 92, W - 64, BLACK, 4)
    c.draw_centered("SUNDAY, 29 NOVEMBER 2026  -  ONE DAY, EVERY STORY THAT MATTERED",
                    W // 2, 108, 2, DARK)
    c.hline(32, 136, W - 64, BLACK, 2)


def draw_lead(c):
    y = 156
    c.fill_rect(32, y, 190, 26, RED)
    c.draw_text("LEAD STORY", 44, y + 6, 2, WHITE)
    y += 40
    c.draw_text("SPAIN VOTES", 32, y, 8, BLACK)
    y += 7 * 8 + 14
    c.draw_text("GENERAL ELECTION TODAY - LIVE RESULTS COMING IN", 32, y, 2, RED)
    y += 7 * 2 + 16
    y = draw_para(
        c,
        "SPANIARDS GO TO THE POLLS TODAY IN A GENERAL ELECTION THAT "
        "WILL DECIDE THE COUNTRY'S NEXT GOVERNMENT. POLLING STATIONS "
        "OPENED ACROSS SPAIN THIS MORNING AND RESULTS ARE EXPECTED "
        "THROUGH THE EVENING AS THE COUNT COMES IN.",
        32, y, 600, 2, DARK, 4)
    c.hline(32, y + 6, 600, BLACK, 2)
    return y + 22


def draw_secondary(c, y):
    # Two side-by-side secondary stories under the lead.
    c.fill_rect(32, y, 292, 22, BLACK)
    c.draw_text("ISRAEL", 42, y + 5, 2, WHITE)
    yy = draw_para(
        c,
        "NETANYAHU OFFERS UNITY DEAL: PM PROPOSES A ROTATING UNITY "
        "GOVERNMENT, WITH RIVAL GADI EISENKOT TAKING THE FIRST TURN "
        "AS PRIME MINISTER. COALITION TALKS IN HERZLIYA TODAY.",
        32, y + 34, 292, 2, DARK, 4)
    c.fill_rect(352, y, 280, 22, BLACK)
    c.draw_text("NEW ZEALAND", 362, y + 5, 2, WHITE)
    yy2 = draw_para(
        c,
        "ELECTION ENDS IN DEADLOCK: THE RULING COALITION IS SHORT OF "
        "A MAJORITY AND AN OUTSIDER NOW HOLDS THE BALANCE OF POWER "
        "AS KINGMAKER IN TALKS TO FORM THE NEXT GOVERNMENT.",
        352, y + 34, 280, 2, DARK, 4)
    return max(yy, yy2) + 10


BRIEFS = [
    ("AFGHANISTAN BLAST",
     "EXPLOSION AT A MIDDLE SCHOOL IN EASTERN AFGHANISTAN KILLS AT "
     "LEAST 7-10 PEOPLE AND INJURES MORE THAN 100."),
    ("CALIFORNIA QUAKE",
     "MAGNITUDE 5.0 EARTHQUAKE OFF THE CALIFORNIA COAST. TREMORS "
     "FELT ACROSS LOS ANGELES. SMOKE AT CHEVRON EL SEGUNDO REFINERY."),
    ("USAF CLOUD HACKED",
     "HACKERS BREACHED THE US AIR FORCE CLOUD ONE PLATFORM, "
     "REUTERS REPORTS. CRITICAL SYSTEMS WERE NOT IMPACTED."),
    ("UK MIGRATION FALLS",
     "UK NET MIGRATION FALLS TO ITS LOWEST LEVEL SINCE 1997."),
    ("TAIWAN / CHINA",
     "CHINESE MILITARY TESTS NEW TAIWAN LANDING TACTICS IN COASTAL "
     "DRILLS. TAIWAN VOTES NUCLEAR BACK."),
]

SPORTS = [
    ("DAVIS CUP", "ALCARAZ POWERS SPAIN INTO THE FINAL, 2-0 OVER BRITAIN."),
    ("CHESS", "WORLD TITLE GAME 4: GUKESH VS SINDAROV DRAW, 2-2."),
    ("FOOTBALL", "BRENTFORD BEAT MANCHESTER UNITED 4-0 AT OLD TRAFFORD."),
    ("HOCKEY", "INDIA BEAT CHINA 3-1, WIN WOMEN'S ASIAN CHAMPIONS TROPHY."),
]


def draw_briefs(c, y):
    c.hline(32, y, W - 64, BLACK, 3)
    y += 12
    c.draw_text("NEWS IN BRIEF", 32, y, 3, RED)
    y += 7 * 3 + 12
    for head, body in BRIEFS:
        c.draw_text(head, 32, y, 2, BLACK)
        y += 7 * 2 + 4
        y = draw_para(c, body, 32, y, W - 64, 2, DARK, 2)
        y += 4
    return y


def draw_sport(c, y):
    c.fill_rect(32, y, W - 64, 28, BLACK)
    c.draw_text("SPORT", 44, y + 7, 2, WHITE)
    y += 36
    col_w = (W - 64) // 4
    bottom = y
    for i, (head, body) in enumerate(SPORTS):
        x = 32 + i * col_w
        c.draw_text(head, x, y, 2, RED)
        end = draw_para(c, body, x, y + 16, col_w - 16, 2, DARK, 2)
        bottom = max(bottom, end)
    return bottom + 4


def png_chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    raw = bytearray()
    for yy in range(canvas.h):
        raw.append(0)
        start = yy * canvas.w * 3
        raw += canvas.px[start:start + canvas.w * 3]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += png_chunk(b"IHDR", ihdr)
    blob += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += png_chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob)
    return len(blob)


def build_image():
    c = Canvas(W, H, WHITE)
    draw_masthead(c)
    y = draw_lead(c)
    y = draw_secondary(c, y)
    y = draw_briefs(c, y)
    y = draw_sport(c, y)
    c.hline(32, 992, W - 64, BLACK, 2)
    c.draw_centered("SOURCES: LIVE REPORTS, 29 NOVEMBER 2026", W // 2, 1002, 1, GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out_path = Path(out_dir) / "entry.png"
    canvas = build_image()
    size = write_png(canvas, out_path)
    if size > 1024 * 1024:
        raise ValueError("PNG over 1 MiB: %d bytes" % size)
    if not (0 < size < 1024 * 1024):
        raise ValueError("bad PNG size: %d" % size)
    print("wrote %s (%d bytes)" % (out_path, size))


if __name__ == "__main__":
    main()
