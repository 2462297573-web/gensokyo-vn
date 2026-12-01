"""
《幻想乡》第（1）节的背景生成器。

复用 gen_bg.py 里的工具函数（渐变、颗粒、暗角、剪影人物），
换一套配色和构图：医院洗手间 / 医院走廊 / 公园湖边 / 回忆过曝版。

输出到 vn-demo/game/images/bg/
"""

import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from gen_bg import (W, H, S, w, h, OUT,
                    vgrad, grain, vignette, screen, haze, posterize,
                    flat_layer, silhouette_person, bust_person)


# --------------------------------------------------------------------------- #
# 医院洗手间：冷、窄、只有一盏顶灯
# --------------------------------------------------------------------------- #

def build_washroom(seed=41):
    rng = random.Random(seed)

    base = vgrad((w, h), [
        (0.00, (16, 19, 21)),
        (0.35, (26, 31, 34)),
        (0.70, (21, 26, 29)),
        (1.00, (11, 14, 16)),
    ]).convert("RGBA")

    # 墙面瓷砖：竖缝 + 横缝
    tiles = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dt = ImageDraw.Draw(tiles)
    for i in range(14):
        x = i / 14.0 * w
        dt.line([(x, 0), (x, h * 0.78)], fill=(9, 12, 14, 90), width=3)
    for j in range(9):
        y = 0.06 * h + j * 0.085 * h
        dt.line([(0, y), (w, y)], fill=(9, 12, 14, 80), width=2)
    base.alpha_composite(tiles)

    # 顶部灯管 + 光
    tube = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dtu = ImageDraw.Draw(tube)
    dtu.rounded_rectangle([0.34 * w, 0.045 * h, 0.66 * w, 0.062 * h],
                          radius=0.008 * h, fill=(214, 226, 214, 255))
    base.alpha_composite(tube)
    base = Image.alpha_composite(base, haze((w, h), lambda d: (
        d.ellipse([0.26 * w, 0.02 * h, 0.74 * w, 0.26 * h], fill=(150, 168, 150, 80)),
        d.polygon([(0.30 * w, 0.055 * h), (0.70 * w, 0.055 * h),
                   (0.95 * w, h), (0.05 * w, h)], fill=(60, 72, 64, 45)),
    ), 70))

    # 镜子
    mx0, my0, mx1, my1 = 0.30 * w, 0.20 * h, 0.72 * w, 0.70 * h
    mirror = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dm = ImageDraw.Draw(mirror)
    dm.rectangle([mx0, my0, mx1, my1], fill=(40, 47, 50, 255))
    dm.rectangle([mx0 + 0.008 * w, my0 + 0.010 * h,
                  mx1 - 0.008 * w, my1 - 0.010 * h], fill=(52, 61, 64, 255))
    base.alpha_composite(mirror)

    # 镜面反光：只给一道斜光，不画人（程序画的脸永远是灾难）
    base = Image.alpha_composite(base, haze((w, h), lambda d: d.polygon([
        (mx0 + 0.02 * w, my1 - 0.02 * h), (mx0 + 0.10 * w, my0 + 0.02 * h),
        (mx0 + 0.20 * w, my0 + 0.02 * h), (mx0 + 0.08 * w, my1 - 0.02 * h)],
        fill=(150, 172, 176, 26)), 30))

    # 镜子里一个模糊的暗影，位置很低，只暗示"有人站在前面"
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse(
        [0.40 * w, my1 - 0.16 * h, 0.62 * w, my1 + 0.02 * h],
        fill=(10, 13, 15, 150))
    base = Image.alpha_composite(base, shadow.filter(ImageFilter.GaussianBlur(16)))

    # 洗手台
    sink = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sink)
    ds.rectangle([0, 0.72 * h, w, 0.80 * h], fill=(30, 35, 38, 255))
    ds.rectangle([0.24 * w, 0.70 * h, 0.78 * w, 0.735 * h], fill=(46, 53, 56, 255))
    ds.ellipse([0.40 * w, 0.705 * h, 0.62 * w, 0.745 * h], fill=(22, 26, 28, 255))
    ds.rectangle([0, 0.80 * h, w, h], fill=(16, 19, 22, 255))
    base.alpha_composite(sink)

    # 右侧门缝漏光
    base = Image.alpha_composite(base, haze((w, h), lambda d: d.rectangle(
        [0.955 * w, 0.10 * h, w, 0.86 * h], fill=(120, 130, 120, 70)), 22))

    flat = base.convert("RGB")
    flat = posterize(flat, 26)
    flat = grain(flat, 7.0, seed=seed)
    flat = vignette(flat, 0.66, 1.7)
    return flat.resize((W, H), Image.LANCZOS)


# --------------------------------------------------------------------------- #
# 医院走廊：一条透视线把视线推到尽头
# --------------------------------------------------------------------------- #

def build_corridor(seed=51):
    rng = random.Random(seed)
    vpx, vpy = 0.60 * w, 0.50 * h

    base = vgrad((w, h), [
        (0.00, (26, 31, 37)),
        (0.45, (40, 47, 55)),
        (0.80, (30, 36, 43)),
        (1.00, (18, 22, 27)),
    ]).convert("RGBA")

    # 尽头：一扇远处的门，不画光斑（光斑在透视里有种糊墙的廉价感）
    endwall = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    de = ImageDraw.Draw(endwall)
    de.rectangle([vpx - 0.095 * w, vpy - 0.16 * h, vpx + 0.095 * w, vpy + 0.16 * h],
                 fill=(34, 40, 47, 255))
    de.rectangle([vpx - 0.040 * w, vpy - 0.075 * h, vpx + 0.040 * w, vpy + 0.16 * h],
                 fill=(58, 66, 74, 255))
    de.rectangle([vpx - 0.040 * w, vpy - 0.075 * h, vpx - 0.030 * w, vpy + 0.16 * h],
                 fill=(96, 108, 116, 255))
    base.alpha_composite(endwall)

    # 天花板 / 地面 / 左右墙 的透视梯形
    geo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dg = ImageDraw.Draw(geo)
    dg.polygon([(0, 0), (w, 0), (vpx + 0.10 * w, vpy - 0.16 * h), (vpx - 0.10 * w, vpy - 0.16 * h)],
               fill=(22, 26, 31, 255))
    dg.polygon([(0, h), (w, h), (vpx + 0.10 * w, vpy + 0.16 * h), (vpx - 0.10 * w, vpy + 0.16 * h)],
               fill=(30, 35, 41, 255))
    dg.polygon([(0, 0), (vpx - 0.10 * w, vpy - 0.16 * h),
                (vpx - 0.10 * w, vpy + 0.16 * h), (0, h)], fill=(38, 45, 53, 255))
    dg.polygon([(w, 0), (vpx + 0.10 * w, vpy - 0.16 * h),
                (vpx + 0.10 * w, vpy + 0.16 * h), (w, h)], fill=(33, 39, 46, 255))
    base.alpha_composite(geo)

    # 透视地缝
    lines = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lines)
    for i in range(-6, 7):
        x0 = vpx + i * 0.26 * w
        dl.line([(x0, h), (vpx, vpy + 0.16 * h)], fill=(20, 24, 29, 120), width=3)
    for k in range(1, 7):
        t = k / 7.0
        y = vpy + 0.16 * h + (h - vpy - 0.16 * h) * (t ** 1.8)
        dl.line([(0, y), (w, y)], fill=(20, 24, 29, 70), width=2)
    base.alpha_composite(lines)

    # 左侧窗：一整条连续的长窗，带透视窗棂
    win = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dw = ImageDraw.Draw(win)
    dw.polygon([(0.015 * w, 0.085 * h), (vpx - 0.105 * w, vpy - 0.115 * h),
                (vpx - 0.105 * w, vpy + 0.030 * h), (0.015 * w, 0.640 * h)],
               fill=(206, 222, 232, 240))
    for k in range(1, 7):
        t = (k / 7.0) ** 1.25
        x = 0.015 * w + (vpx - 0.105 * w - 0.015 * w) * t
        y0 = 0.085 * h + (vpy - 0.115 * h - 0.085 * h) * t
        y1 = 0.640 * h + (vpy + 0.030 * h - 0.640 * h) * t
        dw.line([(x, y0), (x, y1)], fill=(74, 86, 96, 255),
                width=max(2, int(7 * (1 - t) + 2)))
    base.alpha_composite(win)
    base = Image.alpha_composite(base, haze((w, h), lambda d: d.polygon(
        [(0, 0.08 * h), (0.58 * w, 0.28 * h), (0.58 * w, 0.62 * h), (0, 0.82 * h)],
        fill=(150, 176, 190, 55)), 60))

    # 走廊里的剪影
    people = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dp = ImageDraw.Draw(people)
    silhouette_person(dp, 0.20 * w, 0.90 * h, 0.60 * h, (17, 21, 26, 255), coat=0.30)
    silhouette_person(dp, 0.36 * w, 0.72 * h, 0.34 * h, (24, 29, 35, 255), coat=0.30)
    silhouette_person(dp, 0.74 * w, 0.66 * h, 0.22 * h, (30, 36, 43, 255), coat=0.30)
    base.alpha_composite(people.filter(ImageFilter.GaussianBlur(0.8)))

    flat = base.convert("RGB")
    flat = posterize(flat, 26)
    flat = grain(flat, 6.5, seed=seed)
    flat = vignette(flat, 0.52, 1.8)
    return flat.resize((W, H), Image.LANCZOS)


# --------------------------------------------------------------------------- #
# 公园湖边：下午，树影，水面碎光
# --------------------------------------------------------------------------- #

def build_lake(seed=61):
    rng = random.Random(seed)
    horizon = 0.505 * h

    base = vgrad((w, h), [
        (0.00, (150, 178, 198)),
        (0.22, (180, 200, 214)),
        (0.44, (206, 218, 224)),
        (0.505, (222, 228, 226)),
        (0.515, (86, 112, 112)),
        (0.70, (58, 78, 80)),
        (0.76, (52, 68, 58)),
        (1.00, (30, 42, 34)),
    ]).convert("RGBA")

    # 太阳
    base = Image.alpha_composite(base, haze((w, h), lambda d: (
        d.ellipse([0.62 * w, 0.10 * h, 0.78 * w, 0.26 * h], fill=(255, 246, 214, 120)),
        d.ellipse([0.66 * w, 0.14 * h, 0.73 * w, 0.21 * h], fill=(255, 252, 236, 180)),
    ), 70))

    # 对岸树线
    trees = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dtr = ImageDraw.Draw(trees)
    x = -0.02 * w
    r = random.Random(seed + 1)
    while x < 1.02 * w:
        tw = r.uniform(0.02, 0.06) * w
        th = r.uniform(0.05, 0.13) * h
        dtr.ellipse([x, horizon - th, x + tw, horizon + 0.012 * h],
                    fill=(46, 66, 62, 255))
        x += tw * r.uniform(0.55, 0.9)
    base.alpha_composite(trees)
    base.alpha_composite(haze((w, h), lambda d: d.rectangle(
        [0, horizon - 0.02 * h, w, horizon + 0.02 * h],
        fill=(120, 140, 138, 60)), 30))

    # 水面碎光
    water = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dw = ImageDraw.Draw(water)
    for _ in range(260):
        y = rng.uniform(horizon + 0.005 * h, 0.745 * h)
        t = (y - horizon) / (0.745 * h - horizon)
        ln = rng.uniform(0.01, 0.13) * w * (0.4 + t)
        x0 = rng.uniform(-0.05 * w, w)
        a = int(rng.uniform(20, 90) * (1 - t * 0.5))
        dw.rectangle([x0, y, x0 + ln, y + max(1.5, 0.0022 * h * (0.6 + t))],
                     fill=(236, 244, 240, a))
    base.alpha_composite(water.filter(ImageFilter.GaussianBlur(1.4)))

    # 前景草地 + 小路
    ground = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dg = ImageDraw.Draw(ground)
    dg.rectangle([0, 0.745 * h, w, h], fill=(44, 60, 48, 255))
    dg.polygon([(0.30 * w, 0.745 * h), (0.62 * w, 0.745 * h),
                (1.05 * w, h), (-0.15 * w, h)], fill=(78, 88, 80, 255))
    base.alpha_composite(ground)

    # 岸边树影（左上、右上压边）
    shade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dsh = ImageDraw.Draw(shade)
    for cx, cy, rr in [(-0.02, 0.02, 0.34), (1.02, 0.00, 0.30)]:
        dsh.ellipse([(cx - rr) * w, (cy - rr) * h, (cx + rr) * w, (cy + rr) * h],
                    fill=(34, 48, 42, 200))
    base.alpha_composite(shade.filter(ImageFilter.GaussianBlur(30)))

    # 长椅
    bench = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    db = ImageDraw.Draw(bench)
    bx, by = 0.13 * w, 0.80 * h
    db.rectangle([bx, by - 0.055 * h, bx + 0.20 * w, by - 0.045 * h], fill=(52, 45, 38, 255))
    db.rectangle([bx, by - 0.030 * h, bx + 0.20 * w, by - 0.022 * h], fill=(52, 45, 38, 255))
    for lx in (bx + 0.012 * w, bx + 0.18 * w):
        db.rectangle([lx, by - 0.055 * h, lx + 0.008 * w, by], fill=(44, 38, 32, 255))
    base.alpha_composite(bench)

    # 这里原来画了一个"站在湖边的人"的剪影。
    # 现在有立绘了，背景里再出现一个人会打架，所以去掉。

    flat = base.convert("RGB")
    flat = posterize(flat, 44)
    flat = grain(flat, 5.5, seed=seed)
    flat = vignette(flat, 0.44, 2.0)
    return flat.resize((W, H), Image.LANCZOS)


# --------------------------------------------------------------------------- #
# 回忆 / 幻觉：同一片湖，过曝、发暖、失焦
# --------------------------------------------------------------------------- #

def build_memory(lake_img):
    img = lake_img.resize((w, h), Image.LANCZOS)
    img = img.filter(ImageFilter.GaussianBlur(26))
    a = np.asarray(img, np.float32) / 255.0
    # 提亮 + 暖色偏移
    a = np.clip(a * 1.35 + 0.10, 0, 1)
    a[:, :, 0] *= 1.06
    a[:, :, 2] *= 1.02
    a[:, :, 2] *= 0.94
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    img = img.filter(ImageFilter.GaussianBlur(8))

    # 光斑
    rng = random.Random(7)
    bokeh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    db = ImageDraw.Draw(bokeh)
    for _ in range(40):
        cx = rng.uniform(0, w)
        cy = rng.uniform(0, h * 0.9)
        rr = rng.uniform(0.01, 0.06) * h
        db.ellipse([cx, cy, cx + rr, cy + rr],
                   fill=(255, 244, 214, rng.randint(10, 34)))
    img = Image.alpha_composite(img.convert("RGBA"),
                                bokeh.filter(ImageFilter.GaussianBlur(24))).convert("RGB")

    img = vignette(img, 0.55, 1.6)
    return img.resize((W, H), Image.LANCZOS)


# --------------------------------------------------------------------------- #
# 主菜单
# --------------------------------------------------------------------------- #

def build_title2(lake_img, corridor_img):
    # 主菜单：只用湖那张，压暗 + 左侧加一道渐隐，给标题和按钮留干净的落点。
    # 拼两张图的做法试过，接缝怎么都像 PPT 拼贴，放弃。
    img = lake_img.resize((W, H), Image.LANCZOS)
    a = np.asarray(img, np.float32) * 0.52

    yy, xx = np.ogrid[:H, :W]
    t = np.clip(xx / (W * 0.72), 0, 1) ** 0.8
    m = 0.28 + 0.72 * t                      # 左黑右亮
    a = a * m[:, :, None]

    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    img = grain(img, 6.0, seed=9)
    img = vignette(img, 0.58, 1.7)
    return img


def main():
    lake = build_lake()
    corridor = build_corridor()

    jobs = [
        ("hospital_washroom", build_washroom()),
        ("hospital_corridor", corridor),
        ("park_lake", lake),
        ("memory_glow", build_memory(lake)),
        ("title_gensokyo", build_title2(lake, corridor)),
    ]
    for name, img in jobs:
        p = os.path.join(OUT, name + ".png")
        img.save(p, optimize=True)
        print("wrote", name, img.size, os.path.getsize(p) // 1024, "KB")


if __name__ == "__main__":
    main()
