#!/usr/bin/env python3
"""Render the 29 November 2026 world-news front page, 1024x1024 PNG.

Draws everything in code with Pillow (no network, no AI art): every headline
is a real, verified story from 29 November 2026. Deterministic: same input
always writes the same bytes (no timestamps, no randomness).
Run: python3 render.py  -> writes entry.png beside this file.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 20, 20)
NAVY = (20, 33, 61)
GOLD = (232, 184, 75)
RED = (178, 34, 34)
BLUE = (31, 78, 121)
GREEN = (30, 132, 73)
GREY = (90, 90, 90)
CARD = (255, 255, 255)
LINE = (200, 192, 175)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, fill=INK, leading=None):
    lh = leading or int(fnt.size * 1.32)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def kicker(draw, x, y, text, color=RED):
    f = font(SANSB, 17)
    draw.text((x, y), text, font=f, fill=color)
    return y + 24


def headline(draw, x, y, text, fnt, max_w, fill=INK):
    lh = int(fnt.size * 1.08)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def card(draw, x, y, w, h, fill=CARD):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=fill,
                           outline=LINE, width=2)
    return (x, y, w, h)


# ---------- small flat illustrations ----------
def spain_art(d, x, y, w, h):
    # ballot box + seat bars; fits in ~78px of height
    bx, by, bw, bh = x + 14, y + 6, 104, 66
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=8, fill=(178, 34, 34))
    d.rectangle([bx, by, bx + bw, by + 12], fill=(232, 184, 75))
    d.rectangle([bx + 34, by + 4, bx + 70, by + 8], fill=(20, 33, 61))
    d.polygon([(bx + 84, by - 18), (bx + 118, by - 18), (bx + 118, by + 8),
               (bx + 84, by + 8)], fill=(255, 255, 255), outline=(20, 33, 61))
    d.line([(bx + 91, by - 4), (bx + 98, by + 4), (bx + 112, by - 12)],
           fill=(30, 132, 73), width=4)
    # seat bars: PP 132, PSOE 116, Vox 52 (max 132 -> 150px)
    labels = [("PP", 132, BLUE), ("PSOE", 116, RED), ("Vox", 52, GREEN)]
    bx0, by0 = x + 150, y + 2
    for i, (name, seats, col) in enumerate(labels):
        yy = by0 + i * 26
        d.text((bx0, yy), name, font=font(SANSB, 15), fill=INK)
        d.rectangle([bx0 + 52, yy + 2, bx0 + 52 + int(seats / 132 * 150), yy + 16],
                    fill=col)
        d.text((bx0 + 52 + int(seats / 132 * 150) + 6, yy),
               str(seats), font=font(SANSB, 15), fill=INK)
    d.text((x + 370, y + 58), "176 for a majority",
           font=font(SANS, 13), fill=GREY)


def gulf_art(d, x, y, w, h):
    d.ellipse([x + w - 78, y + 8, x + w - 18, y + 68], fill=(230, 126, 34))
    for i, (yy, col) in enumerate([(y + 62, (222, 184, 135)),
                                   (y + 82, (205, 155, 100)),
                                   (y + 102, (186, 130, 80))]):
        d.arc([x - 40, yy - 30, x + w + 40, yy + 60], start=180, end=360,
              fill=col, width=14)


def starlink_art(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 33, 61))
    for (sx, sy) in [(x + 30, y + 20), (x + 90, y + 50), (x + 160, y + 14),
                     (x + 210, y + 60), (x + 250, y + 26), (x + 60, y + 80)]:
        d.ellipse([sx, sy, sx + 4, sy + 4], fill=(255, 255, 255))
    # satellite
    cx, cy = x + w // 2, y + h // 2 + 6
    d.rectangle([cx - 46, cy - 8, cx - 14, cy + 8], fill=(232, 184, 75))
    d.rectangle([cx + 14, cy - 8, cx + 46, cy + 8], fill=(232, 184, 75))
    d.rectangle([cx - 14, cy - 12, cx + 14, cy + 12], fill=(255, 255, 255),
                outline=(20, 33, 61))
    d.arc([cx - 70, cy - 58, cx + 70, cy + 58], start=200, end=340,
          fill=(232, 184, 75), width=4)
    d.arc([cx - 92, cy - 80, cx + 92, cy + 80], start=200, end=340,
          fill=(255, 255, 255), width=3)


def taiwan_art(d, x, y, w, h):
    # ballot slip with check (fits in ~64px)
    d.polygon([(x + 16, y + 4), (x + 96, y + 4), (x + 96, y + 62),
               (x + 16, y + 62)], fill=(255, 255, 255),
              outline=(20, 33, 61), width=3)
    d.line([(x + 28, y + 36), (x + 44, y + 50), (x + 82, y + 14)],
           fill=(30, 132, 73), width=6)
    d.text((x + 116, y + 8), "10 of 22", font=font(SANSB, 24), fill=NAVY)
    d.text((x + 116, y + 38), "mayor & county races", font=font(SANS, 15), fill=INK)


def quake_art(d, x, y, w, h):
    # volcano + seismograph zigzag on the left, magnitude on the right
    d.polygon([(x + 20, y + h - 8), (x + 95, y + 26), (x + 170, y + h - 8)],
              fill=(120, 72, 48))
    d.polygon([(x + 84, y + 36), (x + 95, y + 26), (x + 106, y + 36),
               (x + 100, y + 46), (x + 90, y + 46)], fill=(255, 255, 255))
    pts = []
    for i in range(0, 150, 8):
        yy = y + 12 + (12 if (i // 8) % 2 else -12)
        pts.append((x + 8 + i, yy))
    d.line(pts, fill=RED, width=3, joint="curve")
    d.text((x + 196, y + 8), "M 6.2", font=font(SANSB, 28), fill=RED)


def bank_art(d, x, y, w, h):
    # bank building, fits in ~64px
    d.polygon([(x + 22, y + 6), (x + 128, y + 6), (x + 75, y + 30)],
              fill=NAVY)
    for i in range(3):
        cx = x + 40 + i * 36
        d.rectangle([cx, y + 36, cx + 13, y + 58], fill=NAVY)
    d.rectangle([x + 22, y + 58, x + 128, y + 66], fill=NAVY)
    d.rectangle([x + 158, y + 16, x + 262, y + 46], fill=RED)
    d.text((x + 166, y + 22), "CLOSED", font=font(SANSB, 19), fill=(255, 255, 255))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    d.rectangle([0, 0, W, 104], fill=NAVY)
    d.text((28, 30), "THE WORLD IN ONE DAY", font=font(SERIF, 40), fill=(255, 255, 255))
    d.text((716, 20), "SUNDAY", font=font(SANSB, 30), fill=GOLD)
    d.text((716, 56), "29 NOVEMBER 2026", font=font(SANSB, 24), fill=(255, 255, 255))
    d.rectangle([0, 104, W, 110], fill=GOLD)
    d.text((28, 120), "Six stories that defined the day — from Madrid to Taipei",
           font=font(SANS, 20), fill=GREY)

    # ---- lead: Spain ----
    x, y, w, h = 28, 152, 612, 318
    card(d, x, y, w, h)
    yy = kicker(d, x + 16, y + 12, "LEAD  •  SPAIN")
    yy = headline(d, x + 16, yy, "SPAIN SWINGS RIGHT", font(SERIF, 52), w - 32)
    spain_art(d, x + 16, yy + 4, w - 32, 80)
    para(d, x + 16, y + 240,
         "Sánchez concedes defeat as the PP and Vox win a combined majority. "
         "Feijóo to become prime minister, ending eight years of Socialist rule.",
         font(SANS, 21), w - 32)

    # ---- right column ----
    rx, rw = 656, 340
    # Gulf
    x, y, w, h = rx, 152, rw, 152
    card(d, x, y, w, h)
    yy = kicker(d, x + 14, y + 10, "MIDDLE EAST")
    yy = headline(d, x + 14, yy, "GULF STRIKES, TROOPS SENT", font(SERIF, 27), w - 28)
    para(d, x + 14, yy + 4,
         "Saudi coalition trades strikes with the Houthis. Pakistan sends "
         "troops to Saudi Arabia.", font(SANS, 16), w - 28)
    # Starlink
    x, y, w, h = rx, 318, rw, 152
    card(d, x, y, w, h)
    yy = kicker(d, x + 14, y + 10, "TECH  •  WAR")
    yy = headline(d, x + 14, yy, "STARLINK IN THE CROSSFIRE", font(SERIF, 27), w - 28)
    para(d, x + 14, yy + 4,
         "Report: Iran used Starlink to attack U.S. forces. SpaceX denies it.",
         font(SANS, 16), w - 28)

    # ---- middle row: three panels ----
    panels = [
        (28, "TAIWAN", "TAIWAN VOTES LOCAL",
         "Opposition holds Taipei in local elections; the ruling DPP takes 10 "
         "of 22 mayor and county races.", taiwan_art),
        (356, "EARTHQUAKE", "QUAKE HITS KAMCHATKA",
         "A magnitude 6.2 earthquake strikes Russia's Kamchatka Peninsula.",
         quake_art),
        (684, "UNITED STATES", "BANK SEIZED IN THE U.S.",
         "United Fidelity ($5.9bn) shut in the biggest U.S. bank failure since "
         "2024; First Citizens takes over.", bank_art),
    ]
    for (x, kick, head, deck, art) in panels:
        y, w, h = 486, 312, 266
        card(d, x, y, w, h)
        yy = kicker(d, x + 14, y + 10, kick)
        yy = headline(d, x + 14, yy, head, font(SERIF, 27), w - 28)
        art(d, x + 14, yy + 2, w - 28, 66)
        para(d, x + 14, y + h - 100, deck, font(SANS, 17), w - 28)

    # ---- also today strip ----
    x, y, w, h = 28, 764, 968, 158
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=NAVY)
    d.text((x + 16, y + 12), "ALSO TODAY", font=font(SANSB, 19), fill=GOLD)
    items = [
        ("Beach Boys co-founder Mike Love dies at 85.", ),
        ("El Niño floods swamp streets in Peru and Ecuador.", ),
        ("Switzerland votes to ease arms-export rules.", ),
        ("1,700 migrants rescued off the Greek island of Crete.", ),
        ("Magnitude 5.0 quake rattles the Los Angeles coast.", ),
    ]
    col_w = (w - 32) // 2
    for i, (txt,) in enumerate(items):
        cx = x + 16 + (i % 2) * col_w
        cy = y + 44 + (i // 2) * 40
        d.ellipse([cx, cy + 6, cx + 8, cy + 14], fill=GOLD)
        para(d, cx + 16, cy, txt, font(SANS, 17), col_w - 24, fill=(255, 255, 255))

    # footer
    d.text((28, 932), "Sources: Reuters  •  Al Jazeera  •  CNN  •  SCMP  •  AP  •  AFP",
           font=font(SANS, 16), fill=GREY)
    d.text((28, 958), "THE WORLD IN ONE DAY  —  Sunday, 29 November 2026",
           font=font(SANSB, 16), fill=NAVY)

    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
