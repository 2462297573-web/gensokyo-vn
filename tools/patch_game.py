"""
把模板项目改造成中文视觉小说项目。

做三件事：
  1. gui.rpy  —— 换字体、放大字号、改断行规则、换主菜单背景、换强调色
  2. options.rpy —— 游戏名、存档目录、打字速度
  3. 新建 game/zh_font.rpy —— 兜底的全局中文字体 + 断行

用 Python 而不是 PowerShell 改文件，纯粹是因为 PowerShell 在中文
编码上太容易翻车（上一版就把注释写成了乱码）。
"""

import os
import sys

GAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game")
GAME = os.path.abspath(GAME)

GUI = os.path.join(GAME, "gui.rpy")
OPTS = os.path.join(GAME, "options.rpy")
ZH = os.path.join(GAME, "zh_font.rpy")

GUI_EDITS = [
    ('define gui.accent_color = "#00b8c3"',
     'define gui.accent_color = "#e0a266"'),
    ('define gui.text_font = "DejaVuSans.ttf"',
     'define gui.text_font = "fonts/msyh.ttc"'),
    ('define gui.name_text_font = "DejaVuSans.ttf"',
     'define gui.name_text_font = "fonts/msyhbd.ttc"'),
    ('define gui.interface_text_font = "DejaVuSans.ttf"',
     'define gui.interface_text_font = "fonts/msyh.ttc"'),
    ("define gui.text_size = gui.scale(22)",
     "define gui.text_size = gui.scale(26)"),
    ("define gui.name_text_size = gui.scale(30)",
     "define gui.name_text_size = gui.scale(32)"),
    ("define gui.textbox_height = gui.scale(185)",
     "define gui.textbox_height = gui.scale(200)"),
    ("define gui.dialogue_width = gui.scale(744)",
     "define gui.dialogue_width = gui.scale(780)"),
    ('define gui.main_menu_background = "gui/main_menu.png"',
     'define gui.main_menu_background = "bg/title.png"'),
    ('define gui.game_menu_background = "gui/game_menu.png"',
     'define gui.game_menu_background = "bg/title.png"'),
    ('define gui.language = "unicode"',
     'define gui.language = "japanese-normal"'),
]

OPT_EDITS = [
    ("""define config.name = _("Ren'Py 7 Default GUI")""",
     """define config.name = _("雨夜便利店")"""),
    ('define build.name = "gui"',
     'define build.name = "yuyeyebianlidian"'),
    ('define config.save_directory = "gui-7"',
     'define config.save_directory = "yuyeyebianlidian-1"'),
    ("default preferences.text_cps = 0",
     "default preferences.text_cps = 36"),
]

ZH_CONTENT = '''\
## 中文排版兜底 ###############################################################
##
## gui.rpy 里已经把 gui.text_font 等换成了微软雅黑，但 Ren'Py 里还有一些
## 直接用 Text() 显示的内容（比如剧本里的 show text 章节卡），它们走的是
## 默认样式。这里把默认样式的字体和断行一起改掉，避免出现方块字。
##
## language "japanese-normal" 用的是 CSS3 text 的 CJK 断行规则，
## 中文标点不会跑到行首（默认的 "unicode" 只按字符断，标点位置会难看）。

style default:
    font "fonts/msyh.ttc"
    language "japanese-normal"
'''


def patch(path, edits, label):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    done, missed = [], []
    for old, new in edits:
        if old in text:
            text = text.replace(old, new, 1)
            done.append(new.strip()[:64])
        else:
            missed.append(old.strip()[:64])
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"[{label}] applied {len(done)}/{len(edits)}")
    for d in done:
        print("   ok  ", d)
    for m in missed:
        print("   MISS", m)
    return len(missed)


def main():
    miss = patch(GUI, GUI_EDITS, "gui.rpy")
    miss += patch(OPTS, OPT_EDITS, "options.rpy")
    with open(ZH, "w", encoding="utf-8", newline="\n") as f:
        f.write(ZH_CONTENT)
    print("[zh_font.rpy] written")
    return 1 if miss else 0


if __name__ == "__main__":
    sys.exit(main())
