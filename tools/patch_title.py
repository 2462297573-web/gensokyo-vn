"""把项目标题、存档目录、主菜单背景换成《幻想乡》。"""

import os
import sys

GAME = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game"))

EDITS = {
    "options.rpy": [
        ('define config.name = _("雨夜便利店")', 'define config.name = _("幻想乡")'),
        ('define build.name = "yuyeyebianlidian"', 'define build.name = "gensokyo"'),
        ('define config.save_directory = "yuyeyebianlidian-1"',
         'define config.save_directory = "gensokyo-1"'),
        ('define config.version = "1.0"', 'define config.version = "0.1"'),
    ],
    "gui.rpy": [
        ('define gui.main_menu_background = "images/bg/title.png"',
         'define gui.main_menu_background = "images/bg/title_gensokyo.png"'),
        ('define gui.game_menu_background = "images/bg/title.png"',
         'define gui.game_menu_background = "images/bg/title_gensokyo.png"'),
    ],
}


def main():
    miss = 0
    for fn, edits in EDITS.items():
        p = os.path.join(GAME, fn)
        with open(p, "r", encoding="utf-8") as f:
            t = f.read()
        for old, new in edits:
            if old in t:
                t = t.replace(old, new, 1)
                print(f"[{fn}] {new.strip()}")
            else:
                print(f"[{fn}] MISS: {old.strip()[:60]}")
                miss += 1
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    return 1 if miss else 0


if __name__ == "__main__":
    sys.exit(main())
