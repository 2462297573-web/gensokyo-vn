"""
一键把 WorkBuddy 出的背景装进游戏。

做三件事：
  1. 11 张 1920×1080 背景 → retro 处理 → game/images/bg/
  2. 用 park_lake 加工出 memory_glow（幻觉用的过曝页）
  3. 用 park_lake 加工出 title_gensokyo（主菜单）

跑一次就够，之后只要替换源图再跑。
"""

import os
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from retro_bg import PRESETS, crop_16x9, process, grade, aberration, halation, vignette, grain
from photo_bg import PRESETS as PHOTO_PRESETS

SRC = r"C:\ProgramData\WorkBuddy\users\17fe8785\WorkBuddy\2026-11-09-15-58-23\visual_novel\assets\bg"
HERE = os.path.dirname(os.path.abspath(__file__))
GAME_BG = os.path.abspath(os.path.join(HERE, "..", "game", "images", "bg"))

W, H = 1920, 1080


def build_memory(src_park):
    """幻觉：同一片湖，过曝、发暖、重度失焦 + 光斑。"""
    img = Image.open(src_park).convert("RGB")
    img = img.filter(ImageFilter.GaussianBlur(22))
    a = np.asarray(img, np.float32) / 255.0
    a = np.clip(a * 1.30 + 0.14, 0, 1)
    a[:, :, 0] *= 1.05
    a[:, :, 2] *= 0.93
    # 必须再 clip 一次：上面把红通道乘了 1.05，超过 1.0 的值
    # 在 astype(uint8) 时会按 256 回绕（262 → 6），整张图会偏绿。
    a = np.clip(a, 0, 1)

    img = Image.fromarray((a * 255).astype(np.uint8))

    # 光斑
    rng = np.random.default_rng(5)
    bokeh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(bokeh)
    for _ in range(46):
        cx, cy = rng.uniform(0, W), rng.uniform(0, H * 0.92)
        r = rng.uniform(0.012, 0.070) * H
        d.ellipse([cx, cy, cx + r, cy + r],
                  fill=(255, 244, 214, int(rng.integers(8, 30))))
    img = Image.alpha_composite(img.convert("RGBA"),
                                bokeh.filter(ImageFilter.GaussianBlur(26))).convert("RGB")

    b = np.asarray(img, np.float32) / 255.0
    b = vignette(b, 0.55)
    b = grain(b, 5.0, 11)
    return Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8))


def build_title(src_park):
    """主菜单：湖压暗 + 左侧渐隐，给标题和按钮留干净的落点。"""
    img = Image.open(src_park).convert("RGB").resize((W, H), Image.LANCZOS)
    a = np.asarray(img, np.float32) * 0.50
    yy, xx = np.ogrid[:H, :W]
    t = np.clip(xx / (W * 0.74), 0, 1) ** 0.8
    m = 0.26 + 0.74 * t
    a = a * m[:, :, None]
    b = np.clip(a / 255.0, 0, 1)
    b = grain(b, 6.0, 3)
    b = vignette(b, 0.58)
    return Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8))


def main():
    os.makedirs(GAME_BG, exist_ok=True)

    names = sorted(f[:-4] for f in os.listdir(SRC) if f.lower().endswith(".png"))
    print("源图:", len(names))
    for n in names:
        process(os.path.join(SRC, n + ".png"), os.path.join(GAME_BG, n + ".png"), "retro")
        print("  retro:", n)

    park_out = os.path.join(GAME_BG, "park_lake.png")

    build_memory(park_out).save(os.path.join(GAME_BG, "memory_glow.png"), optimize=True)
    print("  memory_glow.png")

    build_title(park_out).save(os.path.join(GAME_BG, "title_gensokyo.png"), optimize=True)
    print("  title_gensokyo.png")

    # 清掉旧程序图
    for old in ("hospital_washroom.png", "store.png", "street_rain.png",
                "street_dawn.png", "title.png"):
        p = os.path.join(GAME_BG, old)
        if os.path.exists(p):
            os.remove(p)
            print("  removed:", old)

    total = sum(os.path.getsize(os.path.join(GAME_BG, f)) for f in os.listdir(GAME_BG))
    print(f"\n游戏背景目录共 {len(os.listdir(GAME_BG))} 张，{total // 1024 // 1024} MB")


if __name__ == "__main__":
    main()
