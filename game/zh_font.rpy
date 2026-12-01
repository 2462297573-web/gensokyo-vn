## 中文排版兜底 ###############################################################
##
## gui.rpy 里已经把 gui.text_font 等换成了中文字体，但 Ren'Py 里还有一些
## 直接用 Text() 显示的内容（比如剧本里的 show text 章节卡），它们走的是
## 默认样式。这里把默认样式的字体和断行一起改掉，避免出现方块字。
##
## language "japanese-normal" 用的是 CSS3 text 的 CJK 断行规则，
## 中文标点不会跑到行首（默认的 "unicode" 只按字符断，标点位置会难看）。
##
## 字体选择见 cjk_font()：优先微软雅黑（需自备，微软雅黑不可再分发），
## 没有就退回随仓库分发的 Source Han Sans Lite（OFL，可再分发）。
## 这样 clone 下来不装字体也能跑，只是字形和字重略有差别。

init -10 python:
    def cjk_font(bold=False):
        """挑一个能用的中文字体：微软雅黑 > 内置开源字体。"""
        if bold and renpy.loadable("fonts/msyhbd.ttc"):
            return "fonts/msyhbd.ttc"
        if renpy.loadable("fonts/msyh.ttc"):
            return "fonts/msyh.ttc"
        return "fonts/SourceHanSansLite.ttf"

style default:
    font cjk_font()
    language "japanese-normal"
