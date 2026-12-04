#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news image (1024x1024 PNG).

Reads the 29 stories from stories.md in this folder (headline, place,
fact, source), draws a header, a world map with a place marker per story
(accurate continent data from ~/workspace/make-fun/world_map.py, which
includes Japan), and a 3-column grid of story cards with a colour label
per category. No network. Deterministic: same stories.md -> same PNG.
"""
import os
import re
import sys

sys.path.insert(0, "/home/hatch/workspace/make-fun")

from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from world_map import draw_dot, draw_map  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FDB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


# Category colours.
CATS = {
    "POLITICS": "#C0392B",
    "WORLD": "#D97706",
    "ECONOMY": "#2E7D32",
    "TECH": "#1565C0",
    "CULTURE": "#7B1FA2",
    "SPORT": "#00897B",
}

# Per story (1-based, same order as stories.md): category, lon, lat.
# Coordinates are the city / place where the story happened.
META = [
    ("POLITICS", 77.2, 28.6),    # 1  New Delhi
    ("POLITICS", -77.0, 38.9),   # 2  Washington DC
    ("POLITICS", 35.2, 31.8),    # 3  Jerusalem
    ("POLITICS", -74.0, 40.7),   # 4  United Nations, New York
    ("POLITICS", 4.35, 50.85),   # 5  Brussels
    ("POLITICS", 77.6, 34.15),   # 6  Leh, Ladakh
    ("WORLD", 30.5, 50.45),      # 7  Kyiv
    ("WORLD", 36.6, 50.6),       # 8  Belgorod
    ("WORLD", 34.45, 31.5),      # 9  Gaza
    ("WORLD", 32.5, 15.6),       # 10 Khartoum, Sudan
    ("WORLD", 38.7, 9.0),        # 11 Addis Ababa, Horn of Africa
    ("WORLD", 90.4, 23.8),       # 12 Dhaka
    ("WORLD", 2.35, 48.85),      # 13 Paris
    ("WORLD", 34.8, 40.55),      # 14 Corum, Turkey
    ("WORLD", 10.75, 59.9),      # 15 Oslo
    ("ECONOMY", 77.6, 13.0),     # 16 Bengaluru (Flipkart)
    ("ECONOMY", 72.8, 19.1),     # 17 Mumbai (Sensex)
    ("ECONOMY", 77.6, 13.0),     # 18 Bengaluru (Razorpay)
    ("ECONOMY", -0.1, 51.5),     # 19 London (Brent crude)
    ("TECH", -77.0, 38.9),       # 20 Washington DC (Senate hearing)
    ("TECH", 77.2, 28.6),        # 21 New Delhi (Anthropic lab)
    ("TECH", 40.6, 62.9),        # 22 Plesetsk cosmodrome
    ("TECH", -122.3, 47.6),      # 23 Seattle (Amazon)
    ("CULTURE", -118.2, 34.05),  # 24 Los Angeles (AFI)
    ("CULTURE", 103.85, 1.29),   # 25 Singapore
    ("CULTURE", -74.0, 40.7),    # 26 New York (National Board of Review)
    ("SPORT", 6.14, 46.2),       # 27 Geneva (World Chess Championship)
    ("SPORT", 79.1, 21.15),      # 28 Nagpur
    ("SPORT", -1.6, 54.98),      # 29 Newcastle
]

# Short one-line sub-labels for the cards (same order as stories.md).
SUBS = [
    "INDIA · Passed 177–65, states must ratify",
    "USA · Trump tells Axios: no support yet",
    "ISRAEL · Allied MPs break with veto",
    "UNITED NATIONS · 91 back return of children",
    "EUROPE · €90bn from frozen Russian assets",
    "INDIA · First elections to eight councils",
    "UKRAINE · Third straight day of attacks",
    "RUSSIA · Two killed, three wounded",
    "GAZA · At least 20,000 tents flooded",
    "SUDAN · UAE cites peace-plan differences",
    "AFRICA · Famine risk grows, Guterres says",
    "BANGLADESH · Return before or after 16 Dec",
    "FRANCE · Aide faces Ghouta attack case",
    "TURKEY · Disaster agency confirms 5.5",
    "NORWAY · Frydnes denied a second term",
    "INDIA · Bhagat takes over from Feb 2027",
    "INDIA · Sensex down 263, Nifty holds",
    "INDIA · Updated papers for listing",
    "GLOBAL · Brent above $91, WTI at $84",
    "USA · Huang testifies to US Senate",
    "INDIA · Applied AI lab from early 2027",
    "RUSSIA · Launched from Plesetsk",
    "USA · Quick Docs, Sheets and Slides",
    "USA · Dune: Part Three, The Odyssey",
    "SINGAPORE · Japan tops tally, 8 wins",
    "USA · Best film of 2026 (2 December)",
    "SWITZERLAND · Sindarov leads 4.5–2.5",
    "INDIA · Punjab post record 326/7",
    "ENGLAND · Barnes scores twice",
]

NAVY = "#13253F"
CREAM = "#FBF7EE"
GOLD = "#FFD166"
GREY = "#5A5A5A"

LINE_RE = re.compile(r"^(\d+)\.\s+(.+?)\s+—\s+(.+?)\s+—\s+(.+?)\s+—\s+(.+)$")


def load_stories_ordered(path):
    stories = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = LINE_RE.match(line.strip())
            if m:
                stories.append((int(m.group(1)), m.group(2), m.group(3),
                                m.group(4), m.group(5)))
    stories.sort(key=lambda t: t[0])
    return [(h, p, fa, s) for _n, h, p, fa, s in stories]


def wrap_lines(draw, text, fnt, width, max_lines=2):
    """Greedy word wrap; truncate the last line with an ellipsis."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while draw.textlength(lines[-1] + "…", font=fnt) > width and len(lines[-1]) > 1:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + "…"
    return lines


def shorten(draw, text, fnt, width):
    """Cut one line to width, adding an ellipsis if needed."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    while draw.textlength(text + "…", font=fnt) > width and len(text) > 1:
        text = text[:-1]
    return text.rstrip() + "…"


def main():
    stories = load_stories_ordered(os.path.join(HERE, "stories.md"))
    assert len(stories) == 29, f"expected 29 stories, got {len(stories)}"
    assert len(META) == 29
    assert len(SUBS) == 29

    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # ---------- header ----------
    d.rectangle([0, 0, W, 110], fill=NAVY)
    d.text((24, 14), "4 DECEMBER 2026", font=font(FDB, 54), fill="white")
    d.text((26, 76), "WORLD NEWS IN ONE IMAGE  ·  FRIDAY", font=font(FDB, 19), fill=GOLD)
    gx, gy, gr = 818, 55, 30
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline="white", width=2)
    d.ellipse([gx - 12, gy - gr, gx + 12, gy + gr], outline="white", width=1)
    d.line([gx - gr, gy, gx + gr, gy], fill="white", width=1)
    d.text((1000, 38), "29 STORIES", font=font(FDB, 19), fill="white", anchor="ra")
    d.text((1000, 63), "AROUND THE WORLD", font=font(FDB, 12), fill=GOLD, anchor="ra")

    # ---------- world map strip ----------
    mx0, my0, mw, mh = 12, 118, 1000, 170
    d.rounded_rectangle([mx0, my0, mx0 + mw, my0 + mh], radius=10,
                        fill="#D9E8F2", outline="#B9CBD8", width=1)
    draw_map(d, mx0 + 6, my0 + 6, mw - 12, mh - 12, "#A9BC8F", outline_color="#7A8B6D")
    d.text((mx0 + 12, my0 + 8), "WHERE IT HAPPENED", font=font(FDB, 12), fill="#33506B")
    for (headline, place, fact, _src), (cat, lon, lat) in zip(stories, META):
        draw_dot(d, lon, lat, mx0 + 6, my0 + 6, mw - 12, mh - 12,
                 5, CATS[cat], outline="white")

    # ---------- story grid: 3 cols x 10 rows (29 stories + legend) ----------
    gx0, gy0 = 12, 296
    col_w, row_h, gap = 328, 68, 8
    cell_h = row_h - 6
    f_head = font(FDB, 14)
    f_sub = font(FD, 11)
    f_num = font(FDB, 15)

    for i, ((headline, place, fact, _src), (cat, _lon, _lat)) in enumerate(zip(stories, META)):
        col, row = i % 3, i // 3
        x = gx0 + col * (col_w + gap)
        y = gy0 + row * row_h
        colour = CATS[cat]
        d.rounded_rectangle([x, y, x + col_w, y + cell_h], radius=6,
                            fill="white", outline="#E0D9C8", width=1)
        d.rounded_rectangle([x, y, x + 6, y + cell_h], radius=3, fill=colour)
        d.text((x + 14, y + 8), str(i + 1), font=f_num, fill=colour)
        lines = wrap_lines(d, headline, f_head, col_w - 52)
        ty = y + 7
        for ln in lines:
            d.text((x + 42, ty), ln, font=f_head, fill="#1A1A1A")
            ty += 17
        sub = shorten(d, SUBS[i], f_sub, col_w - 52)
        d.text((x + 42, y + cell_h - 18), sub, font=f_sub, fill=GREY)

    # legend cell (last cell: row 9, col 2)
    x = gx0 + 2 * (col_w + gap)
    y = gy0 + 9 * row_h
    d.rounded_rectangle([x, y, x + col_w, y + cell_h], radius=6,
                        fill="#F1EAD9", outline="#E0D9C8", width=1)
    d.text((x + 12, y + 6), "HOW TO READ", font=font(FDB, 11), fill="#33506B")
    for k, (name, colour) in enumerate(CATS.items()):
        lx = x + 12 + (k % 2) * 160
        ly = y + 24 + (k // 2) * 13
        d.ellipse([lx, ly + 1, lx + 9, ly + 10], fill=colour)
        d.text((lx + 13, ly), name, font=font(FD, 10), fill="#333333")

    # ---------- footer ----------
    d.text((W // 2, 992),
           "All 29 stories were reported by 09:00 JST on Friday 4 December 2026",
           font=font(FD, 12), fill=GREY, anchor="ma")
    d.text((W // 2, 1008),
           "Sources: Reuters · AP · BBC · Economic Times · JagranJosh · AFI",
           font=font(FD, 10), fill="#8A8A8A", anchor="ma")

    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
