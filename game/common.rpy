################################################################################
##  公共定义：角色 / 背景 / 立绘 / 站位
##
##  所有章节共用这个文件。改人物名、颜色、立绘缩放，只改这里。
################################################################################


## 角色 ########################################################################

define mw = Character("朝比奈真冬", color="#b9a3e3", what_prefix="「", what_suffix="」")
define en = Character("东云绘名", color="#e0a266", what_prefix="「", what_suffix="」")
define tm = Character("桃井", color="#8fb0a4", what_prefix="「", what_suffix="」")
## 名字写全，否则只写"母亲"会和绘名的家人混淆
define mo = Character("真冬的母亲", color="#9aa7b8", what_prefix="「", what_suffix="」")
define col = Character("女同事", color="#9aa7b8", what_prefix="「", what_suffix="」")

## 心声：无名、灰蓝、带括号
define th = Character(None, what_color="#9fb0c6", what_prefix="（", what_suffix="）")

## 没有名字的旁白就是默认 narrator，直接写字符串即可。


## 背景 ########################################################################

image bg memory        = "images/bg/memory_glow.png"
image bg bathroom      = "images/bg/hospital_bathroom.png"
image bg corridor      = "images/bg/hospital_corridor.png"
image bg hospital      = "images/bg/hospital.png"
image bg park          = "images/bg/park_lake.png"
image bg cafe          = "images/bg/cafe.png"
image bg skytree       = "images/bg/skytree.png"
image bg gallery       = "images/bg/gallery.png"
image bg bar           = "images/bg/bar.png"
image bg bedroom       = "images/bg/bedroom_rain.png"
image bg street        = "images/bg/street_morning.png"
image bg mother_home   = "images/bg/mother_home.png"


## 立绘 ########################################################################
##
## 原图高 1920，游戏是 1280×720，所以 zoom 0.36 才装得下。

image mafuyu doctor = "images/char/mafuyu_doctor.png"
image mafuyu vacant = "images/char/mafuyu_vacant.png"
image mafuyu casual = "images/char/mafuyu_casual.png"
image mafuyu cry    = "images/char/mafuyu_cry.png"
image mafuyu serious = "images/char/mafuyu_serious.png"
image mafuyu shock   = "images/char/mafuyu_shock.png"
image ena smile     = "images/char/ena_smile.png"
image ena angry     = "images/char/ena_angry.png"
image ena tears     = "images/char/ena_tears.png"
image ena sad       = "images/char/ena_sad.png"
image ena hurt      = "images/char/ena_hurt.png"
image ena blush     = "images/char/ena_blush.png"


## 站位 ########################################################################
##
## 新立绘是"全身带脚"的（原图内容占满 0~1920），旧的是截到大腿。
## 所以 zoom 从 0.36 提到 0.50，让头部大小和旧版一致：
##   1920 × 0.50 = 960，比 720 高 240px，脚落到屏幕外被对话框盖住，
##   看到的是"头到膝盖"。
##
## 关键：用 xpos/xanchor + ypos/yanchor 显式定位，不要用 yalign。
## yalign 在带 zoom 的时候行为不直观，会把人物放大并顶出画外。

transform char_center:
    zoom 0.50
    xanchor 0.5
    xpos 0.5
    yanchor 0.0
    ypos 0.015

transform char_left:
    zoom 0.50
    xanchor 0.5
    xpos 0.27
    yanchor 0.0
    ypos 0.015

transform char_right:
    zoom 0.50
    xanchor 0.5
    xpos 0.73
    yanchor 0.0
    ypos 0.015

transform char_far_left:
    zoom 0.50
    xanchor 0.5
    xpos 0.17
    yanchor 0.0
    ypos 0.015

transform char_far_right:
    zoom 0.50
    xanchor 0.5
    xpos 0.83
    yanchor 0.0
    ypos 0.015

## 幻觉 / 回忆：半透明
transform char_dream:
    zoom 0.50
    xanchor 0.5
    xpos 0.5
    yanchor 0.0
    ypos 0.015
    alpha 0.45
