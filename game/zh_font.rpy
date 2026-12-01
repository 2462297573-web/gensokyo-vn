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
