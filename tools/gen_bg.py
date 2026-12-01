"""
《雨夜便利店》样板背景生成器 · v3.1

美术语言：剪影海报
  低饱和夜色 + 大块平涂 + 强明暗分离 + 少量受控光晕 + 颗粒暗角。
  人物一律做成剪影，靠"光在谁后面"讲故事，不靠细节。

输出：vn-demo/game/images/bg/*.png  (1920x1080)
"""

import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1920, 1080
S = 2
w, h = W * S, H * S

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "game", "images", "bg"))


# --------------------------------------------------------------------------- #
# 工具
# --------------------------------------------------------------------------- #

def vgrad(size, stops):
    ww, hh = size
    g = np.zeros((hh, 3), np.float32)
    xs = np.linspace(0.0, 1.0, hh)
    for i in range(len(stops) - 1):
        p0, c0 = stops[i]
        p1, c1 = stops[i + 1]
        m = (xs >= p0) & (xs <= p1)
        t = (xs[m] - p0) / max(p1 - p0, 1e-6)
        g[m] = (np.array(c0, np.float32)[None, :] * (1 - t[:, None])
                + np.array(c1, np.float32)[None, :] * t[:, None])
    return Image.fromarray(
        np.clip(np.repeat(g[:, None, :], ww, axis=1), 0, 255).astype(np.uint8), "RGB")


def grain(img, amount=6.0, seed=0):
    rng = np.random.default_rng(seed)
    a = np.asarray(img, np.float32)
    n = rng.normal(0, amount, a.shape[:2])[:, :, None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


def vignette(img, strength=0.5, power=1.9):
    ww, hh = img.size
    yy, xx = np.ogrid[:hh, :ww]
    cx, cy = ww / 2.0, hh / 2.0
    r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2) / math.sqrt(2)
    m = np.clip(1.0 - strength * (r ** power), 0.0, 1.0)
    a = np.asarray(img, np.float32) * m[:, :, None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def screen(base, layer, gain=1.0):
    b = np.asarray(base.convert("RGB"), np.float32)
    l = np.asarray(layer.convert("RGB"), np.float32) * gain
    out = 255.0 - (255.0 - b) * (255.0 - l) / 255.0
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def haze(size, draw_fn, blur, alpha=255):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    if alpha != 255:
        a = np.asarray(layer, np.float32)
        a[:, :, 3] *= alpha / 255.0
        layer = Image.fromarray(a.astype(np.uint8))
    return layer


def posterize(img, levels=24):
    a = np.asarray(img, np.float32) / 255.0
    return Image.fromarray((np.clip(np.round(a * levels) / levels, 0, 1) * 255).astype(np.uint8))


def rain(img, count=2000, angle=-14.0, color=(186, 206, 232), max_alpha=64, seed=3):
    rng = random.Random(seed)
    ww, hh = img.size
    layer = Image.new("RGBA", (ww, hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    slope = math.tan(math.radians(angle))
    for _ in range(count):
        x = rng.uniform(-0.15 * ww, 1.15 * ww)
        y = rng.uniform(-0.15 * hh, 1.05 * hh)
        ln = rng.uniform(0.012, 0.070) * hh
        d.line([(x, y), (x + slope * ln, y + ln)],
               fill=color + (int(rng.uniform(0.1, 1.0) * max_alpha),),
               width=rng.choice([1, 1, 1, 2]))
    return Image.alpha_composite(img.convert("RGBA"),
                                 layer.filter(ImageFilter.GaussianBlur(0.9))).convert("RGB")


def flat_layer(size, rects):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x0, y0, x1, y1, c in rects:
        d.rectangle([x0, y0, x1, y1], fill=c)
    return layer


# --------------------------------------------------------------------------- #
# 剪影：全身（远景）/ 半身（柜台后）
# --------------------------------------------------------------------------- #

def silhouette_person(d, cx, y_base, hgt, color, umbrella=False,
                      ponytail=False, coat=0.30, rim=None, rim_side=1):
    head_h = hgt / 7.2
    head_r = head_h * 0.46
    head_cy = y_base - hgt + head_h * 0.52
    sh_y = head_cy + head_h * 0.62
    hip_y = y_base - hgt * 0.47
    sw = hgt * coat * 0.62
    hw = hgt * coat * 0.46

    d.polygon([(cx - sw * 0.42, sh_y),
               (cx - sw, sh_y + hgt * 0.035),
               (cx - sw * 0.84, hip_y - hgt * 0.05),
               (cx - hw * 1.04, hip_y + hgt * 0.06),
               (cx + hw * 1.04, hip_y + hgt * 0.06),
               (cx + sw * 0.84, hip_y - hgt * 0.05),
               (cx + sw, sh_y + hgt * 0.035),
               (cx + sw * 0.42, sh_y)], fill=color)
    d.polygon([(cx - head_r * 0.42, head_cy + head_r * 0.60),
               (cx + head_r * 0.42, head_cy + head_r * 0.60),
               (cx + head_r * 0.50, sh_y + hgt * 0.01),
               (cx - head_r * 0.50, sh_y + hgt * 0.01)], fill=color)
    d.ellipse([cx - head_r, head_cy - head_r * 1.12,
               cx + head_r, head_cy + head_r * 0.92], fill=color)
    if ponytail:
        d.polygon([(cx + head_r * 0.55, head_cy - head_r * 0.55),
                   (cx + head_r * 1.75, head_cy + head_r * 0.35),
                   (cx + head_r * 1.45, head_cy + head_r * 1.55),
                   (cx + head_r * 0.62, head_cy + head_r * 0.75)], fill=color)

    d.polygon([(cx - hw * 0.92, hip_y + hgt * 0.02), (cx - hw * 0.22, hip_y + hgt * 0.02),
               (cx - hw * 0.30, y_base), (cx - hw * 0.88, y_base)], fill=color)
    d.polygon([(cx + hw * 0.22, hip_y + hgt * 0.02), (cx + hw * 0.92, hip_y + hgt * 0.02),
               (cx + hw * 0.88, y_base), (cx + hw * 0.30, y_base)], fill=color)
    d.rectangle([cx - hw * 0.94, y_base - hgt * 0.020,
                 cx - hw * 0.24, y_base], fill=color)
    d.rectangle([cx + hw * 0.24, y_base - hgt * 0.020,
                 cx + hw * 0.94, y_base], fill=color)

    if umbrella:
        ur = hgt * 0.34
        ux = cx + hgt * 0.02
        uy = y_base - hgt * 0.99
        d.pieslice([ux - ur, uy - ur * 0.62, ux + ur, uy + ur * 0.62],
                   start=180, end=360, fill=color)
        d.line([(ux - ur, uy), (ux + ur, uy)], fill=color, width=int(hgt * 0.014))
        d.line([(ux, uy - ur * 0.10), (ux, sh_y + hgt * 0.05)],
               fill=color, width=max(2, int(hgt * 0.011)))

    if rim:
        d.line([(cx + rim_side * sw * 0.98, sh_y + hgt * 0.02),
                (cx + rim_side * sw * 0.86, hip_y - hgt * 0.02)],
               fill=rim, width=max(2, int(hgt * 0.006)))


def bust_person(d, y_occlude, cx, show_h, color, ponytail=False,
                slim=1.0, rim=None, rim_side=1):
    """半身剪影：站在柜台后，下半身被遮挡。"""
    head_h = show_h * 0.30
    head_r = head_h * 0.43
    head_cy = y_occlude - show_h + head_h * 0.52
    neck_h = head_h * 0.30
    sh_y = head_cy + head_r * 0.95 + neck_h
    sw = show_h * 0.255 * slim
    ww = show_h * 0.150 * slim

    d.polygon([(cx - sw, sh_y + show_h * 0.030),
               (cx - sw * 0.96, sh_y + show_h * 0.16),
               (cx - ww, y_occlude + show_h * 0.02),
               (cx + ww, y_occlude + show_h * 0.02),
               (cx + sw * 0.96, sh_y + show_h * 0.16),
               (cx + sw, sh_y + show_h * 0.030)], fill=color)
    for s in (-1, 1):
        d.ellipse([cx + s * sw * 0.74 - sw * 0.30, sh_y - sw * 0.16,
                   cx + s * sw * 0.74 + sw * 0.30, sh_y + sw * 0.34], fill=color)
    d.polygon([(cx - head_r * 0.40, head_cy + head_r * 0.55),
               (cx + head_r * 0.40, head_cy + head_r * 0.55),
               (cx + head_r * 0.52, sh_y + show_h * 0.01),
               (cx - head_r * 0.52, sh_y + show_h * 0.01)], fill=color)
    d.ellipse([cx - head_r, head_cy - head_r * 1.10,
               cx + head_r, head_cy + head_r * 0.95], fill=color)
    if ponytail:
        d.polygon([(cx + head_r * 0.50, head_cy - head_r * 0.70),
                   (cx + head_r * 1.60, head_cy - head_r * 0.10),
                   (cx + head_r * 1.30, head_cy + head_r * 1.45),
                   (cx + head_r * 0.65, head_cy + head_r * 0.60)], fill=color)

    if rim:
        d.line([(cx + rim_side * sw * 0.98, sh_y + show_h * 0.04),
                (cx + rim_side * ww * 1.02, y_occlude)],
               fill=rim, width=max(2, int(show_h * 0.006)))


# --------------------------------------------------------------------------- #
# 场景一 · 雨夜街头
# --------------------------------------------------------------------------- #

def build_street_rain(dark=1.0, seed=11):
    rng = random.Random(seed)
    hz = 0.605 * h

    base = vgrad((w, h), [
        (0.00, (8, 12, 21)),
        (0.30, (14, 21, 35)),
        (0.50, (23, 33, 50)),
        (0.605, (36, 48, 68)),
        (0.615, (12, 17, 26)),
        (1.00, (6, 9, 15)),
    ]).convert("RGBA")

    base = Image.alpha_composite(base, haze((w, h), lambda d: d.ellipse(
        [0.10 * w, 0.44 * h, 0.92 * w, 0.66 * h], fill=(70, 92, 122, 90)), 90))

    far = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dfar = ImageDraw.Draw(far)
    x = -0.03 * w
    while x < 1.03 * w:
        bw = rng.uniform(0.035, 0.085) * w
        bh = rng.uniform(0.05, 0.15) * h
        dfar.rectangle([x, hz - bh, x + bw, hz], fill=(21, 30, 45, 255))
        for _ in range(int(rng.uniform(0, 4))):
            wx = x + rng.uniform(0.15, 0.80) * bw
            wy = hz - bh + rng.uniform(0.15, 0.80) * bh
            dfar.rectangle([wx, wy, wx + 0.006 * w, wy + 0.008 * h],
                           fill=(238, 182, 118, rng.randint(70, 170)))
        x += bw + rng.uniform(0.003, 0.012) * w
    base.alpha_composite(far)

    near = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dn = ImageDraw.Draw(near)
    dn.rectangle([-0.05 * w, 0.26 * h, 0.135 * w, hz], fill=(8, 12, 20, 255))
    dn.rectangle([0.135 * w, 0.40 * h, 0.215 * w, hz], fill=(10, 15, 24, 255))
    dn.rectangle([0.855 * w, 0.22 * h, 1.05 * w, hz], fill=(8, 12, 20, 255))
    for r in range(8):
        for c in range(3):
            if rng.random() < 0.4:
                wx = (0.01 + c * 0.035) * w
                wy = (0.30 + r * 0.036) * h
                dn.rectangle([wx, wy, wx + 0.012 * w, wy + 0.012 * h],
                             fill=(236, 176, 110, rng.randint(60, 150)))
    base.alpha_composite(near)

    gnd = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(gnd).rectangle([0, hz, w, h], fill=(10, 14, 21, 255))
    base.alpha_composite(gnd)

    # 便利店
    sx0, sx1 = 0.545 * w, 0.755 * w
    sy1 = hz
    sy0 = 0.495 * h
    store = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(store)
    ds.rectangle([sx0, sy0, sx1, sy1], fill=(226, 240, 230, 255))
    ds.rectangle([sx0, sy0, sx1, sy0 + 0.040 * h], fill=(238, 246, 240, 255))
    ds.rectangle([sx0, sy0 + 0.038 * h, sx1, sy0 + 0.043 * h], fill=(220, 140, 74, 255))
    ds.rectangle([sx0, sy0 + 0.043 * h, sx1, sy0 + 0.049 * h], fill=(92, 146, 120, 255))
    for i in range(3):
        yy = sy0 + (0.060 + i * 0.026) * h
        ds.rectangle([sx0 + 0.006 * w, yy, sx1 - 0.005 * w, yy + 0.008 * h],
                     fill=(190, 208, 196, 255))
    ds.rectangle([sx0 + 0.030 * w, sy0 + 0.050 * h, sx0 + 0.072 * w, sy1],
                 fill=(198, 216, 204, 255))
    bust_person(ds, sy1 - 0.004 * h, sx0 + 0.150 * w, 0.062 * h,
                (48, 60, 70, 255), ponytail=True, slim=1.0)
    ds.rectangle([sx0 + 0.004 * w, sy1 - 0.018 * h, sx1 - 0.004 * w, sy1],
                 fill=(176, 196, 182, 255))
    base.alpha_composite(store)

    base = Image.alpha_composite(base, haze((w, h), lambda d: d.polygon([
        (sx0 - 0.004 * w, sy0 - 0.006 * h), (sx1 + 0.004 * w, sy0 - 0.006 * h),
        (sx1 + 0.006 * w, sy1 + 0.004 * h), (sx0 - 0.006 * w, sy1 + 0.004 * h)],
        fill=(120, 190, 152, 110)), 26))

    base = Image.alpha_composite(base, haze((w, h), lambda d: d.polygon([
        (sx0, hz), (sx1, hz), (sx1 + 0.10 * w, h), (sx0 - 0.12 * w, h)],
        fill=(30, 62, 52, 150)), 45))

    refl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(refl)
    for _ in range(80):
        rx = rng.uniform(sx0 - 0.08 * w, sx1 + 0.08 * w)
        ry0 = hz + rng.uniform(0.0, 0.04 * h)
        ry1 = ry0 + rng.uniform(0.03, 0.22) * h
        dr.rectangle([rx, ry0, rx + rng.choice([2, 3, 5]), ry1],
                     fill=(140, 196, 168, rng.randint(12, 46)))
    base.alpha_composite(refl.filter(ImageFilter.GaussianBlur(2.6)))

    # 路灯
    px = 0.315 * w
    lamp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lamp)
    dl.rectangle([px - 0.0035 * w, 0.185 * h, px + 0.0035 * w, hz + 0.02 * h],
                 fill=(7, 11, 18, 255))
    dl.polygon([(px - 0.0035 * w, 0.190 * h), (px - 0.048 * w, 0.176 * h),
                (px - 0.052 * w, 0.184 * h), (px - 0.0035 * w, 0.200 * h)],
               fill=(7, 11, 18, 255))
    base.alpha_composite(lamp)
    base = Image.alpha_composite(base, haze((w, h), lambda d: (
        d.ellipse([px - 0.075 * w, 0.150 * h, px - 0.010 * w, 0.215 * h],
                  fill=(255, 208, 148, 90)),
        d.polygon([(px - 0.058 * w, 0.188 * h), (px - 0.020 * w, 0.188 * h),
                   (px + 0.090 * w, h), (px - 0.170 * w, h)],
                  fill=(150, 108, 62, 42)),
    ), 60))

    # 中景：打伞的人
    fg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    silhouette_person(ImageDraw.Draw(fg), 0.405 * w, 0.815 * h, 0.300 * h,
                      (5, 8, 13, 255), umbrella=True, coat=0.30,
                      rim=(126, 152, 170, 215), rim_side=1)
    base.alpha_composite(fg.filter(ImageFilter.GaussianBlur(0.8)))

    flat = base.convert("RGB")
    flat = rain(flat, count=2600, angle=-14, max_alpha=78, seed=seed)
    flat = screen(flat, vgrad((w, h), [(0.0, (0, 0, 0)), (0.62, (0, 0, 0)),
                                       (1.0, (20, 28, 40))]), gain=0.22)
    if dark != 1.0:
        flat = Image.fromarray(np.clip(np.asarray(flat, np.float32) * dark, 0, 255).astype(np.uint8))
    flat = posterize(flat, 28)
    flat = grain(flat, 6.5, seed=seed + 5)
    flat = vignette(flat, 0.54, 1.85)
    return flat.resize((W, H), Image.LANCZOS)


# --------------------------------------------------------------------------- #
# 场景二 · 便利店内
# --------------------------------------------------------------------------- #

def build_store(seed=21):
    rng = random.Random(seed)

    base = vgrad((w, h), [
        (0.00, (7, 10, 16)),
        (0.20, (13, 19, 27)),
        (0.78, (17, 24, 33)),
        (1.00, (9, 13, 19)),
    ]).convert("RGBA")

    base.alpha_composite(flat_layer((w, h), [(0, 0, w, 0.115 * h, (6, 9, 14, 255))]))

    shelf_x0, shelf_x1 = 0.245 * w, 1.0 * w
    shelf_y0, shelf_y1 = 0.185 * h, 0.660 * h
    base.alpha_composite(flat_layer((w, h), [
        (shelf_x0, shelf_y0, shelf_x1, shelf_y1, (30, 42, 52, 255))]))

    shelf = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = ImageDraw.Draw(shelf)
    rows = 4
    for r in range(rows):
        y = shelf_y0 + (shelf_y1 - shelf_y0) * r / rows
        th = (shelf_y1 - shelf_y0) / rows
        sh.rectangle([shelf_x0, y + th * 0.90, shelf_x1, y + th * 0.96],
                     fill=(58, 72, 86, 255))
        x = shelf_x0 + 0.008 * w
        while x < shelf_x1 - 0.01 * w:
            bw = rng.uniform(0.011, 0.026) * w
            bh = th * rng.uniform(0.42, 0.62)
            c = rng.choice([(96, 92, 82), (74, 86, 88), (110, 92, 78),
                            (82, 78, 96), (118, 104, 86), (70, 80, 72)])
            k = rng.uniform(0.60, 0.92)
            sh.rectangle([x, y + th * 0.90 - bh, x + bw, y + th * 0.90],
                         fill=(int(c[0] * k), int(c[1] * k), int(c[2] * k), 255))
            x += bw + rng.uniform(0.002, 0.006) * w
    base.alpha_composite(shelf)

    base = Image.alpha_composite(base, haze((w, h), lambda d: d.rectangle(
        [shelf_x0 - 0.01 * w, shelf_y0 - 0.01 * h, shelf_x1, shelf_y1 + 0.01 * h],
        fill=(120, 150, 150, 60)), 55))

    # 左侧玻璃窗
    wx0, wy0, wx1, wy1 = 0.0, 0.205 * h, 0.225 * w, 0.645 * h
    win = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dw = ImageDraw.Draw(win)
    dw.rectangle([wx0, wy0, wx1, wy1], fill=(11, 17, 26, 255))
    for _ in range(46):
        rx = rng.uniform(wx0 + 0.01 * w, wx1)
        dw.line([(rx, wy0), (rx - 0.012 * w, wy1)],
                fill=(118, 140, 168, 34), width=2)
    for _ in range(22):
        rx = rng.uniform(wx0, wx1)
        ry = rng.uniform(wy0 + 0.03 * h, wy1)
        rr = rng.uniform(2, 6)
        dw.ellipse([rx, ry, rx + rr, ry + rr],
                   fill=(234, 172, 106, rng.randint(30, 90)))
    dw.rectangle([wx0, wy0, wx1, wy1], outline=(44, 54, 66, 255), width=8)
    dw.rectangle([wx1 - 0.006 * w, wy0, wx1, wy1], fill=(44, 54, 66, 255))
    base.alpha_composite(win)

    # 收银台
    counter = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dc = ImageDraw.Draw(counter)
    dc.polygon([(0.055 * w, 0.735 * h), (w, 0.700 * h), (w, h), (0, h)],
               fill=(11, 15, 21, 255))
    dc.polygon([(0.055 * w, 0.735 * h), (w, 0.700 * h), (w, 0.712 * h), (0.055 * w, 0.748 * h)],
               fill=(58, 72, 84, 255))
    base.alpha_composite(counter)

    # 店员（逆光半身剪影）
    girl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dg = ImageDraw.Draw(girl)
    bust_person(dg, 0.742 * h, 0.600 * w, 0.300 * h, (7, 10, 15, 255),
                ponytail=False, slim=1.0, rim=(150, 170, 165, 190), rim_side=-1)
    base.alpha_composite(girl.filter(ImageFilter.GaussianBlur(0.6)))

    base = Image.alpha_composite(base, haze((w, h), lambda d: d.ellipse(
        [0.02 * w, 0.700 * h, 0.26 * w, 0.780 * h], fill=(210, 140, 72, 110)), 40))

    fg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(fg).polygon([(0, 0.60 * h), (0.10 * w, 0.70 * h),
                                (0.06 * w, h), (0, h)], fill=(5, 8, 12, 255))
    base.alpha_composite(fg.filter(ImageFilter.GaussianBlur(16)))

    flat = base.convert("RGB")
    flat = posterize(flat, 28)
    flat = grain(flat, 6.0, seed=seed + 3)
    flat = vignette(flat, 0.50, 1.8)
    return flat.resize((W, H), Image.LANCZOS)


# --------------------------------------------------------------------------- #
# 场景三 · 雨后清晨
# --------------------------------------------------------------------------- #

def build_street_dawn(seed=31):
    rng = random.Random(seed)
    hz = 0.625 * h

    base = vgrad((w, h), [
        (0.00, (12, 20, 36)),
        (0.26, (26, 38, 60)),
        (0.46, (66, 82, 106)),
        (0.560, (150, 140, 136)),
        (0.600, (226, 176, 136)),
        (0.625, (246, 206, 162)),
        (0.630, (96, 96, 104)),
        (0.72, (38, 46, 58)),
        (1.00, (17, 22, 30)),
    ]).convert("RGBA")

    base = Image.alpha_composite(base, haze((w, h), lambda d: d.ellipse(
        [0.34 * w, 0.520 * h, 0.60 * w, 0.640 * h], fill=(255, 196, 146, 120)), 70))

    for (hmin, hmax, col, wp, sd) in [
        (0.09, 0.22, (92, 104, 122, 255), 0.0, seed + 1),
        (0.06, 0.17, (52, 62, 78, 255), 0.04, seed + 2),
        (0.04, 0.11, (26, 33, 45, 255), 0.03, seed + 3),
    ]:
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        x = -0.03 * w
        r = random.Random(sd)
        while x < 1.03 * w:
            bw = r.uniform(0.035, 0.10) * w
            bh = r.uniform(hmin, hmax) * h
            d.rectangle([x, hz - bh, x + bw, hz], fill=col)
            for _ in range(int(r.uniform(0, 5))):
                wx = x + r.uniform(0.12, 0.82) * bw
                wy = hz - bh + r.uniform(0.10, 0.85) * bh
                if r.random() < wp:
                    d.rectangle([wx, wy, wx + 0.007 * w, wy + 0.009 * h],
                                fill=(250, 212, 158, r.randint(80, 190)))
            x += bw + r.uniform(0.002, 0.010) * w
        base.alpha_composite(layer)

    gnd = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dg = ImageDraw.Draw(gnd)
    dg.rectangle([0, hz, w, h], fill=(30, 36, 45, 255))
    dg.polygon([(0.10 * w, hz), (0.90 * w, hz), (1.04 * w, h), (-0.04 * w, h)],
               fill=(40, 47, 58, 255))
    base.alpha_composite(gnd)

    refl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(refl)
    for _ in range(30):
        ry = rng.uniform(hz + 0.008 * h, h)
        t = (ry - hz) / (h - hz)
        dr.rectangle([rng.uniform(-0.1 * w, 0.45 * w), ry,
                      rng.uniform(0.55 * w, 1.1 * w), ry + rng.uniform(0.003, 0.014) * h],
                     fill=(200, 182, 158, int(84 * (1 - t) ** 1.6) + 6))
    base.alpha_composite(refl.filter(ImageFilter.GaussianBlur(7)))

    px = 0.088 * w
    pole = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dp = ImageDraw.Draw(pole)
    dp.rectangle([px - 0.0040 * w, 0.215 * h, px + 0.0040 * w, hz + 0.03 * h],
                 fill=(14, 19, 27, 255))
    for cy in (0.250, 0.278, 0.306):
        dp.rectangle([px - 0.019 * w, cy * h, px + 0.019 * w, cy * h + 0.0035 * h],
                     fill=(14, 19, 27, 255))
    base.alpha_composite(pole)

    wires = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dw = ImageDraw.Draw(wires)
    for cy, sag in ((0.252, 0.026), (0.280, 0.030)):
        pts = []
        for i in range(0, 121):
            t = i / 120.0
            pts.append(((1.04 - 1.20 * t) * w, cy * h + math.sin(math.pi * t) * sag * h))
        dw.line(pts, fill=(12, 17, 24, 255), width=max(2, int(0.0015 * h)))
    base.alpha_composite(wires)

    fig = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    silhouette_person(ImageDraw.Draw(fig), 0.640 * w, 0.845 * h, 0.170 * h,
                      (16, 21, 29, 255), umbrella=False, coat=0.30)
    base.alpha_composite(fig.filter(ImageFilter.GaussianBlur(0.8)))

    birds = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    db = ImageDraw.Draw(birds)
    for _ in range(10):
        bx = rng.uniform(0.26 * w, 0.80 * w)
        by = rng.uniform(0.15 * h, 0.38 * h)
        s = rng.uniform(0.005, 0.010) * h
        db.line([(bx - s, by), (bx, by - s * 0.55), (bx + s, by)],
                fill=(26, 33, 43, 210), width=2)
    base.alpha_composite(birds)

    flat = base.convert("RGB")
    flat = posterize(flat, 28)
    flat = grain(flat, 5.5, seed=seed + 4)
    flat = vignette(flat, 0.38, 2.0)
    return flat.resize((W, H), Image.LANCZOS)


# --------------------------------------------------------------------------- #
# 主菜单背景
# --------------------------------------------------------------------------- #

def build_title():
    img = build_street_rain(dark=0.68, seed=99)
    ww, hh = img.size
    yy, xx = np.ogrid[:hh, :ww]
    cx, cy = ww * 0.26, hh * 0.50
    r = np.sqrt(((xx - cx) / (ww * 0.78)) ** 2 + ((yy - cy) / (hh * 0.86)) ** 2)
    m = np.clip(1.0 - 0.70 * np.clip(r, 0, 1) ** 1.3, 0, 1)
    a = np.asarray(img, np.float32) * m[:, :, None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in [("street_rain", build_street_rain),
                     ("store", build_store),
                     ("street_dawn", build_street_dawn),
                     ("title", build_title)]:
        img = fn()
        p = os.path.join(OUT, name + ".png")
        img.save(p, optimize=True)
        print("wrote", name, img.size, os.path.getsize(p) // 1024, "KB")


if __name__ == "__main__":
    main()
