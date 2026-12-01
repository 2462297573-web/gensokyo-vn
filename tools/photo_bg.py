"""
照片 → 视觉小说背景。

这条路的全部价值在于"统一"：把来源、光线、色温完全不同的照片，
压成同一套色调、同一套对比、同一套颗粒和暗角。统一之后它们才像一套美术。

用法
----
    python photo_bg.py --in photos --out photos_out

文件名约定
----------
    <背景名>--<预设>.<扩展名>

例如：
    hospital_corridor--night_cool.jpg   →  hospital_corridor.png
    park_lake--dusk_warm.jpg            →  park_lake.png
    clinic--memory.png                  →  clinic.png
    street.jpg                          →  street.png （不写预设 = default）

输出固定 1920×1080，可直接覆盖到 game/images/bg/ 下使用。
"""

import argparse
import os
import random
import sys

import numpy as np
from PIL import Image, ImageFilter

W, H = 1920, 1080

W_LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)


# --------------------------------------------------------------------------- #
# 预设：每个预设 = 一套"底片"
# --------------------------------------------------------------------------- #

PRESETS = {
    # 夜、医院、走廊：压暗、偏青、去饱和、重暗角
    "night_cool": dict(
        exposure=0.62, contrast=1.06, lift=0.035,
        shadow_tint=(0.72, 0.86, 1.00),
        sat=0.52, tint=(0.94, 1.00, 1.10),
        blur=0.6, vignette=0.62, grain=6.0,
    ),
    # 黄昏、公园：琥珀、中等对比
    "dusk_warm": dict(
        exposure=0.88, contrast=1.04, lift=0.045,
        shadow_tint=(1.02, 0.92, 0.84),
        sat=0.72, tint=(1.08, 1.00, 0.90),
        blur=0.4, vignette=0.46, grain=5.0,
    ),
    # 回忆、幻觉：过曝、低对比、重模糊、暖
    "memory": dict(
        exposure=1.22, contrast=0.82, lift=0.12,
        shadow_tint=(1.04, 0.98, 0.90),
        sat=0.78, tint=(1.06, 1.02, 0.94),
        blur=5.5, vignette=0.55, grain=4.0,
    ),
    # 白天、阴天、现实感：灰蓝、低饱和、压对比
    "dull_day": dict(
        exposure=0.92, contrast=0.95, lift=0.055,
        shadow_tint=(0.94, 0.98, 1.04),
        sat=0.60, tint=(0.98, 1.00, 1.04),
        blur=0.5, vignette=0.40, grain=4.5,
    ),
    # 兜底：只做轻度统一
    "default": dict(
        exposure=0.95, contrast=1.02, lift=0.040,
        shadow_tint=(1.00, 1.00, 1.00),
        sat=0.78, tint=(1.00, 1.00, 1.00),
        blur=0.3, vignette=0.40, grain=4.0,
    ),
}


# --------------------------------------------------------------------------- #
# 基础
# --------------------------------------------------------------------------- #

def crop_16x9(img, bias=0.5):
    """按 16:9 裁切。bias=0 取上，0.5 居中，1 取下。"""
    w, h = img.size
    target = W / H
    if w / h > target:
        nw = int(h * target)
        x0 = int((w - nw) * 0.5)
        img = img.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w / target)
        y0 = int((h - nh) * bias)
        img = img.crop((0, y0, w, y0 + nh))
    return img


def add_grain(arr, amount, seed):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amount / 255.0, arr.shape[:2])[:, :, None].astype(np.float32)
    return np.clip(arr + n, 0, 1)


def add_vignette(arr, strength):
    h, w = arr.shape[:2]
    yy, xx = np.ogrid[:h, :w]
    cx, cy = w / 2.0, h / 2.0
    r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2) / np.sqrt(2.0)
    m = np.clip(1.0 - strength * (r ** 1.7), 0.0, 1.0).astype(np.float32)
    return arr * m[:, :, None]


def grade(img, p, seed=0):
    a = np.asarray(img, np.float32) / 255.0

    # 1. 曝光归一：把亮部压到同一个基准，这一步让所有图"亮度一致"
    lum = a @ W_LUM
    hi = float(np.percentile(lum, 99.0))
    if hi > 1e-3:
        a = a * (p["exposure"] / hi)
    a = np.clip(a, 0.0, 1.0)

    # 2. 对比
    a = np.clip((a - 0.5) * p["contrast"] + 0.5, 0.0, 1.0)

    # 3. 抬黑：给阴影一点"胶片底"，纯黑反而假
    st = np.array(p["shadow_tint"], np.float32)
    a = a * (1.0 - p["lift"]) + p["lift"] * st[None, None, :]

    # 4. 去饱和
    lum = (a @ W_LUM)[:, :, None]
    a = np.clip(lum + (a - lum) * p["sat"], 0.0, 1.0)

    # 5. 通道偏移（统一色温）
    a = np.clip(a * np.array(p["tint"], np.float32)[None, None, :], 0.0, 1.0)

    out = Image.fromarray((a * 255).astype(np.uint8))

    # 6. 轻微模糊：抹掉手机锐化的"数码味"
    if p["blur"] > 0:
        out = out.filter(ImageFilter.GaussianBlur(p["blur"]))

    a = np.asarray(out, np.float32) / 255.0
    a = add_vignette(a, p["vignette"])
    a = add_grain(a, p["grain"], seed)

    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def process(src, dst, preset_name, bias=0.5, seed=0):
    p = PRESETS.get(preset_name)
    if p is None:
        print(f"  ! 未知预设 {preset_name}，用 default")
        p = PRESETS["default"]

    img = Image.open(src)
    img = img.convert("RGB")
    img = crop_16x9(img, bias)
    # 先缩到比目标大一点，再降到目标尺寸，边缘更干净
    img = img.resize((W * 2, H * 2), Image.LANCZOS)
    img = img.resize((W, H), Image.LANCZOS)

    out = grade(img, p, seed)
    out.save(dst, optimize=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="indir", required=True)
    ap.add_argument("--out", dest="outdir", required=True)
    ap.add_argument("--bias", type=float, default=0.5,
                    help="竖图裁切位置：0=取上 0.5=居中 1=取下")
    ap.add_argument("--only", default=None, help="只处理某个预设")
    args = ap.parse_args()

    if not os.path.isdir(args.indir):
        print("输入目录不存在:", args.indir)
        return 1
    os.makedirs(args.outdir, exist_ok=True)

    exts = (".jpg", ".jpeg", ".png", ".webp", ".bmp")
    files = sorted(f for f in os.listdir(args.indir) if f.lower().endswith(exts))
    if not files:
        print("输入目录里没有图片:", args.indir)
        return 1

    print(f"发现 {len(files)} 张图\n")
    ok = 0
    for i, fn in enumerate(files):
        stem, _ = os.path.splitext(fn)
        if "--" in stem:
            name, preset = stem.split("--", 1)
        else:
            name, preset = stem, "default"
        if args.only and preset != args.only:
            continue

        src = os.path.join(args.indir, fn)
        dst = os.path.join(args.outdir, name + ".png")
        try:
            process(src, dst, preset, args.bias, seed=i + 7)
            print(f"  {fn:<44} -> {os.path.basename(dst):<28} [{preset}]")
            ok += 1
        except Exception as e:
            print(f"  {fn}  失败: {e}")

    print(f"\n完成 {ok} 张，输出目录: {args.outdir}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
