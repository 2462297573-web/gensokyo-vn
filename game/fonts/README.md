# 字体说明

本目录只随仓库分发**一个**可再分发的中文字体，用于 clone 下来直接跑的兜底：

| 文件 | 来源 | 许可 |
| --- | --- | --- |
| `SourceHanSansLite.ttf` | Adobe Source Han Sans（思源黑体）精简子集，取自 Ren'Py SDK 的 `sdk-fonts/` | SIL Open Font License 1.1 |

完整许可文本：<https://scripts.sil.org/OFL>

## 微软雅黑

`msyh.ttc` / `msyhbd.ttc` **不在仓库里**，也不应该被再分发（微软的商业字体）。

如果你本机装了 Windows，把这两个文件拷进本目录，游戏会自动优先使用它们，
字形和字重更接近现在的效果：

```
C:\Windows\Fonts\msyh.ttc    →  game/fonts/msyh.ttc
C:\Windows\Fonts\msyhbd.ttc  →  game/fonts/msyhbd.ttc
```

选择逻辑在 `game/zh_font.rpy` 的 `cjk_font()` 里：能加载到微软雅黑就用它，
否则退回 `SourceHanSansLite.ttf`。
