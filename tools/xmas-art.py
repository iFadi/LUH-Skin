#!/usr/bin/env python3
"""Generate the vector artwork of the Christmas edition into LUH-Style/images/xmas/.

Everything decorative is drawn here instead of being pasted in as bitmaps: the files stay
a few kilobytes, are sharp on every screen, and a colour or shape change is one edit plus
a re-run. Deterministic (fixed seed), so a re-run without changes produces identical files.

    python3 tools/xmas-art.py

The only bitmap is welfenschloss-night.png, derived from the existing line drawing with
ImageMagick (command at the bottom of this file's output).
"""
from __future__ import annotations

import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "LUH-Style" / "images" / "xmas"

# Palette: LUH blues, snow, and one warm candle gold. LUH green appears only in the lights.
NIGHT = "#0e3566"
ICE = "#c9dcef"
SNOW = "#ffffff"
SNOW_SHADE = "#dbe8f5"
LINE_DAY = "#99b9d8"      # $il-brand-primary-luh-light
FILL_DAY = "#f3f8fc"
GOLD = "#f5c451"
LUH_GREEN = "#c8d317"
LUH_BLUE = "#00509b"
DARK_BLUE = "#003668"


def svg(width: float, height: float, body: str, extra: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" {extra}>'
        f"{body}</svg>\n"
    )


def n(value: float) -> str:
    """Short number formatting keeps the files small."""
    return f"{value:.1f}".rstrip("0").rstrip(".")


def fir(cx: float, base: float, height: float, width: float, tiers: int, night: bool) -> str:
    """One fir: stacked boughs with a snow cap on each, drawn bottom tier first."""
    fill, stroke, sw = (NIGHT, "#8fb6dc", 0.9) if night else (FILL_DAY, LINE_DAY, 1.2)
    trunk_h = height * 0.07
    parts = [
        f'<rect x="{n(cx - width * 0.035)}" y="{n(base - trunk_h)}" width="{n(width * 0.07)}" '
        f'height="{n(trunk_h)}" fill="{stroke}"/>'
    ]
    crown = height - trunk_h
    step = crown / (tiers + 0.55)
    tier_h = step * 1.55
    for k in reversed(range(tiers)):
        ya = base - height + k * step            # apex of this tier
        yb = min(ya + tier_h, base - trunk_h)    # its drooping lower edge
        th = yb - ya
        wk = width * (0.34 + 0.66 * (k + 1) / tiers)
        parts.append(
            f'<path d="M{n(cx)},{n(ya)} Q{n(cx - wk * .17)},{n(ya + th * .58)} {n(cx - wk / 2)},{n(yb)} '
            f'Q{n(cx - wk * .27)},{n(yb - th * .2)} {n(cx)},{n(yb - th * .05)} '
            f'Q{n(cx + wk * .27)},{n(yb - th * .2)} {n(cx + wk / 2)},{n(yb)} '
            f'Q{n(cx + wk * .17)},{n(ya + th * .58)} {n(cx)},{n(ya)}Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
        )
        snow_stroke = "" if night else f' stroke="{LINE_DAY}" stroke-width=".7"'
        parts.append(
            f'<path d="M{n(cx)},{n(ya)} Q{n(cx - wk * .1)},{n(ya + th * .36)} {n(cx - wk * .27)},{n(ya + th * .6)} '
            f'Q{n(cx - wk * .16)},{n(ya + th * .46)} {n(cx - wk * .07)},{n(ya + th * .6)} '
            f'Q{n(cx + wk * .04)},{n(ya + th * .44)} {n(cx + wk * .13)},{n(ya + th * .58)} '
            f'Q{n(cx + wk * .2)},{n(ya + th * .48)} {n(cx + wk * .27)},{n(ya + th * .6)} '
            f'Q{n(cx + wk * .1)},{n(ya + th * .36)} {n(cx)},{n(ya)}Z" fill="{SNOW}"{snow_stroke}/>'
        )
    return "".join(parts)


def star(cx: float, cy: float, r: float, colour: str) -> str:
    """Four-pointed sparkle."""
    q = r * 0.22
    return (
        f'<path d="M{n(cx)},{n(cy - r)} Q{n(cx + q)},{n(cy - q)} {n(cx + r)},{n(cy)} '
        f'Q{n(cx + q)},{n(cy + q)} {n(cx)},{n(cy + r)} Q{n(cx - q)},{n(cy + q)} {n(cx - r)},{n(cy)} '
        f'Q{n(cx - q)},{n(cy - q)} {n(cx)},{n(cy - r)}Z" fill="{colour}"/>'
    )


def snowflake(cx: float, cy: float, r: float, colour: str, opacity: float = .8) -> str:
    """Drawn six-armed snowflake (three crossing strokes with small barbs)."""
    import math
    d = ""
    for k in range(6):
        ang = math.radians(60 * k + 30)
        ux, uy = math.cos(ang), math.sin(ang)
        d += f"M{n(cx)},{n(cy)}L{n(cx + ux * r)},{n(cy + uy * r)}"
        bx, by = cx + ux * r * .58, cy + uy * r * .58
        for side in (1, -1):
            a2 = ang + side * math.radians(55)
            d += f"M{n(bx)},{n(by)}L{n(bx + math.cos(a2) * r * .32)},{n(by + math.sin(a2) * r * .32)}"
    return (f'<path d="{d}" fill="none" stroke="{colour}" stroke-width=".9" '
            f'stroke-linecap="round" opacity="{opacity}"/>')


def snowman(cx: float, base: float) -> str:
    """Small snowman in the line style of the day scene, with a LUH-blue scarf."""
    line = "#7fa6cc"
    body_y, mid_y, head_y = base - 16, base - 41, base - 59.5
    parts = [
        # twig arms first, so the body overlaps their inner ends
        f'<path d="M{n(cx - 10)},{n(mid_y)} l-17,-9 m5,2.6 l-4,-6 m-1,3.4 l-6,1.5" fill="none" stroke="#8a6a4a" stroke-width="1.3" stroke-linecap="round"/>',
        f'<path d="M{n(cx + 10)},{n(mid_y)} l17,-11 m-5,3.2 l5,-5 m-1,2.4 l6,.5" fill="none" stroke="#8a6a4a" stroke-width="1.3" stroke-linecap="round"/>',
        f'<circle cx="{n(cx)}" cy="{n(body_y)}" r="16.5" fill="{SNOW}" stroke="{line}" stroke-width="1.2"/>',
        f'<circle cx="{n(cx)}" cy="{n(mid_y)}" r="12" fill="{SNOW}" stroke="{line}" stroke-width="1.2"/>',
        f'<circle cx="{n(cx)}" cy="{n(head_y)}" r="8.6" fill="{SNOW}" stroke="{line}" stroke-width="1.2"/>',
        # scarf
        f'<path d="M{n(cx - 8.6)},{n(head_y + 6.2)} q8.6,5.4 17.2,0 l.8,3.6 q-9.4,5.6 -18.8,0Z" fill="{LUH_BLUE}"/>',
        f'<path d="M{n(cx + 4)},{n(head_y + 9.4)} l4.6,1 l-1.6,12.5 l-5,-1.2Z" fill="{LUH_BLUE}"/>',
        # top hat
        f'<rect x="{n(cx - 9.5)}" y="{n(head_y - 8.6)}" width="19" height="2.4" rx="1.2" fill="{DARK_BLUE}"/>',
        f'<rect x="{n(cx - 6)}" y="{n(head_y - 19.5)}" width="12" height="11.5" rx="1" fill="{DARK_BLUE}"/>',
        f'<rect x="{n(cx - 6)}" y="{n(head_y - 11.6)}" width="12" height="2.2" fill="{LUH_GREEN}"/>',
        # face and buttons
        f'<circle cx="{n(cx - 3)}" cy="{n(head_y - 1.8)}" r="1" fill="{DARK_BLUE}"/>',
        f'<circle cx="{n(cx + 3)}" cy="{n(head_y - 1.8)}" r="1" fill="{DARK_BLUE}"/>',
        f'<path d="M{n(cx)},{n(head_y + .2)} l8.5,1.6 l-8.5,1.5Z" fill="#e8882f"/>',
        f'<circle cx="{n(cx)}" cy="{n(mid_y - 2)}" r="1.1" fill="{DARK_BLUE}"/>',
        f'<circle cx="{n(cx)}" cy="{n(mid_y + 4)}" r="1.1" fill="{DARK_BLUE}"/>',
    ]
    return "".join(parts)


def firs(night: bool) -> str:
    """A small grove. The tallest tree is the Christmas tree: a star on top and candle
    lights (night) or baubles (day). The day version adds a snowman and a few snowflakes."""
    # (centre x, base y, height, width, tiers), painted back to front.
    grove = [
        (70, 196, 120, 62, 4), (330, 198, 105, 56, 4), (430, 204, 78, 44, 3),
        (150, 204, 168, 84, 5), (255, 208, 132, 70, 4), (385, 212, 92, 52, 3),
        (30, 212, 70, 40, 3), (205, 214, 62, 36, 3),
    ]
    body = "".join(fir(*tree, night) for tree in grove)
    spots = [(141, 78), (160, 96), (136, 118), (166, 136), (128, 158), (171, 172), (150, 150)]
    if night:
        body += star(150, 31, 9, GOLD)
        body += f'<circle cx="150" cy="31" r="15" fill="{GOLD}" opacity=".18"/>'
        for x, y in spots:
            body += f'<circle cx="{x}" cy="{y}" r="2.1" fill="{GOLD}"/>'
            body += f'<circle cx="{x}" cy="{y}" r="5" fill="{GOLD}" opacity=".22"/>'
        return svg(470, 220, body)

    # Day scene (inside ILIAS, on white).
    body += f'<circle cx="150" cy="31" r="13" fill="{GOLD}" opacity=".2"/>'
    body += star(150, 31, 9.5, "#f2b632")
    colours = ["#f2b632", LUH_GREEN, "#5f9bd1", "#f2b632", "#5f9bd1", LUH_GREEN, "#f2b632"]
    for (x, y), colour in zip(spots, colours):
        body += f'<circle cx="{x}" cy="{y}" r="3" fill="{colour}" stroke="#fff" stroke-width=".6"/>'
    # snow line the scene stands on, running past the snowman
    body += f'<path d="M0,214 Q120,206 240,213 T470,212 T560,214" fill="none" stroke="{LINE_DAY}" stroke-width="1"/>'
    body += snowman(505, 213)
    for x, y, r in [(40, 70, 6), (250, 44, 7), (322, 70, 4.5), (398, 96, 5.5), (462, 60, 6.5), (530, 110, 4.5), (96, 34, 4.5)]:
        body += snowflake(x, y, r, LINE_DAY)
    return svg(560, 220, body)


def hill(front: bool) -> str:
    """A snow hill, stretched to the page width (the height is fixed in CSS). Two files,
    because the castle and the firs stand between the far hill and the near one."""
    if front:
        body = f'<path d="M0,104 C240,70 480,112 760,108 C1040,104 1240,70 1600,84 V160 H0Z" fill="{SNOW}"/>'
    else:
        # High on the left (behind the firs), gone by mid-page: the castle on the right
        # has to stand against the dark sky, its white lines vanish on a light hill.
        body = (f'<path d="M0,62 C120,30 260,30 380,56 C470,74 540,100 640,112 L1600,120 '
                f'V160 H0Z" fill="{ICE}"/>')
    return svg(1600, 160, body, 'preserveAspectRatio="none"')


def moon() -> str:
    body = (
        '<defs><radialGradient id="h"><stop offset=".35" stop-color="#fbe9b0" stop-opacity=".28"/>'
        '<stop offset="1" stop-color="#fbe9b0" stop-opacity="0"/></radialGradient>'
        '<mask id="c"><rect width="120" height="120" fill="#fff"/><circle cx="72" cy="52" r="24"/></mask></defs>'
        '<circle cx="60" cy="60" r="60" fill="url(#h)"/>'
        '<circle cx="60" cy="60" r="27" fill="#fdf1c7" mask="url(#c)"/>'
    )
    return svg(120, 120, body)


def stars() -> str:
    """Seamless tile of tiny stars; no star sits on an edge, so it repeats cleanly."""
    rng = random.Random(1831)  # founding year of the university's predecessor
    body = ""
    for _ in range(46):
        x, y = rng.uniform(6, 474), rng.uniform(6, 354)
        r = rng.choice([0.5, 0.6, 0.7, 0.8, 1.1])
        body += f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="#fff" opacity="{rng.choice([.35, .5, .65, .85])}"/>'
    for _ in range(3):
        body += star(rng.uniform(30, 450), rng.uniform(30, 330), 3.2, "#eaf3fb")
    return svg(480, 360, body)


def castle_glow(day: bool = False) -> str:
    """Lit windows, in the coordinate system of the 569x193 castle drawing. The day
    version (inside ILIAS, on white) is a deeper gold with a firmer core, otherwise the
    light would wash out on the white page."""
    colour, core, mid = ("#f0aa1e", ".9", ".5") if day else (GOLD, ".95", ".45")
    body = (
        f'<defs><radialGradient id="g"><stop offset="0" stop-color="{colour}" stop-opacity="{core}"/>'
        f'<stop offset=".45" stop-color="{colour}" stop-opacity="{mid}"/>'
        f'<stop offset="1" stop-color="{colour}" stop-opacity="0"/></radialGradient></defs>'
    )
    upper = [207, 257, 287, 325, 385, 405, 455, 507]          # arched windows, upper floor
    for x in upper:
        body += f'<ellipse cx="{x}" cy="139" rx="7" ry="11" fill="url(#g)"/>'
    for x in [300, 355, 405]:                                   # the three portals
        body += f'<ellipse cx="{x}" cy="179" rx="15" ry="15" fill="url(#g)"/>'
    body += '<ellipse cx="355" cy="61" rx="7" ry="13" fill="url(#g)"/>'       # tower window
    for x in [12, 38, 65, 100, 128, 156]:                       # gatehouse and arcade
        body += f'<ellipse cx="{x}" cy="174" rx="6" ry="9" fill="url(#g)" opacity=".7"/>'
    return svg(569, 193, body)


def castle_snow(day: bool = False) -> str:
    """Snow lying on the roofs, same coordinate system as the castle drawing. Thin,
    slightly uneven strokes: it should read as a dusting, not as white bars. On the white
    page (day) each stroke gets a light-blue outline, or it would be invisible."""
    def lay(points: str, width: float, opacity: float = .95) -> str:
        common = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
        white = f'<path d="{points}" {common} stroke="{SNOW}" stroke-width="{width}" opacity="{1 if day else opacity}"/>'
        if not day:
            return white
        return f'<path d="{points}" {common} stroke="{LINE_DAY}" stroke-width="{width + 1.6}"/>' + white
    grow = 1.0 if day else 0.0   # a touch fuller on white
    body = (
        lay("M342,3.5 Q349,1 356,2.5 T370,3.5", 3.2 + grow)                    # tower crown
        + lay("M246,93.5 Q262,91.5 278,93 T310,92.5 T332,93.5", 2.2 + grow)    # main roof, left
        + lay("M380,93.5 Q398,91.5 416,93 T452,92.5 T496,93.5", 2.2 + grow)    # main roof, right
        + lay("M212,75 Q224,72.5 236,75", 2.4 + grow)                          # left corner tower
        + lay("M507,80 Q518,77 530,80", 2.2 + grow)                            # right turret
        + lay("M8,128.5 L38,117.5 L70,127.5", 2.2 + grow)                      # gatehouse gable
        + lay("M86,156 Q110,154.5 134,155.8 T184,156", 1.8 + grow, .85)        # arcade
    )
    return svg(569, 193, body)


def castle_ground() -> str:
    """Snow bank the castle stands in. It is tied to the castle (same scale), so the
    building can never float above the hill, whatever the window size. The drawing is 1.7
    castle widths wide: half a width of gentle slope on the left, the castle, a fifth of
    a width on the right. y=18 is the castle's bottom edge: the snow reaches a little up
    the walls."""
    width = 569 * 1.7
    body = (
        f'<path d="M0,64 C120,64 190,18 290,13 C360,6 430,9 500,7 C580,4 650,10 720,6 '
        f'C790,3 830,8 870,10 C915,13 940,40 {n(width)},64Z" fill="{SNOW}"/>'
    )
    return svg(width, 64, body)


def lumps(width: float, top: tuple[float, float], bottom: tuple[float, float], count: int,
          seed: int, seamless: bool) -> tuple[str, str]:
    """A band of snow: gently uneven on top, dripping below. Returns (fill path, lower edge)."""
    rng = random.Random(seed)
    step = width / count
    tops = [rng.uniform(*top) for _ in range(count + 1)]
    lows = [rng.uniform(*bottom) for _ in range(count + 1)]
    if seamless:
        tops[-1], lows[-1] = tops[0], lows[0]
    d = f"M0,{n(tops[0])}"
    for i in range(1, count + 1):
        d += f" Q{n((i - .5) * step)},{n(tops[i] - rng.uniform(1.5, 4))} {n(i * step)},{n(tops[i])}"
    edge = f"M{n(width)},{n(lows[-1])}"
    for i in range(count - 1, -1, -1):
        edge += f" Q{n((i + .5) * step)},{n(lows[i] + rng.uniform(4, 9))} {n(i * step)},{n(lows[i])}"
    return d + " L" + edge[1:] + "Z", edge


def snowcap() -> str:
    """Snow on top of the login card; stretched to the card width."""
    fill, edge = lumps(980, (7, 15), (24, 31), 9, 7, seamless=False)
    body = (f'<path d="{fill}" fill="{SNOW}"/>'
            f'<path d="{edge}" fill="none" stroke="{SNOW_SHADE}" stroke-width="1.6"/>')
    return svg(980, 40, body, 'preserveAspectRatio="none"')


def drift() -> str:
    """Repeating snow bank that lies on the top edge of the grey footer."""
    rng = random.Random(24)
    count, width = 8, 640
    step = width / count
    lows = [rng.uniform(7, 15) for _ in range(count)]
    lows.append(lows[0])
    d = f"M0,0 H{width} V{n(lows[-1])}"
    for i in range(count - 1, -1, -1):
        d += f" Q{n((i + .5) * step)},{n(lows[i] + rng.uniform(3, 7))} {n(i * step)},{n(lows[i])}"
    return svg(width, 24, f'<path d="{d}Z" fill="{SNOW}"/>')


def lights() -> str:
    """Repeating string of lights under the breadcrumb: gold, LUH green, light blue."""
    bulbs = [(24, 5.4, GOLD), (72, 7.2, LUH_GREEN), (120, 5.4, "#7fb2e0")]
    body = f'<path d="M0,1.5 Q72,11 144,1.5" fill="none" stroke="{DARK_BLUE}" stroke-width=".8" opacity=".7"/>'
    for x, y, colour in bulbs:
        body += f'<circle cx="{x}" cy="{y + 3.4}" r="5.2" fill="{colour}" opacity=".22"/>'
        body += f'<rect x="{x - 1}" y="{y - 1}" width="2" height="2" fill="{DARK_BLUE}"/>'
        body += f'<ellipse cx="{x}" cy="{y + 3.4}" rx="2.2" ry="3" fill="{colour}"/>'
    return svg(144, 16, body)


def logo_cap() -> str:
    """Snow cap for the 40px header logo."""
    body = (
        f'<path d="M-1,9 Q1,2 9,2.5 Q14,-1 21,1.5 Q28,-.5 33,3 Q41,3 41,9 Q40,13 36.5,12 '
        f'Q34,9.5 31,12 Q29,16.5 26.5,12 Q22,9.5 18.5,12.5 Q15.5,15 13,11.5 Q9,9.5 6,12.5 '
        f'Q2,14.5 -1,9Z" fill="{SNOW}" stroke="{SNOW_SHADE}" stroke-width=".8"/>'
    )
    return svg(40, 17, body, 'overflow="visible"')


XMAS_RED = "#c23b2e"
XMAS_GREEN = "#2f7d4f"
XMAS_GREEN_DARK = "#225f3b"


def placed(body: str, x: float, y: float, rot: float = 0, scale: float = 1) -> str:
    """Put a drawing made around its own origin at (x, y), turned and scaled."""
    return f'<g transform="translate({n(x)} {n(y)}) rotate({n(rot)}) scale({n(scale)})">{body}</g>'


def wreath(r: float) -> str:
    """Fir wreath seen from the front: green ring, berries, a red bow on top."""
    body = f'<circle r="{n(r)}" fill="none" stroke="{XMAS_GREEN_DARK}" stroke-width="{n(r * .46)}"/>'
    body += (f'<circle r="{n(r)}" fill="none" stroke="{XMAS_GREEN}" stroke-width="{n(r * .3)}" '
             f'stroke-dasharray="{n(r * .34)} {n(r * .2)}"/>')
    for bx, by in [(-.72, .68), (.95, .28), (-.98, -.22), (.5, .86)]:
        body += f'<circle cx="{n(bx * r)}" cy="{n(by * r)}" r="{n(r * .13)}" fill="{XMAS_RED}"/>'
    b = r * .5
    body += (f'<path d="M0,{n(-r)} C{n(-b * 1.7)},{n(-r - b * 1.2)} {n(-b * 1.9)},{n(-r + b * .5)} 0,{n(-r)} '
             f'C{n(b * 1.7)},{n(-r - b * 1.2)} {n(b * 1.9)},{n(-r + b * .5)} 0,{n(-r)}Z" fill="{XMAS_RED}"/>')
    body += (f'<path d="M0,{n(-r)} L{n(-b * .7)},{n(-r + b * 1.5)} M0,{n(-r)} L{n(b * .7)},{n(-r + b * 1.5)}" '
             f'stroke="{XMAS_RED}" stroke-width="{n(r * .16)}" stroke-linecap="round"/>')
    body += f'<circle cy="{n(-r)}" r="{n(r * .15)}" fill="#9c2a20"/>'
    return body


def stocking(colour: str, stripe: str) -> str:
    """Christmas stocking, about 20 wide and 30 high around its middle."""
    body = (f'<path d="M-6,-10 H3 V2 Q3,4 5,5 L9,7 Q12,9 10,12 Q9,13.5 6,13 L-3,12 Q-7,11 -6,6Z" '
            f'fill="{colour}"/>')
    body += f'<path d="M-6,-5.5 H3 M-6,-2 H3" stroke="{stripe}" stroke-width="1.4"/>'
    body += f'<path d="M6.6,13 Q9.4,13.4 10.2,11.6 Q11.4,9.6 9.6,7.6 Q8.6,10.6 6.6,13Z" fill="{stripe}"/>'
    body += f'<rect x="-7.5" y="-15" width="12" height="6" rx="1.6" fill="{SNOW}"/>'
    body += f'<path d="M2.5,-15 q3,-3.4 4.4,0" fill="none" stroke="{colour}" stroke-width="1.1"/>'
    return body


def candy_cane() -> str:
    cane = "M-4,13 V-6 Q-4,-12 1,-12 Q6,-12 6,-6"
    return (f'<path d="{cane}" fill="none" stroke="{SNOW}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<path d="{cane}" fill="none" stroke="{XMAS_RED}" stroke-width="4.2" '
            f'stroke-dasharray="3 3.4" stroke-dashoffset="1"/>')


def bauble(r: float, colour: str) -> str:
    """Tree bauble with its little cap, hanger loop and a highlight."""
    return (f'<circle cy="{n(-r - 3.4)}" r="1.5" fill="none" stroke="#b8862b" stroke-width=".8"/>'
            f'<rect x="-2" y="{n(-r - 2.4)}" width="4" height="3" rx=".7" fill="#b8862b"/>'
            f'<circle r="{n(r)}" fill="{colour}"/>'
            f'<path d="M{n(-r * .86)},{n(r * .3)} A{n(r)},{n(r)} 0 0 0 {n(r * .86)},{n(r * .3)} '
            f'A{n(r * 1.5)},{n(r * 1.5)} 0 0 1 {n(-r * .86)},{n(r * .3)}Z" fill="#000000" opacity=".1"/>'
            f'<circle cx="{n(-r * .34)}" cy="{n(-r * .36)}" r="{n(r * .24)}" fill="{SNOW}" opacity=".7"/>')


def footer_item(name: str) -> str:
    """One small decoration for the footer inside ILIAS, drawn around the middle of a
    36x40 box. The stylesheet places five different ones, each exactly once."""
    body = {
        "wreath": lambda: placed(wreath(12), 0, 3),
        "stocking": lambda: placed(stocking(XMAS_RED, SNOW), -1, 2, rot=-12),
        "cane": lambda: placed(candy_cane(), -1, 0, rot=24),
        "bauble": lambda: placed(bauble(8, GOLD), 0, 3),
        "stocking-green": lambda: placed(stocking(XMAS_GREEN, SNOW), -1, 2, rot=13),
    }[name]()
    return svg(36, 40, body).replace('viewBox="0 0 36 40"', 'viewBox="-18 -20 36 40"')


FOOTER_ITEMS = ("wreath", "stocking", "cane", "bauble", "stocking-green")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "firs-night.svg": firs(night=True),
        "firs-day.svg": firs(night=False),
        "hill-back.svg": hill(front=False),
        "hill-front.svg": hill(front=True),
        "moon.svg": moon(),
        "stars.svg": stars(),
        "castle-glow.svg": castle_glow(),
        "castle-snow.svg": castle_snow(),
        "castle-glow-day.svg": castle_glow(day=True),
        "castle-snow-day.svg": castle_snow(day=True),
        "castle-ground.svg": castle_ground(),
        "snowcap.svg": snowcap(),
        "drift.svg": drift(),
        "lights.svg": lights(),
        "logo-cap.svg": logo_cap(),
        **{f"footer-{name}.svg": footer_item(name) for name in FOOTER_ITEMS},
    }
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"{name:18} {len(content):6} bytes")
    print("\nNight version of the castle line drawing (needs ImageMagick):")
    print("  convert LUH-Style/images/Strichzeichung_Welfenschloss_inverted.png \\")
    print("    -channel RGB -fill '#eaf3fb' -colorize 100 +channel \\")
    print("    -filter Lanczos -resize 200% -channel A -evaluate multiply 1.5 +channel \\")
    print("    -strip LUH-Style/images/xmas/welfenschloss-night.png")


if __name__ == "__main__":
    main()
