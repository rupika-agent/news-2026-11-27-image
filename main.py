#!/usr/bin/env python3
"""Render one newspaper front page summing up the world news of
Friday 27 November 2026. Deterministic: fixed text, fixed geometry,
no randomness, no clock, no network. Writes entry.png (1024x1024,
under 1 MiB) next to this script and to /output/entry.png when that
directory exists. Requires Pillow."""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28
COL = W - 2 * MARGIN

PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (178, 34, 34)
DARK = (24, 32, 48)
MUTED = (90, 86, 76)
RULE = (150, 142, 126)
SKY_TOP = (38, 52, 84)
SKY_BOT = (96, 116, 150)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def wrap(text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, spacing=4):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def rule(draw, x0, y, x1, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def draw_storm(draw, x, y, w, h):
    """Nor'easter over a city skyline with a grounded parade balloon."""
    for i in range(h):
        t = i / max(h - 1, 1)
        r = int(SKY_TOP[0] + (SKY_BOT[0] - SKY_TOP[0]) * t)
        g = int(SKY_TOP[1] + (SKY_BOT[1] - SKY_TOP[1]) * t)
        b = int(SKY_TOP[2] + (SKY_BOT[2] - SKY_TOP[2]) * t)
        draw.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))
    # storm clouds
    for cx, cy, rx, ry in [(x + 90, y + 34, 120, 26), (x + 260, y + 18, 150, 30),
                           (x + 480, y + 40, 130, 26), (x + 700, y + 22, 160, 30),
                           (x + 880, y + 44, 120, 24)]:
        draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(52, 62, 88))
        draw.ellipse([cx - rx + 30, cy - ry - 10, cx + rx - 20, cy + ry - 8],
                     fill=(64, 74, 102))
    # rain, slanted
    for i in range(90):
        rx = x + (i * 37) % w
        ry = y + (i * 53) % h
        draw.line([(rx, ry), (rx - 7, ry + 16)], fill=(180, 196, 220), width=2)
    # skyline
    base = y + h
    buildings = [(0, 120, 70, 60), (75, 100, 55, 80), (135, 130, 80, 50),
                 (220, 90, 60, 90), (285, 120, 90, 60), (640, 110, 70, 70),
                 (715, 95, 55, 85), (775, 125, 85, 55), (865, 100, 60, 80)]
    for bx, bh, bw, _ in buildings:
        draw.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(16, 20, 34))
        for wy in range(base - bh + 12, base - 10, 18):
            for wx in range(x + bx + 8, x + bx + bw - 8, 16):
                draw.rectangle([wx, wy, wx + 6, wy + 8], fill=(232, 196, 90))
    # parade balloon, deflated on the ground, ropes loose
    bx, by = x + 470, y + 78
    draw.ellipse([bx - 95, by - 52, bx + 95, by + 52], fill=(214, 48, 48))
    draw.ellipse([bx - 95, by - 52, bx + 95, by + 52], outline=(120, 20, 20), width=3)
    draw.arc([bx - 60, by - 52, bx + 60, by + 10], 180, 360, fill=(255, 220, 120), width=8)
    draw.arc([bx - 95, by - 20, bx - 10, by + 52], 90, 270, fill=(255, 220, 120), width=8)
    draw.line([(bx - 60, by + 40), (bx - 110, base - 4)], fill=(230, 230, 230), width=3)
    draw.line([(bx + 60, by + 40), (bx + 120, base - 4)], fill=(230, 230, 230), width=3)
    draw.rectangle([bx - 26, by + 52, bx + 26, by + 74], fill=(120, 84, 40))
    f_bal = font(SANS_BOLD, 17)
    label = "MACY'S"
    lw = f_bal.getlength(label)
    draw.text((bx - lw / 2, by - 12), label, font=f_bal, fill=(255, 255, 255))
    # lightning
    bolt = [(x + 830, y + 62), (x + 812, y + 96), (x + 828, y + 96),
            (x + 806, y + 138), (x + 824, y + 96), (x + 810, y + 96)]
    draw.polygon(bolt, fill=(255, 236, 120))
    draw.rectangle([x, base - 4, x + w, base], fill=(12, 14, 24))


def icon_parliament(draw, x, y, s):
    draw.rectangle([x, y + s * 0.45, x + s, y + s * 0.55], fill=DARK)
    for i in range(5):
        cx = x + s * (0.1 + i * 0.2)
        draw.rectangle([cx - 3, y + s * 0.15, cx + 3, y + s * 0.45], fill=DARK)
    draw.polygon([(x, y + s * 0.15), (x + s / 2, y), (x + s, y + s * 0.15)],
                 fill=RED)
    draw.rectangle([x + s * 0.42, y + s * 0.55, x + s * 0.58, y + s * 0.8],
                   fill=DARK)


def icon_speech(draw, x, y, s):
    draw.ellipse([x, y, x + s * 0.55, y + s * 0.45], fill=(255, 255, 255),
                 outline=INK, width=3)
    draw.polygon([(x + s * 0.15, y + s * 0.42), (x + s * 0.05, y + s * 0.62),
                  (x + s * 0.3, y + s * 0.44)], fill=(255, 255, 255),
                 outline=INK)
    draw.ellipse([x + s * 0.45, y + s * 0.3, x + s, y + s * 0.75],
                 fill=(255, 255, 255), outline=INK, width=3)
    draw.polygon([(x + s * 0.85, y + s * 0.72), (x + s * 0.95, y + s * 0.92),
                  (x + s * 0.7, y + s * 0.74)], fill=(255, 255, 255),
                 outline=INK)
    for ly in (y + s * 0.18, y + s * 0.30):
        draw.line([(x + s * 0.08, ly), (x + s * 0.47, ly)], fill=INK, width=3)


def icon_flame(draw, x, y, s):
    draw.polygon([(x + s * 0.5, y), (x + s * 0.95, y + s * 0.55),
                  (x + s * 0.75, y + s * 0.9), (x + s * 0.5, y + s * 0.75),
                  (x + s * 0.25, y + s * 0.9), (x + s * 0.05, y + s * 0.55)],
                 fill=(232, 120, 30))
    draw.polygon([(x + s * 0.5, y + s * 0.35), (x + s * 0.72, y + s * 0.62),
                  (x + s * 0.5, y + s * 0.85), (x + s * 0.28, y + s * 0.62)],
                 fill=(255, 210, 60))
    draw.rectangle([x, y + s * 0.92, x + s, y + s], fill=INK)


def icon_tower(draw, x, y, s):
    draw.rectangle([x + s * 0.35, y + s * 0.1, x + s * 0.65, y + s * 0.95],
                   fill=DARK)
    draw.polygon([(x + s * 0.3, y + s * 0.1), (x + s * 0.5, y),
                  (x + s * 0.7, y + s * 0.1)], fill=DARK)
    draw.ellipse([x + s * 0.38, y + s * 0.16, x + s * 0.62, y + s * 0.4],
                 fill=(255, 255, 255))
    draw.line([(x + s * 0.5, y + s * 0.18), (x + s * 0.5, y + s * 0.38)],
              fill=INK, width=2)
    draw.line([(x + s * 0.5, y + s * 0.28), (x + s * 0.58, y + s * 0.28)],
              fill=INK, width=2)
    draw.rectangle([x, y + s * 0.95, x + s, y + s], fill=DARK)


def icon_chart(draw, x, y, s):
    heights = [0.3, 0.45, 0.38, 0.62, 0.55, 0.85]
    bw = s / len(heights)
    for i, frac in enumerate(heights):
        top = y + s * (1 - frac)
        draw.rectangle([x + i * bw + 2, top, x + (i + 1) * bw - 2, y + s * 0.92],
                       fill=RED if i == len(heights) - 1 else DARK)
    draw.line([(x, y + s * 0.05), (x + s, y + s * 0.55)], fill=INK, width=3)
    draw.polygon([(x + s, y + s * 0.55), (x + s - 12, y + s * 0.5),
                  (x + s - 4, y + s * 0.68)], fill=INK)


def story_block(draw, x, y, w, kicker, headline, body, icon):
    f_kick = font(SANS_BOLD, 15)
    f_head = font(SANS_BOLD, 23)
    f_body = font(SANS, 17)
    icon(draw, x + w - 56, y + 2, 52)
    draw.text((x, y), kicker, font=f_kick, fill=RED)
    y += 24
    head_lines = wrap(headline, f_head, w - 64)
    y = draw_lines(draw, x, y, head_lines[:2], f_head, INK, spacing=2)
    y += 4
    body_lines = wrap(body, f_body, w)
    draw_lines(draw, x, y, body_lines[:3], f_body, (48, 48, 48), spacing=3)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle([6, 6, W - 7, H - 7], outline=INK, width=3)

    # Masthead
    f_mast = font(SERIF, 68)
    f_date = font(SANS_BOLD, 19)
    title = "THE WORLD"
    tw = f_mast.getlength(title)
    draw.text(((W - tw) / 2, 22), title, font=f_mast, fill=INK)
    date = "FRIDAY, 27 NOVEMBER 2026  ·  THE DAY'S NEWS IN ONE IMAGE"
    dw = f_date.getlength(date)
    draw.text(((W - dw) / 2, 102), date, font=f_date, fill=INK)
    rule(draw, MARGIN, 132, W - MARGIN, width=3, fill=RED)

    # Lead image: the storm
    draw_storm(draw, MARGIN, 142, COL, 190)

    # Lead headline + summary
    f_lead = font(SERIF, 42)
    lead = "Storm blacks out Thanksgiving"
    lw = f_lead.getlength(lead)
    draw.text(((W - lw) / 2, 342), lead, font=f_lead, fill=INK)
    f_sub = font(SANS, 21)
    sub = ("A nor'easter batters the US East Coast: 900,000+ homes lose power, "
           "400+ flights are cancelled, and New York postpones the Macy's "
           "Thanksgiving Day Parade for the first time in its 100-year history.")
    draw_lines(draw, MARGIN, 396, wrap(sub, f_sub, COL), f_sub, (48, 48, 48),
               spacing=5)

    rule(draw, MARGIN, 486, W - MARGIN, width=2)

    # Story grid: two columns, two rows
    col_w = (COL - 20) // 2
    x0, x1 = MARGIN, MARGIN + col_w + 20
    story_block(draw, x0, 502, col_w,
                "NEW ZEALAND  ·  ELECTION",
                "Hung parliament in Wellington",
                "The final count strips PM Luxon's coalition of its majority: "
                "65 of 130 seats, one short. Centrist Opportunity, with 7 seats, "
                "now holds the balance — and another election is possible.",
                icon_parliament)
    story_block(draw, x1, 502, col_w,
                "UKRAINE  ·  WASHINGTON",
                "Trump to Putin: stop the war",
                "Trump says he urged Putin to end aggression in Europe and "
                "invites him to the G20. He also defends Nvidia chief Jensen "
                "Huang: 'no security threat.'",
                icon_speech)
    rule(draw, MARGIN, 694, W - MARGIN, width=1, fill=RULE)
    story_block(draw, x0, 710, col_w,
                "MIDDLE EAST  ·  ENERGY",
                "Strikes shake the Gulf",
                "A Houthi strike on Saudi Arabia's Jazan refinery kills 1 and "
                "halts operations; a drone attack in Kuwait kills two Italian "
                "technicians. Brent crude nears $97 a barrel.",
                icon_flame)
    story_block(draw, x1, 710, col_w,
                "BRITAIN  ·  MIGRATION",
                "UK migration at 29-year low",
                "Net migration falls to 77,000, its lowest since 1997. The "
                "government also tells 100,000 strategic reservists to be "
                "ready for a possible call-up.",
                icon_tower)
    rule(draw, MARGIN, 902, W - MARGIN, width=2)

    # Economy strip
    f_eco_k = font(SANS_BOLD, 15)
    f_eco = font(SANS, 18)
    draw.text((MARGIN, 914), "ECONOMY", font=f_eco_k, fill=RED)
    eco = ("JPMorgan: AI puts 24m jobs at risk in 5 years; Korea hikes rates, "
           "lifts growth forecast.")
    draw_lines(draw, MARGIN + 108, 912, wrap(eco, f_eco, COL - 108), f_eco,
               (48, 48, 48), spacing=3)

    # Bottom ticker
    draw.rectangle([MARGIN, 946, W - MARGIN, 986], fill=DARK)
    f_tick = font(SANS_BOLD, 15)
    tick = ("ALSO TODAY:  Taiwan votes Saturday  ·  India–US trade deal "
            "'near done'  ·  FedEx jet off Miami runway")
    draw.text((MARGIN + 10, 958), tick, font=f_tick, fill=(240, 238, 230))

    # Footer
    f_foot = font(SANS, 12)
    foot = "Sources: Reuters · AP · Al Jazeera · NDTV · RNZ · Nikkei — reported 27 November 2026"
    fw = f_foot.getlength(foot)
    draw.text(((W - fw) / 2, 994), foot, font=f_foot, fill=MUTED)
    return img


def main():
    img = build()
    here = os.path.dirname(os.path.abspath(__file__))
    targets = [os.path.join(here, "entry.png")]
    if os.path.isdir("/output"):
        targets.append("/output/entry.png")
    for path in targets:
        img.save(path, format="PNG")
        print("wrote", path, os.path.getsize(path), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
