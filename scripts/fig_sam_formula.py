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

# 窄版：放在投影片左下「推估方式」下方，3.3 × 1.62 吋，插入後不需縮放
NAVY = "#0A3A6E"
ROWS = [("", "15–64 歲人口", "1,594 萬人"), ("×", "用過小說平台", "7.3%"), ("×", "每人一年花費", "3,192 元"),
        ("×", "問卷偏高折扣", "0.21"), ("×", "網路小說占比", "40%"), ("=", "網路小說市場", "3.1 億元")]
q = ggplot(pd.DataFrame({"x": [0], "y": [0]}), aes("x", "y")) + theme_void() + theme(figure_size=(3.3, 1.62), plot_margin=0)
q += coord_cartesian(xlim=(0, 100), ylim=(0, 60), expand=False)
q += annotate("rect", xmin=0, xmax=100, ymin=0, ymax=10, fill="#E6DBB4", color="none")
for i, (sign, label, value) in enumerate(ROWS):
    y = 55 - i * 10
    bold = "bold" if sign == "=" else "normal"
    q += annotate("text", x=3, y=y, label=sign or " ", size=12, color=NAVY, ha="left", family=FONT, fontweight="bold")
    q += annotate("text", x=11, y=y, label=label, size=11.5, color=INK, ha="left", family=FONT, fontweight=bold)
    q += annotate("text", x=97, y=y, label=value, size=12, color=INK, ha="right", family=FONT, fontweight="bold")
q.save(os.path.join(ROOT, "簡報", "figs", "sam_formula_side.png"), dpi=300, transparent=True, verbose=False)

# 只寫公式、不放數字的窄版（3.3 × 1.62 吋）
TERMS = [("=", "15–64 歲人口"), ("×", "用過小說平台的比例"), ("×", "每人一年花費"), ("×", "校正係數（問卷金額偏高）"), ("×", "網路小說占比")]
f = ggplot(pd.DataFrame({"x": [0], "y": [0]}), aes("x", "y")) + theme_void() + theme(figure_size=(3.3, 1.62), plot_margin=0)
f += coord_cartesian(xlim=(0, 100), ylim=(0, 60), expand=False)
f += annotate("rect", xmin=0, xmax=100, ymin=50, ymax=60, fill="#E6DBB4", color="none")
f += annotate("text", x=3, y=55, label="網路小說市場（SAM）", size=12, color=INK, ha="left", family=FONT, fontweight="bold")
for i, (sign, label) in enumerate(TERMS):
    y = 45 - i * 10
    f += annotate("text", x=3, y=y, label=sign, size=12, color=NAVY, ha="left", family=FONT, fontweight="bold")
    f += annotate("text", x=11, y=y, label=label, size=11.5, color=INK, ha="left", family=FONT)
f.save(os.path.join(ROOT, "簡報", "figs", "sam_formula_text.png"), dpi=300, transparent=True, verbose=False)
