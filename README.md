# 《幻想乡》— Ren'Py 中文视觉小说

把一篇 1.4 万字的同人小说改编成可通关的视觉小说：**9 章、13 张背景、12 张立绘**。
剧本改编、Ren'Py 脚本、界面、AI 素材管线、打包全部由一人完成。

![做旧管线对比：原图 / soft / retro / heavy](docs/screenshots/04-retro-steps.jpg)

## 项目概况

| 项目 | 说明 |
| --- | --- |
| 引擎 | Ren'Py 8.5（Python 3.12） |
| 画布 | 1280×720 窗口 |
| 文本量 | 9 个章节脚本，约 1.25 万字游戏文本 |
| 素材 | 13 张 1920×1080 背景、12 张立绘（姿态与表情） |
| 状态 | 已完成，可从主菜单一路玩到结局 |

## 技术要点

### 1. 章节结构

`game/` 下每章一个脚本文件（`ch01.rpy` … `ch09.rpy`），`script.rpy` 只负责入口和跳转，
`common.rpy` 集中定义角色、背景、立绘与站位，改东西只需要动一个地方。

### 2. 界面与立绘

- `screens.rpy`：改写对话框、快捷菜单、存读档、设置页。
- 6 种站位 `transform`（`char_center` / `char_left` / `char_right` / `char_far_left` /
  `char_far_right` / `char_dream`），其中 `char_dream` 是半透明梦境层。
- 立绘在 720p 画布下的定位不用 `yalign`：`yalign` 配合 `zoom` 会把人顶出画外，
  统一改成 `xpos/xanchor + ypos/yanchor`，并用 `zoom 0.50` 把 1920 高的原图裁到"头到膝盖"。

### 3. 中文本地化的三个坑

| 问题 | 现象 | 处理 |
| --- | --- | --- |
| 默认字体无汉字 | 全屏方块 | 换字体 + `style default` 兜底（`zh_font.rpy`） |
| `language "unicode"` 断行 | 标点跑到行首 | 改为 `japanese-normal` |
| 图片路径 | `bg/xxx.png` 加载失败 | 必须相对 `game/` 写全：`images/bg/xxx.png` |

### 4. 图像管线（Python + Pillow）

AI 出的图"太干净"——没有噪点、处处清晰、饱和得没有呼吸感，一眼就是渲染而不是照片。
`tools/retro_bg.py` 用四步把它按回去：

1. **模糊**：先糊掉过分锐利的细节
2. **像素化**：用块状色块重建，破坏塑料感
3. **调色**：降饱和、压高光、抬黑位
4. **颗粒 + 暗角 + 轻微色散 + 光晕**：补上"被拍下来"的证据

第 4 步的光晕（halation）最关键，阈值必须**按每张图的亮度自适应**（取第 92 百分位），
否则日落图会整片发光。三档强度：`soft` / `retro` / `heavy`。

`tools/build_assets.py` 一键重建全部素材：11 张背景过 `retro`，再从 `park_lake`
派生 `memory_glow`（幻觉页）与 `title_gensokyo`（主菜单）。

### 5. 调试工具

- `--warp ch05.rpy:12` 跳章截图时，Ren'Py 会带着"跳过"状态落地，连后面全跳过去；
  `script.rpy` 开头用 `$ renpy.config.skipping = None` 强制关掉。
- `tools/patch_game.py` 批量打补丁，`tools/shot.ps1` 自动截图做视觉回归，
  累计 32 张截图逐章核对版式与表情。

## 目录

```
game/
├─ script.rpy        入口：总标题 → 第一章
├─ common.rpy        角色 / 背景 / 立绘 / 站位
├─ ch01.rpy … ch09.rpy
├─ screens.rpy       对话框、存读档、设置
├─ gui.rpy           界面外观
├─ options.rpy       标题、存档目录、打字速度
└─ zh_font.rpy       中文字体与断行兜底
tools/               素材生成、做旧、批量补丁、截图脚本
docs/screenshots/    README 配图
```

## 运行

1. 装 [Ren'Py SDK](https://www.renpy.org/latest.html)（8.5 或更新）
2. 把仓库放进 SDK 的 `projects/` 目录，或用启动器指定项目目录
3. 启动项目

中文字体已经内置兜底：仓库里带了一份可再分发的 `SourceHanSansLite.ttf`，
`game/zh_font.rpy` 会优先用微软雅黑、加载不到就退回它，所以不用装字体也能跑。

> **背景与立绘未入库**：二进制约 100 MB，在 `.gitignore` 里排除，
> 想直接玩请用 `Releases` 里的 Windows 包；要从源码重建素材，把源图放到 `tools/`
> 约定的目录后执行 `python tools/build_assets.py`。


## 剧本与素材

- 剧本改编自作者本人创作的 1.4 万字同人小说，改编原则是**保留原句，只动断句、顺序和明暗**。
- 立绘与背景由生成式模型产出，再经上述管线统一做旧；**没有手绘素材**。
- 同人性质作品，相关角色版权归原作者所有。

## 许可

代码部分采用 MIT 许可；剧本文字版权归作者所有，未经许可请勿转载或商用。
