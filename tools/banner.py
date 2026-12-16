from datetime import date
from math import cos, pi, sin
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "art"
SIZE = (1200, 538)
PAIRS = [("sunset", "city"), ("sky", "sakura"), ("sea", "moon"), ("canal", "piano"), ("cloud", "cabin")]
LEFT = {"sunset", "sea", "canal"}
WATER = {
    "sunset": (1045, 355, 75),
    "sky": (817, 393, 104),
    "sea": (393, 422, 116),
    "canal": (930, 444, 178),
}


def pair(day):
    # Shuffle in blocks so every photograph appears, without repeats at the boundary.
    block, slot = divmod((day - date(2026, 12, 17)).days, len(PAIRS))

    def order(n):
        return Random(n).sample(PAIRS, len(PAIRS)) if n else PAIRS.copy()

    scenes = order(block)
    if scenes[0] == order(block - 1)[-1]:
        scenes[0], scenes[1] = scenes[1], scenes[0]
    return scenes[slot]


def signature(atlas, step):
    x, y = 320 * (step % 4), 88 * (step // 4)
    mask = atlas.crop((x, y, x + 320, y + 88))
    layer = Image.new("RGBA", (344, 112))
    layer.paste((13, 10, 38, 220), (12, 14, 332, 102), mask)
    layer = layer.filter(ImageFilter.GaussianBlur(3))
    layer.paste((255, 248, 240, 255), (12, 12, 332, 100), mask)
    return layer


def effects(scene, dark, season, seconds):
    rng = Random(scene)
    w, h = SIZE
    layer = Image.new("RGBA", SIZE)
    pen = ImageDraw.Draw(layer)
    for _ in range(46):
        z, phase, x0, y0 = rng.uniform(0.3, 1), rng.uniform(0, 6.28), rng.randrange(w), rng.randrange(h)
        angle = phase + seconds * (1 + z)
        x = round((x0 + seconds * 9 * z + 13 * sin(angle)) % w)
        y = round((y0 + seconds * 31 * z) % h)
        if season == "summer":
            y = round(y0 + 9 * sin(angle / 2))
        if 290 < x < 775 and y < 400 and scene != "sea":
            continue
        if scene == "sea" and 455 < x < 1010 and y < 478:
            continue
        if y > 368 and (x < 412 if scene in LEFT else x > 790):
            continue
        a = round(65 + 155 * z)
        r = round(1 + 2 * z)
        if season == "winter":
            pen.ellipse((x - r, y - r, x + r, y + r), (236, 244, 255, a))
        elif season == "summer":
            glow = int(a * (0.55 + 0.43 * sin(angle)))
            pen.ellipse((x - r * 3, y - r * 3, x + r * 3, y + r * 3), (202, 255, 167, glow // 6))
            pen.ellipse((x - r, y - r, x + r, y + r), (255, 252, 169, glow))
        else:
            shape = [(0, -7), (3, -3), (3, 2), (0, 7), (-3, 2), (-3, -3)]
            if season == "autumn":
                shape = [
                    (0, -9),
                    (3, -3),
                    (7, -5),
                    (5, 0),
                    (8, 1),
                    (1, 5),
                    (0, 9),
                    (-1, 5),
                    (-8, 1),
                    (-5, 0),
                    (-7, -5),
                    (-3, -3),
                ]
            color = (255, 190, 209, a) if season == "spring" else (255, 155, 75, a)
            pen.polygon(
                [
                    (
                        x + z * (u * cos(angle) - v * sin(angle)),
                        y + z * (u * sin(angle) + v * cos(angle)),
                    )
                    for u, v in shape
                ],
                color,
            )
    if scene in WATER:
        cx, cy, spread = WATER[scene]
        for _ in range(45):
            y = cy + rng.randrange(68)
            wave = seconds * rng.uniform(1, 3) + rng.random() * pi * 2
            x = cx + rng.randrange(-spread, spread) + 5 * sin(wave)
            pen.line((x, y, x + rng.randrange(4, 29), y), (255, 233, 212, int(62 + 58 * cos(wave))), 2)
    if dark:
        for _ in range(21):
            x, y = rng.randrange(802, 1184), rng.randrange(17, 183)
            a = int(118 + 110 * cos(seconds * 1.9 + rng.random() * 6.28))
            pen.line((x - 2, y, x + 2, y), (236, 241, 255, a))
            pen.line((x, y - 3, x, y + 3), (255, 255, 255, a))
        if 0.1 < (t := seconds - 3.1) < 1.1:
            for k in range(85):
                x, y = 1140 - t * 243 + k, 32 + t * 96 - k * 0.395
                pen.line(
                    (x, y, x + 1, y - 0.395),
                    (239, 245, 255, int(250 * (1 - k / 85) * sin(pi * (t - 0.1)))),
                    2,
                )
    return layer.filter(ImageFilter.GaussianBlur(0.65))


def render(scene, dark, season, output):
    base = (
        Image.open(ART / ("dark" if dark else "light") / (scene + ".webp"))
        .convert("RGBA")
        .resize(SIZE, Image.Resampling.LANCZOS)
    )
    alpha = Image.new("L", (SIZE[0] * 3, SIZE[1] * 3))
    ImageDraw.Draw(alpha).rounded_rectangle((0, 0, alpha.width - 1, alpha.height - 1), 45, fill=255)
    corners = alpha.resize(SIZE, Image.Resampling.LANCZOS)
    with Image.open(ART / "signature.png") as atlas:
        strokes = [signature(atlas, i) for i in range(48)]
    pos = (43 if scene in LEFT else 814, 381)
    frames = []
    # Hold the completed signature instead of replaying it on a loop.
    ticks = list(range(0, 1920, 40)) + list(range(1920, 8020, 100))
    for i, ms in enumerate(ticks):
        if i >= 48 or i % 3 == 0:
            layer = effects(scene, dark, season, ms / 1000)
        frame = Image.alpha_composite(base, layer)
        frame.alpha_composite(strokes[min(47, i)], pos)
        frame.putalpha(corners)
        frames.append(frame)
    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=[40] * 48 + [100] * (len(ticks) - 48),
        loop=1,
        quality=85,
        method=3,
        allow_mixed=True,
        minimize_size=True,
    )
    frames[-1].save(output.with_suffix(".still.webp"), quality=91, method=5)


def generate(day, directory):
    season = ("winter", "spring", "summer", "autumn")[day.month % 12 // 3]
    for theme, scene in zip(("light", "dark"), pair(day)):
        render(scene, theme == "dark", season, directory / f"hero-{theme}.webp")
