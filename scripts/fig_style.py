"""圖的共同樣式（plotnine，ggplot2 語法）。仿課堂 EDA 講義的風格：白底、theme_classic、克制配色（灰階加一個主色）。
所有 figN 腳本 import 這個檔，確保字型、底色與配色一致。
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from plotnine import theme, theme_classic, element_text, element_blank, element_line, element_rect

FONT = "Microsoft JhengHei"
MAIN = "#2F5D8A"      # 主色：深藍
ACCENT = "#E07B39"    # 強調色：橘（只用在需要對照的第二個色）
GRAY = "#BDBDBD"      # 中灰
LIGHT = "#EDEDED"     # 淺灰（沒有／未談）
DARK = "#4D4D4D"      # 深灰文字

plt.rcParams["font.sans-serif"] = [FONT, "PMingLiU", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False


def theme_report(size=(10, 6)):
    return theme_classic(base_size=11, base_family=FONT) + theme(
        figure_size=size,
        text=element_text(family=FONT, color="#222222"),
        plot_title=element_text(size=13, ha="left", weight="bold"),
        plot_caption=element_text(size=8, color=DARK, ha="left"),
        axis_title=element_text(size=10, color=DARK),
        axis_text=element_text(size=9),
        strip_background=element_blank(),
        strip_text=element_text(size=10, weight="bold", ha="left"),
        panel_background=element_rect(fill="white"),
        plot_background=element_rect(fill="white", color="white"),
        legend_title=element_blank(),
        legend_position="bottom",
    )
