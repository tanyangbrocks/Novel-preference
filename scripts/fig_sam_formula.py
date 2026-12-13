"""SAM 估算公式示意圖（講稿用）。數字同 d_market_estimate.py 中情境。輸出：簡報/figs/sam_formula.png"""
import os

import pandas as pd
from plotnine import aes, annotate, coord_cartesian, ggplot, theme, theme_void

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "Microsoft JhengHei"
INK, SUB, GOLD, PALE, ORANGE = "#1f1c14", "#5a5444", "#7E6725", "#F3EEDC", "#d96c2c"

p = ggplot(pd.DataFrame({"x": [0], "y": [0]}), aes("x", "y")) + theme_void() + theme(figure_size=(12.8, 5.6), plot_background=None)
p += coord_cartesian(xlim=(0, 100), ylim=(0, 56), expand=False)


def box(x, y, w, label, value, fill=PALE, color=INK, sub=SUB):
    global p
    p += annotate("rect", xmin=x, xmax=x + w, ymin=y, ymax=y + 17, fill=fill, color="none")
    p += annotate("text", x=x + w / 2, y=y + 12.2, label=label, size=15, color=sub, family=FONT)
    p += annotate("text", x=x + w / 2, y=y + 5.6, label=value, size=28, color=color, family=FONT, fontweight="bold")


def op(x, y, s):
    global p
    p += annotate("text", x=x, y=y + 8.5, label=s, size=30, color=GOLD, family=FONT)


def title(y, s):
    global p
    p += annotate("text", x=1, y=y, label=s, size=17, color=GOLD, ha="left", family=FONT, fontweight="bold")


title(53, "先算問卷上看到的花費")
box(1, 32, 23, "15–64 歲人口", "1,594 萬人")
op(27, 32, "×")
box(30, 32, 23, "用過小說平台", "7.3%")
op(56, 32, "×")
box(59, 32, 19, "每人一年花費", "3,192 元")
op(80.5, 32, "=")
box(83, 32, 16, "自述總額", "37 億")

title(24, "再打兩個折扣")
box(1, 3, 23, "自述總額", "37 億")
op(27, 3, "×")
box(30, 3, 23, "問卷金額偏高", "0.21")
op(56, 3, "×")
box(59, 3, 19, "網路小說只占", "40%")
op(80.5, 3, "=")
box(83, 3, 16, "網路小說市場", "3.1 億", ORANGE, "white", "white")

p.save(os.path.join(ROOT, "簡報", "figs", "sam_formula.png"), dpi=160, verbose=False)
