"""
把 AI 生成的背景"做旧"。

AI 图"假"在哪：细节太均匀、没有噪点、每个角落都清晰、颜色饱和得没有呼吸感、
边缘干净到不像被光照射过的实物。所以处理思路就四条：

    1. 模糊   —— 先把过分锐利的细节糊掉
    2. 像素化 —— 用块状色块重建，破坏"光滑塑料"的质感
    3. 调色   —— 降饱和、压高光、抬黑位，统一成一套
    4. 颗粒 + 暗角 + 轻微色散 —— 补上"被拍下来"的证据

用法：
    python retro_bg.py --in <源目录> --out <输出目录> --preset retro
    python retro_bg.py --in ... --out ... --preset retro --px 4 --blur 3.0
"""

import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

W, H = 1920, 1080
W_LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)

PRESETS = {
    # 轻：只去掉数码锐度，像素感几乎看不出
    "soft": dict(exposure=0.94, contrast=0.98, lift=0.050, sat=0.76,
                 tint=(1.01, 0.99, 0.98), px=2, blur=1.0,
                 vignette=0.40, grain=4.5, ab=1,
                 hal_th=0.70, hal_r=16, hal_gain=0.30),
    # 中：推荐。看得出"处理过"，但景物仍然清楚
    "retro": dict(exposure=0.91, contrast=0.96, lift=0.062, sat=0.64,
                  tint=(1.02, 0.99, 0.97), px=3, blur=1.8,
                  vignette=0.50, grain=6.0, ab=2,
                  hal_th=0.62, hal_r=24, hal_gain=0.45),
    # 重：明显的像素美术，接近复古掌机
    "heavy": dict(exposure=0.88, contrast=0.94, lift=0.075, sat=0.50,
                  tint=(1.03, 0.99, 0.96), px=5, blur=3.0,
                  vignette=0.58, grain=7.5, ab=3,
                  hal_th=0.55, hal_r=32, hal_gain=0.60),
}


def pixelate(img, px):
    if px <= 1:
        return img
    small = img.resize((max(1, W // px), max(1, H // px)), Image.BOX)
    return small.resize((W, H), Image.NEAREST)


def grade(img, p):
    a = np.asarray(img, np.float32) / 255.0

    lum = a @ W_LUM
    hi = float(np.percentile(lum, 99.0))
    if hi > 1e-3:
        a = a * (p["exposure"] / hi)
    a = np.clip(a, 0, 1)

    a = np.clip((a - 0.5) * p["contrast"] + 0.5, 0, 1)

    a = a * (1.0 - p["lift"]) + p["lift"] * 0.42

    lum = (a @ W_LUM)[:, :, None]
    a = np.clip(lum + (a - lum) * p["sat"], 0, 1)

    a = np.clip(a * np.array(p["tint"], np.float32)[None, None, :], 0, 1)
    return a


def aberration(a, d):
    """红蓝通道左右各挪一点。屏幕/印刷的色散感，比任何滤镜都像"旧"。"""
    if d <= 0:
        return a
    out = a.copy()
    out[:, :, 0] = np.roll(a[:, :, 0], d, axis=1)
    out[:, :, 2] = np.roll(a[:, :, 2], -d, axis=1)
    # 挪动后左右边缘会绕回来，用原图盖掉
    out[:, :d, :] = a[:, :d, :]
    out[:, -d:, :] = a[:, -d:, :]
    return out


def halation(a, p):
    """
    光晕：亮的地方会往四周"溢"一圈暖光。
    真实胶片和镜头都这样，AI 图几乎从来没有——补上这一条，"假"感掉一半。

    阈值必须**按每张图自适应**：日落图整片天空都很亮，用固定阈值会让全画面发光。
    这里取亮度第 92 百分位，只让最亮的那一小块溢光。
    """
    lum = a @ W_LUM
    th = max(p["hal_th"], float(np.percentile(lum, 92)))
    mask = np.clip((lum - th) / max(1e-6, 1.0 - th), 0, 1)
    glow = (a * mask[:, :, None] * 255).astype(np.uint8)
    glow = Image.fromarray(glow).filter(ImageFilter.GaussianBlur(p["hal_r"]))
    g = np.asarray(glow, np.float32) / 255.0
    tint = np.array([1.00, 0.74, 0.48], np.float32)   # 暖色，像老镜头的镀膜
    return np.clip(a + g * tint[None, None, :] * p["hal_gain"], 0, 1)


def vignette(a, strength):
    h, w = a.shape[:2]
    yy, xx = np.ogrid[:h, :w]
    cx, cy = w / 2.0, h / 2.0
    r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2) / np.sqrt(2.0)
    m = np.clip(1.0 - strength * (r ** 1.6), 0.0, 1.0)
    return a * m[:, :, None]


def grain(a, amount, seed):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amount / 255.0, a.shape[:2])[:, :, None]
    return np.clip(a + n, 0, 1)


def process(src, dst, preset, px=None, blur=None, seed=0):
    p = dict(PRESETS.get(preset) or PRESETS["retro"])
    if px is not None:
        p["px"] = px
    if blur is not None:
        p["blur"] = blur

    img = Image.open(src).convert("RGB")
    if img.size != (W, H):
        # 不是 16:9 就先按中心裁到 16:9，再缩放
        img = crop_16x9(img)
        img = img.resize((W, H), Image.LANCZOS)

    img = img.filter(ImageFilter.GaussianBlur(p["blur"]))
    img = pixelate(img, p["px"])

    a = grade(img, p)
    a = aberration(a, p["ab"])
    a = halation(a, p)
    a = vignette(a, p["vignette"])
    a = grain(a, p["grain"], seed)

    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(dst, optimize=True)


def crop_16x9(img):
    w, h = img.size
    if w / h > W / H:
        nw = int(h * W / H)
        x0 = (w - nw) // 2
        return img.crop((x0, 0, x0 + nw, h))
    nh = int(w * H / W)
    y0 = (h - nh) // 2
    return img.crop((0, y0, w, y0 + nh))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="indir", required=True)
    ap.add_argument("--out", dest="outdir", required=True)
    ap.add_argument("--preset", default="retro", choices=list(PRESETS))
    ap.add_argument("--px", type=int, default=None)
    ap.add_argument("--blur", type=float, default=None)
    args = ap.parse_args()

    if not os.path.isdir(args.indir):
        print("源目录不存在:", args.indir)
        return 1
    os.makedirs(args.outdir, exist_ok=True)

    files = sorted(f for f in os.listdir(args.indir) if f.lower().endswith(".png"))
    if not files:
        print("没有 PNG")
        return 1

    for i, f in enumerate(files):
        src = os.path.join(args.indir, f)
        dst = os.path.join(args.outdir, f)
        process(src, dst, args.preset, args.px, args.blur, seed=i + 31)
        print(f"  {f:<20} -> {os.path.basename(dst)}")
    print(f"\n完成 {len(files)} 张，预设={args.preset}，输出={args.outdir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
