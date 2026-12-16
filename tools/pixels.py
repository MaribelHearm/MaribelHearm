from datetime import date, timedelta
from html.parser import HTMLParser
from math import cos, sin, tau
from random import Random
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        row = dict(attrs)
        if "data-date" in row and "data-level" in row:
            when, level = date.fromisoformat(row["data-date"]), int(row["data-level"])
            if level not in range(5):
                raise ValueError("Unknown contribution level")
            self.days[when] = level


def contributions():
    url = "https://github.com/users/MaribelHearm/contributions"
    with urlopen(Request(url, headers={"User-Agent": "NekoMint-profile"}), timeout=25) as res:
        calendar = Calendar()
        calendar.feed(res.read().decode())
    if not 365 <= len(calendar.days) <= 371:
        raise ValueError("Incomplete calendar")
    last = max(calendar.days)
    start = last - timedelta(days=364 + (last.weekday() + 1) % 7)
    return [calendar.days.get(start + timedelta(days=i)) for i in range(53 * 7)]


def sprite(t):
    img = Image.new("RGBA", (54, 25))
    d = ImageDraw.Draw(img)
    ink, fur, light, shade, rose = "#362d50", "#b6abec", "#eee5ff", "#8373b9", "#fca4bd"

    def rect(x, y, w, h, c):
        d.rectangle((x, y, x + w - 1, y + h - 1), c)

    rect(4, 22, 41, 1, shade)
    rect(8, 23, 33, 1, ink)
    tail = [
        (34, 19),
        (42, 19),
        (45, 16),
        (46, 12 + round(3 * sin(tau * t))),
        (49, 11 + round(3 * sin(tau * t))),
    ]
    for width, c in [(5, ink), (3, shade)]:
        d.line(tail, c, width, joint="curve")
    rect(*tail[-1], 2, 2, light)
    dy = round(0.7 * sin(t * tau * 2))
    for i, c in enumerate([ink, fur]):
        d.rounded_rectangle((16 + i, 9 + dy + i, 40 - i, 21 - i), 5, fill=c)
    rect(25, 10 + dy, 10, 1, light)
    rect(29, 11 + dy, 2, 3, shade)
    rect(33, 11 + dy, 2, 2, shade)
    rect(25, 18, 14, 3, shade)
    rect(26, 20, 9, 1, light)
    y = 6 if 0.55 < t < 0.81 else 8
    for x, side in [(8, 1), (23, -1)]:
        d.polygon([(x, y + 7), (x, y - 3), (x + side * 8, y + 3)], fill=fur, outline=ink)
        d.polygon([(x + side * 2, y + 3), (x + side * 2, y), (x + side * 5, y + 3)], fill=rose)
    d.rounded_rectangle((7, y + 1, 24, y + 12), 4, fill=fur, outline=ink)
    rect(9, y + 1, 3, 2, fur)
    rect(20, y + 1, 3, 2, fur)
    rect(12, y + 2, 7, 1, light)
    rect(10, y + 9, 12, 3, light)
    rect(9, y + 8, 2, 1, rose)
    rect(21, y + 8, 2, 1, rose)
    for x in [11, 18]:
        if 0.73 < t < 0.81:
            rect(x, y + 5, 2, 3, ink)
            rect(x, y + 5, 1, 1, light)
        else:
            rect(x, y + 7, 3, 1, ink)
    if 0.56 < t < 0.71:
        d.ellipse((14, y + 8, 17, y + 11), fill=ink)
        rect(15, y + 10, 2, 1, rose)
    else:
        rect(15, y + 8, 2, 1, ink)
    for x in (7, 17):
        d.rounded_rectangle((x, 18, x + 7, 21), 1, fill=light, outline=ink)
    if t < 0.48:
        x, y = 29 + int(t * 8), 6 - int(t * 11)
        d.line([(x, y), (x + 3, y), (x, y + 3), (x + 3, y + 3)], shade)
    return img.resize((216, 100), Image.Resampling.NEAREST)


def factory(days, t):
    rng = Random(738)
    im = Image.new("RGB", (384, 144))
    d = ImageDraw.Draw(im)
    ink, coal, metal, rim, copper, fire = (
        "#19152e",
        "#292340",
        "#493c61",
        "#89729a",
        "#b46958",
        "#ffc474",
    )

    def box(x, y, w, h, c):
        d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)

    def disc(x, y, r, c):
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)

    for y in range(70):
        f = (y // 3 * 3) / 68
        box(0, y, 384, 1, tuple(int(a + (b - a) * f) for a, b in zip((39, 32, 87), (255, 151, 111))))
    for _ in range(55):
        x, y = rng.randrange(384), rng.randrange(36)
        box(x, y, 1, 1, "#ffddd2" if sin(x + tau * t) > 0.35 else "#907aaa")
    for radius, c in [(27, "#b7698c"), (23, "#d97a89"), (18, "#ffad81"), (15, "#ffeca0")]:
        disc(248, 37, radius, c)
    for _ in range(22):
        box(rng.randrange(378), rng.randrange(22, 44), rng.randrange(9, 45), 1, "#d283a0")
    for i, color in enumerate(["#865785", "#5e477e", "#443664"]):
        for x in range(0, 384, 4):
            y = int(42 + i * 8 + sin(x / 22 + i) * 6 + sin(x / 9) * 3) + rng.randrange(3)
            box(x, y, 4, 74 - y, color)
    for x, y in [(69, 30), (98, 37), (289, 28)]:
        d.line((x, y, x, 63), coal, 2)
        for k in range(3):
            a = t * tau + k * tau / 3
            d.polygon(
                [
                    (x, y),
                    (x + int(16 * cos(a)), y + int(16 * sin(a))),
                    (x + int(6 * cos(a) + 2 * sin(a)), y + int(6 * sin(a) - 2 * cos(a))),
                ],
                metal,
            )
        disc(x, y, 1, fire)
    for x in range(0, 384, 9):
        y = rng.randrange(49, 64)
        box(x, y, 9, 20, coal)
        box(x, y, 8, 1, rim)
        for j in range(rng.randrange(4)):
            box(x + 2 * j, y + 2, 1, 2, fire)
    for x, y, w in [(40, 27, 8), (53, 35, 6), (137, 24, 10), (154, 19, 9), (317, 25, 10), (335, 38, 7)]:
        for i in range(6):
            n = (i + t) / 6
            disc(
                x + w // 2 + round(19 * n * n),
                y - 3 - round(n * 21),
                int(2 + n * 4),
                ["#df9fa0", "#b5819e", "#886792", "#705887"][int(n * 4)],
            )
        box(x, y, w, 66 - y, ink)
        box(x + 2, y, w - 3, 66 - y, metal)
        box(x + w - 2, y, 1, 66 - y, copper)
        for j in range(3):
            box(x + 1, y + 3 + j * 7, w - 2, 2, copper)
            box(x + w - 3, y + 3 + j * 7, 2, 2, fire)
        box(x - 1, y - 1, w + 2, 3, ink)
        box(x, y - 1, w, 1, rim)
    for x, y, w in [
        (12, 45, 26),
        (121, 48, 49),
        (180, 52, 24),
        (209, 55, 51),
        (302, 42, 35),
        (337, 50, 32),
    ]:
        box(x, y, w, 68 - y, ink)
        box(x + 1, y + 2, w - 2, 66 - y, metal)
        box(x, y, w, 1, copper)
        for k in range(x + 3, x + w - 2, 5):
            box(k, y + 4, 3, 4, rng.choice((fire, ink, copper)))
    for x in (8, 108, 208, 308):
        for k in range(101):
            box(x + k, 36 + round(k * (100 - k) / 245), 1, 1, ink)
        box(x - 1, 33, 2, 32, ink)
        box(x - 5, 35, 10, 2, ink)
    for x in (11, 353):
        box(x, 56, 20, 63, ink)
        box(x + 2, 58, 16, 60, metal)
        box(x + 4, 59, 3, 59, rim)
        for y in range(62, 116, 13):
            box(x, y, 20, 3, coal)
            box(x, y, 20, 1, copper)
        box(x + 2, 52, 16, 3, ink)
        box(x + 4, 53, 12, 1, fire)
        box(x + 9, 43, 2, 9, ink)
        box(x + 9, 42, 2, 2, "#ff566e" if t < 0.5 else "#9f3e62")
    box(0, 65, 384, 79, ink)
    for y in [62, 64, 67, 113, 115, 117]:
        box(26, y, 332, 1, metal if y % 2 else copper)
    for x in (1, 25, 350, 374):
        box(x, 66, 8, 51, metal)
        box(x + 1, 66, 1, 51, rim)
        for y in range(67, 116, 7):
            box(x - 1, y, 10, 2, coal)
    # One column per week, Sunday at the top, matching GitHub's calendar.
    for i, value in enumerate(days):
        if value is None:
            continue
        x, y = 34 + i // 7 * 6, 70 + i % 7 * 6
        box(x, y, 4, 4, ["#373151", "#84537e", "#dd7265", "#ffae53", "#ffef95"][value])
        box(x, y, 4, 1, ["#494166", "#a06f9d", "#f3a576", "#ffd184", "#fffec8"][value])
    for x in range(0, 384, 9):
        box(x, 132, 5, 3, metal)
    box(0, 132, 384, 1, rim)
    box(0, 135, 384, 1, copper)
    for x0 in (int(t * 384), int(t * 384) - 384):
        for j in range(4):
            x = x0 + j * 26
            box(x, 124, 24, 6, metal)
            box(x, 124, 24, 1, copper)
            box(x + 1, 126, 22, 1, rim)
            if j == 3:
                box(x + 2, 118, 10, 10, coal)
                box(x + 4, 119, 6, 5, fire)
                box(x + 1, 117, 12, 2, metal)
                box(x + 16, 119, 4, 5, copper)
                box(x + 22, 126, 2, 2, "#fff7b0")
            else:
                for k in range(3):
                    box(x + 3 + k * 6, 121 - rng.randrange(3), 6, 4, coal)
            for k in (4, 18):
                disc(x + k, 130, 2, ink)
                disc(x + k, 130, 1, rim)
    for _ in range(85):
        box(rng.randrange(384), rng.randrange(137, 144), rng.randrange(2, 9), 2, coal)
    return im.resize((1152, 432), Image.Resampling.NEAREST)


def generate(folder, days):
    for name, draw, count, duration in [
        ("cat", sprite, 42, 150),
        ("factory", lambda t: factory(days, t), 64, 135),
    ]:
        frames = [draw(i / count) for i in range(count)]
        frames[0].save(folder / (name + ".png"), optimize=True)
        frames[0].save(
            folder / (name + ".webp"),
            save_all=True,
            append_images=frames[1:],
            duration=duration,
            loop=0,
            lossless=True,
            method=4,
        )
