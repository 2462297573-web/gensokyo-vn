################################################################################
##  入口
##
##  正文按章拆在 ch01.rpy ~ ch09.rpy 里，每个文件一个 label。
##  这里只负责：关掉调试用的跳过状态 → 放总标题 → 进第一章。
################################################################################

label start:

    ## 用 --warp 跳转调试时，Ren'Py 会带着"跳过"状态落地，
    ## 一进游戏就把后面全跳过去。开局强制关掉。
    $ renpy.config.skipping = None

    scene black with None

    show text "{size=96}幻想乡{/size}\n\n{size=20}朝比奈真冬　×　东云绘名{/size}" at truecenter with Dissolve(1.6)
    $ renpy.pause(3.4)
    hide text with Dissolve(0.9)

    jump chapter1
