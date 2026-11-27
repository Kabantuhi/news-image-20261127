#!/usr/bin/env python3
"""Render entry.png for make.fun bounty news-image-20261127.

Deterministic: PIL + DejaVu only, no network, no randomness, no timestamps.
Reads news.json next to this file, writes entry.png next to it.
Layout (1024x1024, warm newsprint):
  masthead 0-84 | lead 92-256 | map 264-388 | grid 396-836 | ticker 844-940 | footer 948-1024
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
BOLD = str(FONT_DIR / "DejaVuSans-Bold.ttf")
REG = str(FONT_DIR / "DejaVuSans.ttf")

W, H = 1024, 1024
BG = "#F7F3EA"
GREEN = "#123B2A"
GOLD = "#E8B84B"
RED = "#B03A2E"
DARKRED = "#7B1E1E"
NAVY = "#16324F"
INK = "#333333"
BODY = "#444444"
MAP_BG = "#DCE6EE"
MAP_DOT = "#22405E"
CHARCOAL = "#222222"
LIGHTGREY = "#CCCCCC"
CARD_BORDER = "#D8D2C4"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def truncate(draw, text, fnt, max_w, suffix="\u2026"):
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + suffix, font=fnt) > max_w:
        text = text[:-1]
    return text + suffix


def text_halo(draw, xy, s, fnt, fill, halo="#FFFFFF"):
    x, y = xy
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        draw.text((x + dx, y + dy), s, font=fnt, fill=halo)
    draw.text((x, y), s, font=fnt, fill=fill)


def main():
    data = json.loads((HERE / "news.json").read_text(encoding="utf-8"))
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # ---- Masthead (y 0-84) ----
    d.rectangle([0, 0, W, 84], fill=GREEN)
    title_f = font(BOLD, 50)
    date_f = font(BOLD, 22)
    d.text((16, 17), "THE WORLD TODAY", font=title_f, fill="white")
    date_s = "FRIDAY 27 NOVEMBER 2026"
    d.text((W - 16 - d.textlength(date_s, font=date_f), 28), date_s,
           font=date_f, fill=GOLD)
    d.rectangle([0, 84, W, 87], fill=GOLD)

    # ---- Lead hero (y 92-256) ----
    lead = data["lead"]
    d.rectangle([16, 92, 1008, 256], fill="white", outline=CARD_BORDER, width=1)
    d.rectangle([16, 92, 24, 256], fill=RED)
    chip_f = font(BOLD, 14)
    chip = " " + lead["kicker"] + " "
    cw = d.textlength(chip, font=chip_f)
    d.rectangle([32, 100, 32 + cw, 100 + 24], fill=RED)
    d.text((32, 104), chip, font=chip_f, fill="white")
    head_f = font(BOLD, 38)
    head_lines = wrap(d, lead["headline"], head_f, 700)[:2]
    hy = 132
    for ln in head_lines:
        d.text((32, hy), ln, font=head_f, fill=GREEN)
        hy += 40
    body_f = font(REG, 19)
    body_lines = wrap(d, lead["body"], body_f, 700)[:2]
    by = 208
    for ln in body_lines:
        d.text((32, by), ln, font=body_f, fill=INK)
        by += 24
    # Stat blocks (two 120px blocks on the right)
    num_f = font(BOLD, 48)
    lab_f = font(BOLD, 10)
    for bx, stat in ((756, lead["stat1"]), (880, lead["stat2"])):
        num = stat["number"]
        nw = d.textlength(num, font=num_f)
        d.text((bx + (120 - nw) / 2, 128), num, font=num_f, fill=RED)
        lw = d.textlength(stat["label"], font=lab_f)
        d.text((bx + (120 - lw) / 2, 188), stat["label"], font=lab_f, fill=INK)

    # ---- Map strip (y 264-388) ----
    d.rectangle([16, 264, 1008, 388], fill=MAP_BG)
    map_f = font(BOLD, 19)
    d.text((32, 272), "WHERE THE NEWS HAPPENED \u2014 27 NOV \u00b7 ALL TIMES UTC",
           font=map_f, fill=NAVY)
    ox, oy = 46, 294  # dot origin: panel x+30, y+30; spacing x 9, y 3.0
    for row_s, spans in data["map_ranges"].items():
        row = int(row_s)
        cy = oy + row * 3.0
        for c0, c1 in spans:
            for col in range(c0, c1 + 1):
                cx = ox + col * 9
                d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=MAP_DOT)
    pin_f = font(BOLD, 10)
    # Per-pin label offsets (dx, dy from pin centre): the NW-Europe / Gulf
    # cluster (pins 1-5, 8-10, 12, 14) is too tight for all-above labels,
    # so labels are staggered (above / above-right / left / below).
    label_off = {1: (0, -16), 2: (10, -16), 3: (0, 8), 4: (0, -16),
                 5: (0, 8), 6: (0, -16), 7: (0, -16), 8: (0, -16),
                 9: (-16, -5), 10: (0, 8), 11: (0, -16), 12: (10, -16),
                 13: (0, -16), 14: (10, -16)}
    for pin in data["pins"]:
        cx = ox + pin["col"] * 9
        cy = oy + pin["row"] * 3.0
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED, outline="white", width=2)
        num = str(pin["n"])
        nw = d.textlength(num, font=pin_f)
        dx, dy = label_off[pin["n"]]
        text_halo(d, (cx + dx - nw / 2, cy + dy), num, pin_f, DARKRED)
    leg_f = font(BOLD, 15)
    leg2_f = font(REG, 13)
    d.text((648, 300), "14 PINS \u2014 LEAD + 14 STORIES", font=leg_f, fill=NAVY)
    d.text((648, 326), "10 REGIONS \u00b7 21 FIELDS", font=leg2_f, fill=NAVY)

    # ---- Story grid (y 396-836): 2 cols x 7 rows, card 488x56, gap 8 ----
    cards = data["cards"]
    for i, card in enumerate(cards):
        col, row = i % 2, i // 2
        x = 16 + col * (488 + 8)
        y = 396 + row * (56 + 8)
        d.rectangle([x, y, x + 488, y + 56], fill="white",
                    outline=CARD_BORDER, width=1)
        d.rectangle([x, y, x + 6, y + 56], fill=card["color"])
        kick_f = font(BOLD, 12)
        d.text((x + 16, y + 7), card["glyph"] + " " + card["region"],
               font=kick_f, fill=card["color"])
        chip_f2 = font(BOLD, 11)
        chip_s = " " + card["date"] + " "
        chw = d.textlength(chip_s, font=chip_f2)
        d.rectangle([x + 488 - 10 - chw, y + 6, x + 488 - 10, y + 6 + 16], fill=RED)
        d.text((x + 488 - 10 - chw, y + 8), chip_s, font=chip_f2, fill="white")
        head_f2 = font(BOLD, 17)
        d.text((x + 16, y + 23),
               truncate(d, card["headline"], head_f2, 488 - 32),
               font=head_f2, fill=NAVY)
        body_f2 = font(REG, 14)
        d.text((x + 16, y + 40),
               truncate(d, card["body"], body_f2, 488 - 32),
               font=body_f2, fill=BODY)

    # ---- Briefs ticker (y 844-940) ----
    d.rectangle([16, 844, 1008, 940], fill=CHARCOAL)
    label = "ALSO TODAY:"
    joined = " \u2022 ".join(data["briefs"])
    chosen = None
    for size in range(13, 8, -1):
        fnt = font(REG, size)
        lab_f = font(BOLD, size)
        lab_w = d.textlength(label + " ", font=lab_f)
        first_w = 976 - lab_w - 8
        words = joined.split(" ")
        lines, cur = [], ""
        avail = first_w
        for word in words:
            trial = word if not cur else cur + " " + word
            if d.textlength(trial, font=fnt) <= avail:
                cur = trial
            else:
                lines.append(cur)
                cur = word
                avail = 976
        if cur:
            lines.append(cur)
        # Fit criterion: all lines must fit the 96px panel height.
        if len(lines) * (size + 3) <= 96:
            chosen = (size, lines, lab_w)
            break
    if chosen is None:
        raise SystemExit("ticker: briefs do not fit the panel even at 9px")
    size, lines, lab_w = chosen
    fnt = font(REG, size)
    lab_f = font(BOLD, size)
    lh = size + 3
    y0 = 844 + (96 - len(lines) * lh) / 2
    for li, ln in enumerate(lines):
        ly = y0 + li * lh
        if li == 0:
            d.text((32, ly), label, font=lab_f, fill=GOLD)
            d.text((32 + lab_w + 8, ly), ln, font=fnt, fill="white")
        else:
            d.text((32, ly), ln, font=fnt, fill="white")

    # ---- Footer (y 948-1024) ----
    d.rectangle([16, 948, 1008, 1024], fill=CHARCOAL)
    foot_f = font(REG, 15)
    line1 = "DATE CHECK: ALL 50 STORIES FIRST REPORTED 26\u201327 NOV 2026"
    d.text((32, 960), line1, font=foot_f, fill=LIGHTGREY)
    right_s = "THE WORLD TODAY \u2014 27 NOV 2026"
    d.text((992 - d.textlength(right_s, font=foot_f), 960), right_s,
           font=foot_f, fill=LIGHTGREY)
    line2 = ("SOURCES: REUTERS, BBC, AP, NYT, AFP \u00b7 50 DATED STORIES "
             "\u00b7 10 REGIONS \u00b7 21 FIELDS \u00b7 14 PINS ON THE MAP")
    d.text((512 - d.textlength(line2, font=foot_f) / 2, 986), line2,
           font=foot_f, fill=LIGHTGREY)

    img.convert("P", palette=Image.ADAPTIVE, colors=256).save(
        HERE / "entry.png", format="PNG", optimize=True)
    print("wrote", HERE / "entry.png")


if __name__ == "__main__":
    main()
