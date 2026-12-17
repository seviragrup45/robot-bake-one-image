#!/usr/bin/env python3
"""One Image: a tiny faceless kitchen robot proudly holding a giant lopsided loaf.

Deterministic, no network. Renders entry.png (1024x1024) with PIL only,
supersampled 4x for clean edges.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 4                      # supersample factor
W = H = 1024


def X(v):
    return v * S


def box(x0, y0, x1, y1):
    return [X(x0), X(y0), X(x1), X(y1)]


def pts(seq):
    return [(X(x), X(y)) for x, y in seq]


# palette
INK = (38, 32, 40)
TEAL_D = (10, 52, 66)
TEAL_L = (24, 105, 118)
CREAM = (255, 244, 214)
METAL = (232, 238, 240)
METAL_D = (168, 186, 194)
SCREEN = (24, 44, 58)
RED = (214, 64, 52)
ORANGE = (244, 138, 44)
CRUST = (196, 116, 44)
CRUST_D = (146, 76, 28)
CRUST_L = (238, 178, 92)
DOUGH = (250, 226, 178)
FLOUR = (255, 252, 244)
WOOD = (122, 74, 40)
WOOD_D = (94, 54, 28)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, X(size))
    try:
        return ImageFont.load_default(size=X(size))
    except TypeError:
        return ImageFont.load_default()


def background(img):
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(H):
        d.line([(0, X(y)), (X(W), X(y))], fill=lerp(TEAL_D, TEAL_L, y / H) + (255,), width=S)
    # warm arch glow behind the robot
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(112, 40, 912, 900), fill=(255, 214, 140, 120))
    glow = glow.filter(ImageFilter.GaussianBlur(X(60)))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img, "RGBA")
    # wall tiles, very faint
    for gx in range(0, W + 1, 170):
        d.line([(X(gx), 0), (X(gx), X(820))], fill=(38, 118, 128, 255), width=X(3))
    for gy in range(0, 821, 170):
        d.line([(0, X(gy)), (X(W), X(gy))], fill=(38, 118, 128, 255), width=X(3))
    # counter / floor
    d.rectangle(box(0, 818, W, H), fill=WOOD + (255,))
    d.rectangle(box(0, 818, W, 838), fill=WOOD_D + (255,))
    for gx in range(64, W, 170):
        d.line([(X(gx), X(838)), (X(gx - 40), X(H))], fill=WOOD_D + (160,), width=X(5))
    # soft shadow under robot
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse(box(300, 838, 740, 892), fill=(0, 0, 0, 110))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(X(14))))


def flour_blob(d, cx, cy, r, rng, alpha=235):
    for _ in range(7):
        a = rng.uniform(0, math.tau)
        rr = rng.uniform(0, r * 0.55)
        br = r * rng.uniform(0.35, 0.7)
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.7
        d.ellipse(box(x - br, y - br * 0.72, x + br, y + br * 0.72),
                  fill=FLOUR + (alpha,))


def loaf_layer():
    """Giant lopsided sourdough on a tray, drawn flat then tilted as one group."""
    lw, lh = 880, 520
    layer = Image.new("RGBA", (X(lw), X(lh)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    rng = random.Random(7)
    # tray
    d.rounded_rectangle(box(40, 408, 840, 452), radius=X(22),
                        fill=(196, 208, 214, 255), outline=INK + (255,), width=X(7))
    d.rounded_rectangle(box(40, 408, 840, 428), radius=X(10), fill=(228, 238, 242, 255))
    # loaf body: huge bulge left, tapered drooping tail right (lopsided!)
    body = [(70, 410), (60, 300), (110, 190), (230, 105), (390, 70),
            (540, 95), (660, 160), (760, 250), (825, 340), (800, 415),
            (640, 432), (380, 435), (180, 428)]
    # lopsided boule: tall dome on the left, sagging slope + overflow bulge right,
    # flat base sitting on the tray
    outline = []
    for i in range(96):
        t = i / 96 * math.tau
        c, s = math.cos(t), math.sin(t)
        rx = 378 + 42 * c            # wider toward the sagging side
        ry = 196 - 58 * max(0.0, c)  # dome drops away to the right
        x = 438 + c * rx
        y = 262 + s * ry - (34 if s < 0 else 0) * max(0.0, -c)  # left dome rises
        if c > 0.72 and s > 0:       # dough overflow bulge spilling right-down
            x += 26 * s
            y += 30 * s
        if y > 424:
            y = 424 - (y - 424) * 0.18
        outline.append((x, y))
    d.polygon(pts(outline), fill=CRUST + (255,))
    d.line(pts(outline + [outline[0]]), fill=INK + (255,), width=X(8), joint="curve")
    # crust shading: dark bottom band, golden top light
    shade = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.polygon(pts(outline), fill=(0, 0, 0, 0))
    mask = Image.new("L", layer.size, 0)
    ImageDraw.Draw(mask).polygon(pts(outline), fill=255)
    grad = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(lh):
        t = y / lh
        col = CRUST_L if t < 0.42 else CRUST_D
        a = int(150 * abs(t - 0.42) / 0.58) if t >= 0.42 else int(120 * (0.42 - t) / 0.42)
        gd.line([(0, X(y)), (X(lw), X(y))], fill=col + (a,), width=S)
    grad.putalpha(Image.composite(grad.getchannel("A"), Image.new("L", layer.size, 0), mask))
    layer.alpha_composite(grad)
    d = ImageDraw.Draw(layer, "RGBA")
    d.line(pts(outline + [outline[0]]), fill=INK + (255,), width=X(8), joint="curve")
    # crust texture: toasted speckles, kept inside the loaf silhouette
    for _ in range(170):
        x = rng.uniform(110, 780)
        y = rng.uniform(110, 400)
        if ((x - 438) / 360) ** 2 + ((y - 262) / 165) ** 2 > 0.92:
            continue
        r = rng.uniform(2, 5)
        col = CRUST_D if rng.random() < 0.5 else CRUST_L
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=col + (80,))
    # scoring: one big curved ear slash with a lifted flap, two smaller leaf slashes.
    # Each slash is a tapered lens, pale dough bursting through the crust.
    def slash(cx, cy, ln, wid, ang, bend):
        top, bot = [], []
        for i in range(21):
            u = i / 20 - 0.5
            taper = math.cos(u * math.pi) ** 0.7
            px = cx + math.cos(ang) * u * ln - math.sin(ang) * bend * (0.25 - u * u)
            py = cy + math.sin(ang) * u * ln + math.cos(ang) * bend * (0.25 - u * u)
            nx, ny = -math.sin(ang), math.cos(ang)
            top.append((px + nx * wid * taper, py + ny * wid * taper))
            bot.append((px - nx * wid * taper, py - ny * wid * taper))
        d.polygon(pts(top + bot[::-1]), fill=DOUGH + (255,),
                  outline=CRUST_D + (255,), width=X(5))
        inner = [(x, y + wid * 0.35) for x, y in top]
        d.line(pts(inner), fill=(255, 243, 214, 255), width=X(7))
    # ONE big ear slash only (extra lens shapes would read as eyes on the loaf)
    slash(360, 180, 360, 36, -0.36, 64)
    # (no extra marks low on the loaf: curved lines there read as a smile)
    # flour dusting on top of the loaf (opaque, so it stays white on the crust)
    for cx, cy, r in [(180, 170, 46), (500, 120, 52), (680, 210, 36)]:
        flour_blob(d, cx, cy, r, rng, alpha=245)
    # one dough drip escaping over the tray edge
    d.polygon(pts([(742, 392), (792, 392), (782, 478), (762, 505), (748, 462)]),
              fill=DOUGH + (255,), outline=INK + (255,), width=X(6))
    return layer


def chef_hat():
    layer = Image.new("RGBA", (X(300), X(240)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    for cx, cy, r in [(85, 105, 62), (150, 72, 74), (218, 105, 62)]:
        d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=FLOUR + (255,),
                  outline=INK + (255,), width=X(7))
    d.rectangle(box(52, 118, 252, 196), fill=FLOUR + (255,))
    d.rounded_rectangle(box(44, 168, 260, 222), radius=X(16), fill=(240, 234, 222, 255),
                        outline=INK + (255,), width=X(7))
    d.line(pts([(52, 118), (252, 118)]), fill=INK + (255,), width=X(6))
    rng = random.Random(3)
    flour_blob(d, 150, 90, 40, rng, alpha=255)
    return layer


def robot(img):
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(11)
    cx = 500
    # legs: one planted, one kicked up proudly (body leans left, loaf tips right)
    d.line(pts([(cx - 52, 748), (cx - 66, 838)]), fill=METAL_D + (255,), width=X(40))
    d.line(pts([(cx - 52, 748), (cx - 66, 838)]), fill=INK + (255,), width=X(46))
    d.line(pts([(cx - 52, 748), (cx - 66, 838)]), fill=METAL + (255,), width=X(30))
    d.line(pts([(cx + 58, 748), (cx + 178, 812)]), fill=INK + (255,), width=X(46))
    d.line(pts([(cx + 58, 748), (cx + 178, 812)]), fill=METAL + (255,), width=X(30))
    # shoes
    d.rounded_rectangle(box(cx - 128, 832, cx - 8, 874), radius=X(20),
                        fill=RED + (255,), outline=INK + (255,), width=X(7))
    shoe = Image.new("RGBA", (X(170), X(80)), (0, 0, 0, 0))
    ImageDraw.Draw(shoe).rounded_rectangle(box(8, 18, 150, 62), radius=X(20),
                                           fill=RED + (255,), outline=INK + (255,), width=X(7))
    ImageDraw.Draw(shoe).rectangle(box(8, 48, 150, 62), fill=FLOUR + (255,))
    img.alpha_composite(shoe.rotate(-26, resample=Image.BICUBIC, expand=True),
                        (X(cx + 148), X(786)))
    d = ImageDraw.Draw(img, "RGBA")
    # arms reaching up to the tray (drawn before body so shoulders tuck under)
    for sx, hx, hy, ex, ey in [(cx - 128, 262, 384, 296, 536),
                               (cx + 128, 756, 452, 716, 568)]:
        d.line(pts([(sx, 636), (ex, ey), (hx, hy)]), fill=INK + (255,), width=X(52), joint="curve")
        d.line(pts([(sx, 636), (ex, ey), (hx, hy)]), fill=METAL + (255,), width=X(36), joint="curve")
        d.ellipse(box(ex - 30, ey - 30, ex + 30, ey + 30), fill=ORANGE + (255,),
                  outline=INK + (255,), width=X(6))
        # oven-mitt hands gripping the tray
        d.ellipse(box(hx - 40, hy - 34, hx + 40, hy + 40), fill=RED + (255,),
                  outline=INK + (255,), width=X(7))
        flour_blob(d, hx, hy, 26, rng)
    # body: rounded, chest out
    d.rounded_rectangle(box(cx - 150, 596, cx + 150, 786), radius=X(64),
                        fill=METAL + (255,), outline=INK + (255,), width=X(8))
    d.rounded_rectangle(box(cx - 150, 596, cx + 30, 786), radius=X(64),
                        fill=(255, 255, 255, 70))
    # apron
    d.polygon(pts([(cx - 108, 648), (cx + 108, 648), (cx + 128, 782), (cx - 128, 782)]),
              fill=FLOUR + (255,), outline=INK + (255,), width=X(7))
    d.line(pts([(cx - 108, 648), (cx + 108, 648)]), fill=RED + (255,), width=X(16))
    d.rounded_rectangle(box(cx - 52, 712, cx + 52, 766), radius=X(12),
                        outline=(196, 188, 172, 255), width=X(6))
    # indicator lights down the side of the body (body, not face)
    for i, col in enumerate([(64, 196, 120), (244, 190, 44), (214, 64, 52)]):
        y = 640 + i * 42
        d.ellipse(box(cx + 116, y - 12, cx + 140, y + 12), fill=col + (255,),
                  outline=INK + (255,), width=X(4))
    # apron straps
    d.line(pts([(cx - 96, 652), (cx - 62, 606)]), fill=(220, 212, 196, 255), width=X(14))
    d.line(pts([(cx + 96, 652), (cx + 62, 606)]), fill=(220, 212, 196, 255), width=X(14))
    # flour smears on the apron (warm grey so they show on the white cloth)
    for fx, fy, fr in [(cx - 70, 704, 40), (cx + 64, 744, 46), (cx + 4, 682, 28)]:
        for _ in range(7):
            a = rng.uniform(0, math.tau)
            rr = rng.uniform(0, fr * 0.55)
            br = fr * rng.uniform(0.35, 0.7)
            x, y = fx + math.cos(a) * rr, fy + math.sin(a) * rr * 0.7
            d.ellipse(box(x - br, y - br * 0.72, x + br, y + br * 0.72),
                      fill=(232, 222, 204, 190))
    # neckerchief
    d.polygon(pts([(cx - 74, 592), (cx + 74, 592), (cx, 664)]),
              fill=RED + (255,), outline=INK + (255,), width=X(7))
    d.ellipse(box(cx - 20, 584, cx + 20, 624), fill=(178, 44, 36, 255),
              outline=INK + (255,), width=X(6))
    # head: blank screen, absolutely no face
    d.rounded_rectangle(box(cx - 138, 402, cx + 138, 606), radius=X(58),
                        fill=METAL + (255,), outline=INK + (255,), width=X(8))
    d.rounded_rectangle(box(cx - 112, 428, cx + 112, 580), radius=X(42),
                        fill=SCREEN + (255,), outline=INK + (255,), width=X(6))
    # screen sheen + flour smears on the blank screen
    d.polygon(pts([(cx - 96, 568), (cx - 52, 440), (cx - 18, 440), (cx - 64, 568)]),
              fill=(120, 180, 200, 46))
    flour_blob(d, cx - 66, 540, 40, rng, alpha=225)
    flour_blob(d, cx + 78, 462, 30, rng, alpha=200)
    # no side dials: anything at the sides of the head could read as ears
    # antenna with a flour-dusted ball, beside the head below the tray
    d.line(pts([(cx + 132, 486), (cx + 206, 500)]), fill=INK + (255,), width=X(13))
    d.ellipse(box(cx + 196, 476, cx + 248, 528), fill=ORANGE + (255,),
              outline=INK + (255,), width=X(7))
    flour_blob(d, cx + 222, 490, 18, rng)
    # small chef hat, askew on the top-left corner of the head
    hat = chef_hat()
    hat = hat.resize((X(190), X(152)), Image.LANCZOS)
    hat = hat.rotate(26, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(hat, (X(cx - 272), X(306)))
    d = ImageDraw.Draw(img, "RGBA")
    flour_blob(d, cx - 120, 430, 34, rng)


def flour_burst(img):
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(23)
    # puffs around the loaf and tray
    for cx, cy, r in [(150, 300, 54), (872, 250, 60), (820, 420, 44),
                      (196, 470, 40), (640, 96, 42), (330, 110, 38)]:
        flour_blob(d, cx, cy, r, rng, alpha=215)
    # flying specks, clustered near the tray burst
    for _ in range(80):
        x = rng.gauss(512, 330)
        y = rng.gauss(330, 190)
        r = rng.uniform(2.5, 7)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=FLOUR + (rng.randint(120, 235),))
    # spilled flour on the counter, clear of the shoes
    for cx, cy, r in [(215, 852, 52), (835, 848, 58), (330, 884, 40)]:
        flour_blob(d, cx, cy, r, rng, alpha=190)


def caption(img):
    d = ImageDraw.Draw(img, "RGBA")
    text = "NAILED IT."
    f = font(118)
    tw = d.textlength(text, font=f)
    x = (X(W) - tw) / 2
    y = X(884)
    d.text((x + X(6), y + X(7)), text, font=f, fill=(0, 0, 0, 150))
    d.text((x, y), text, font=f, fill=CREAM + (255,),
           stroke_width=X(10), stroke_fill=INK + (255,))
    # orange period, painted over
    dot_w = d.textlength(".", font=f)
    d.text((x + tw - dot_w, y), ".", font=f, fill=ORANGE + (255,),
           stroke_width=X(10), stroke_fill=INK + (255,))


def render():
    img = Image.new("RGBA", (X(W), X(H)), TEAL_D + (255,))
    background(img)
    robot(img)
    loaf = loaf_layer()
    loaf = loaf.resize((X(812), X(480)), Image.LANCZOS)
    loaf = loaf.rotate(-12, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(loaf, (X(92), X(-104)))
    # oven mitts gripping the tray edge, in front of it
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(31)
    for hx, hy in [(262, 384), (756, 452)]:
        d.ellipse(box(hx - 42, hy - 36, hx + 42, hy + 42), fill=RED + (255,),
                  outline=INK + (255,), width=X(7))
        d.arc(box(hx - 30, hy - 26, hx + 30, hy + 34), start=200, end=340,
              fill=(178, 44, 36, 255), width=X(8))
        flour_blob(d, hx, hy - 6, 24, rng)
    flour_burst(img)
    caption(img)
    return img.convert("RGB").resize((W, H), Image.LANCZOS)


def main():
    img = render()
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    img.save(out, "PNG", optimize=True)


if __name__ == "__main__":
    main()
