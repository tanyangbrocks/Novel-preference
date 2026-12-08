"""上台用三面向簡報 1.3：讀者一頁、商業兩頁（市場與敏感度）、網路討論一頁。沒有封面與結尾。

四張圖都是投影用版本（字較大），報告的圖不動。每頁：標題寫結論、左邊圖、右欄寫想知道什麼／資料來源／限制與預設。
門檻線＝精簡成本在取得 5% 時損益兩平所需的市場規模（成本不含作者補貼）。
輸出：簡報/三面向_v1.3.pptx、簡報/figs/three_*.png（已存在時加 --force 覆蓋）。
"""
import contextlib
import importlib
import io
import os
import sys

import numpy as np
import pandas as pd
from PIL import Image
from plotnine import (aes, annotate, coord_flip, element_blank, element_text, facet_grid, geom_col, geom_errorbar,
                      geom_hline, geom_label, geom_point, geom_rect, geom_segment, geom_text, geom_vline, ggplot, labs,
                      scale_color_manual, scale_fill_identity, scale_fill_manual, scale_x_continuous,
                      scale_x_discrete, scale_y_continuous, theme, theme_minimal)
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8")
FIG = os.path.join(ROOT, "簡報", "figs")
OUT = os.path.join(ROOT, "簡報", "三面向_v1.3.pptx")
FONT = "Microsoft JhengHei"
GOLD, GRAY, PALE, ORANGE, INKHEX = "#7E6725", "#9a958a", "#d8cda6", "#d96c2c", "#1f1c14"
INK, SUB, ACC = RGBColor(0x1F, 0x1C, 0x14), RGBColor(0x5F, 0x56, 0x38), RGBColor(0x7E, 0x67, 0x25)
if os.path.exists(OUT) and "--force" not in sys.argv:
    sys.exit("檔案已存在，加 --force 覆蓋")


def quiet(name):
    with contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")):
        return importlib.import_module(name)


M, C, MC = quiet("d_market_estimate"), quiet("d_cost_bottom_up"), quiet("d_monte_carlo")


def base_theme(**kw):
    return theme_minimal(base_family=FONT, base_size=17) + theme(
        figure_size=(9, 5.8), panel_grid_minor=element_blank(), **kw)


def save(p, name):
    p.save(os.path.join(FIG, name), dpi=200, verbose=False)


# 1 啞鈴圖（類型與生活題材，各區加平均虛線）
raw = pd.read_csv(os.path.join(ROOT, "面向", "A_讀者偏好與消費", "A_臺灣與非臺灣題材_20261207.csv"))
d = raw[raw["類別"].isin(["類型題材", "生活題材"])].copy()
d["類別"] = pd.Categorical(d["類別"], ["類型題材", "生活題材"])
d["題材"] = pd.Categorical(d["題材"], list(d["題材"])[::-1], ordered=True)
d["左"], d["右"] = d[["臺灣", "非臺灣"]].min(axis=1), d[["臺灣", "非臺灣"]].max(axis=1)
d["左標"], d["右標"] = d["左"].astype(str) + "%", d["右"].astype(str) + "%"
pts = d.melt(id_vars=["類別", "題材"], value_vars=["臺灣", "非臺灣"], var_name="作品", value_name="值")
mean = d.groupby("類別", observed=True)[["臺灣", "非臺灣"]].mean().reset_index().melt(id_vars="類別", var_name="作品", value_name="值")
print(mean.to_string(index=False))
save(ggplot(d, aes(y="題材"))
     + geom_vline(mean, aes(xintercept="值", color="作品"), linetype="dashed", size=0.9, alpha=0.7, show_legend=False)
     + geom_segment(aes(x="左", xend="右", yend="題材"), color=PALE, size=3.5)
     + geom_point(pts, aes(x="值", color="作品"), size=5.5)
     + geom_label(aes(x="左", label="左標"), nudge_x=-3.4, size=13, color=INKHEX, fill="white", label_size=0, label_padding=0.1)
     + geom_label(aes(x="右", label="右標"), nudge_x=3.4, size=13, color=INKHEX, fill="white", label_size=0, label_padding=0.1)
     + facet_grid("類別 ~ .", scales="free_y", space="free_y")
     + scale_x_continuous(limits=(34, 96), breaks=[40, 50, 60, 70, 80, 90], labels=lambda v: [f"{a:.0f}%" for a in v])
     + scale_color_manual(values={"臺灣": ORANGE, "非臺灣": "#2e5c8a"}, breaks=["臺灣", "非臺灣"], labels=["讀臺灣作品", "讀非臺灣作品"])
     + labs(x="該題材讀者中的比例（虛線：該區平均）", y="", color="")
     + base_theme(legend_position="top", panel_grid_major_y=element_blank(), strip_text_y=element_text(size=15, color=GOLD)),
     "three_1_genre.png")

# 2 市場直方圖（加損益兩平門檻）
net = 0.30 - C.PAY_FEE
need = C.res["精簡"]["total"] / (net * 0.05) / 1e8
sam = MC.sam / 1e8
lo, med, hi = np.percentile(sam, [5, 50, 95])
below = float((sam < need).mean())
print(f"門檻 {need:.2f} 億；中位數 {med:.2f}；低於門檻 {below:.0%}")
h, e = np.histogram(sam, bins=40, range=(0.5, 7.0))
hist = pd.DataFrame({"x": (e[:-1] + e[1:]) / 2, "y": h / len(sam) * 100})
hist["色"] = np.where(hist["x"] < need, ORANGE, GOLD)
top = hist["y"].max()
save(ggplot(hist, aes("x", "y", fill="色")) + geom_col(width=(e[1] - e[0]) * 0.92) + scale_fill_identity()
     + geom_vline(xintercept=need, size=1.3, linetype="dashed")
     + annotate("text", x=need - 0.12, y=top * 1.12, label=f"打平需要 {need:.1f} 億", ha="right", size=15, family=FONT)
     + annotate("text", x=1.0, y=top * 0.75, label=f"不足\n約 {below:.0%}", color=ORANGE, ha="center", size=15, family=FONT)
     + annotate("text", x=5.4, y=top * 0.6, label=f"中位數 {med:.1f} 億\n90% 區間\n{lo:.1f} 至 {hi:.1f} 億", color=GOLD, ha="center", size=15, family=FONT)
     + scale_x_continuous(breaks=list(range(1, 8)))
     + scale_y_continuous(limits=(0, top * 1.2))
     + labs(x="網路小說年消費（億元）", y="模擬次數占比（%）") + base_theme(), "three_2_market.png")

# 3 龍捲風圖（加同一條門檻）
base = M.res["中"][2] / 1e8
span = {}
for key, level, v in M.sens:
    span.setdefault(key, {})[level] = v / 1e8
nm = {"users_share": "使用者占比", "monthly": "每月消費", "calib": "校正係數", "novel_share": "網路小說占比"}
order = sorted(span, key=lambda k: span[k]["高"] - span[k]["低"], reverse=True)
tor = pd.DataFrame([{"y": len(order) - i, "end": span[k][lv], "取值": f"取{lv}值"} for i, k in enumerate(order) for lv in ("低", "高")])
tor["xmin"], tor["xmax"] = np.minimum(tor["end"], base), np.maximum(tor["end"], base)
tor["ymin"], tor["ymax"] = tor["y"] - 0.34, tor["y"] + 0.34
tor["位"] = tor["end"] + np.where(tor["end"] < base, -0.25, 0.25)
tor["標"] = tor["end"].map("{:.1f}".format)
print("低值低於門檻的參數數：", sum(span[k]["低"] < need for k in order))
save(ggplot(tor) + geom_rect(aes(xmin="xmin", xmax="xmax", ymin="ymin", ymax="ymax", fill="取值"))
     + geom_text(aes("位", "y", label="標"), size=14) + geom_vline(xintercept=need, linetype="dashed", size=1.3)
     + annotate("text", x=need + 0.08, y=len(order) + 0.65, label=f"打平需要 {need:.1f} 億", ha="left", size=14, family=FONT)
     + scale_fill_manual(values={"取低值": "#c4c4c0", "取高值": ORANGE})
     + scale_y_continuous(breaks=list(range(1, len(order) + 1)), labels=[nm[k] for k in order][::-1], limits=(0.5, len(order) + 0.9))
     + scale_x_continuous(limits=(1.0, 5.3), breaks=[1, 2, 3, 4, 5])
     + labs(x=f"只改一個參數時的市場規模（億元；中值 {base:.1f}）", y="", fill="")
     + base_theme(legend_position="top"), "three_3_tornado.png")

# 4 期待：散布圖（普遍程度 × 則數），半透明、中位數線、每串平均則數參考線
ex = pd.read_csv(os.path.join(ROOT, "data_processed", "e_expectations_fine.csv"), encoding="utf-8-sig")
ex = ex[ex["臺灣"] & ~ex["期待"].str.startswith("籠統")]
pt = ex.groupby("期待").agg(則=("列號", "nunique"), 串=("討論串", "nunique")).reset_index()
mx, my = float(pt["串"].median()), float(pt["則"].median())
print(len(pt), "類；中位數", mx, my)
print(pt.sort_values(["串", "則"], ascending=False).to_string(index=False))
# 標籤：（文字, 點x, 點y, 標籤x, 標籤y, 對齊）
LAB = [("有足夠讀者", "有足夠多的讀者", 0.18, 0, "left"), ("維生收入", "收入夠作者維生", 0.2, 0.15, "left"),
       ("持續改版", "持續改版、不擺爛", -0.2, 0.2, "right"), ("介面好用", "介面好用、註冊容易、少廣告", 0.18, 0, "left"),
       ("讀者連得上", "讀者連得上（不被封鎖）", -0.2, 0, "right"), ("內容尺度自由", "內容尺度自由", -0.2, 0.25, "right"),
       ("資金能撐住", "有資金、能長期經營不倒", 0.18, 0.25, "left"), ("讀者互動", "讀者回饋與互動", 0.18, 0.35, "left"),
       ("打賞分潤管道", "有打賞、分潤、提領的管道", 0.0, -1.75, "center"), ("跨境匯款", "跨境匯款能到作者手上", -0.2, 0.2, "right"),
       ("版權、防盜版", "版權不被買斷或轉讓", -0.18, 0, "right")]
lab = pd.DataFrame([{"標": t, "x": float(pt.loc[pt["期待"] == k, "串"].iloc[0]) + dx, "y": float(pt.loc[pt["期待"] == k, "則"].iloc[0]) + dy, "ha": h}
                    for t, k, dx, dy, h in LAB])
p4 = (ggplot(pt, aes("串", "則"))
      + geom_vline(xintercept=mx, linetype="dashed", color=GRAY) + geom_hline(yintercept=my, linetype="dashed", color=GRAY)
      + annotate("segment", x=0.8, y=0.8, xend=10.3, yend=10.3, color=PALE, size=1)
      + annotate("segment", x=0.8, y=2.4, xend=6.9, yend=20.7, color=PALE, size=1)
      + annotate("text", x=10.2, y=11.0, label="每串 1 則", ha="right", size=11, color=GOLD, family=FONT)
      + annotate("text", x=6.9, y=21.4, label="每串 3 則", ha="center", size=11, color=GOLD, family=FONT)
      + annotate("text", x=1.0, y=21.4, label="少數串集中", ha="left", size=13, color=ORANGE, family=FONT)
      + annotate("text", x=10.4, y=21.4, label="普遍", ha="right", size=13, color=ORANGE, family=FONT)
      + geom_point(size=7, alpha=0.45, color=GOLD, stroke=0))
for r in lab.itertuples():
    p4 = p4 + annotate("text", x=r.x, y=r.y, label=r.標, ha=r.ha, size=12.5, color=INKHEX, family=FONT)
save(p4 + scale_x_continuous(limits=(0.5, 10.5), breaks=list(range(1, 11)))
     + scale_y_continuous(limits=(0, 22), breaks=[0, 5, 10, 15, 20])
     + labs(x="提到它的討論串數（愈右愈普遍）", y="留言則數") + base_theme(), "three_4_expect.png")

PAGES = [
    ("臺灣人有讀臺灣的類型作品，但非臺灣讀得更多", "three_1_genre.png",
     "臺灣人讀不讀臺灣的類型作品？", "2022 年跨域閱聽調查，15 至 49 歲，2,000 人",
     ["題材比例含漫畫，不能直接代表小說", "漫畫的落差遠大於文字作品"]),
    ("網路小說市場約數億元，剛好卡在打平門檻上", "three_2_market.png",
     "網路小說市場有多大？", "戶籍人口、官方調查、文化部資料推估",
     ["網路小說占比、校正係數是假設", "門檻：3 人團隊、取得 5%、不含作者補貼"]),
    ("最大的不確定是沒有資料的「網路小說占比」", "three_3_tornado.png",
     "市場估計最怕哪個假設猜錯？", "同上一頁；一次只改一個參數，其餘固定中值",
     ["參數高低範圍由研究者設定"]),
    ("期待很多樣，最普遍的是有讀者、介面好用、撐得下去", "three_4_expect.png",
     "讀者和創作者對小說平台有什麼期待？", "PTT 針對臺灣平台、有期待的 186 則，23 串",
     ["一點是一種期待，顏色愈深代表重疊", "虛線是兩軸中位數", "AI 單一判讀，尚未人工核對"]),
]


def text(slide, x, y, w_, h_, lines, size, color=INK, bold=False, gap=6):
    tf = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w_), Inches(h_)).text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines if isinstance(lines, list) else [lines]):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.space_after = Pt(gap)
        run = para.add_run()
        run.text = line
        run.font.size, run.font.bold, run.font.name = Pt(size), bold, FONT
        run.font.color.rgb = color
        rpr = run._r.get_or_add_rPr()
        ea = rpr.makeelement(qn("a:ea"), {})
        ea.set("typeface", FONT)
        rpr.append(ea)


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
for title, fig, question, source, limits in PAGES:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    text(s, 0.5, 0.35, 12.4, 0.8, title, 30, INK, True)
    path = os.path.join(FIG, fig)
    wpx, hpx = Image.open(path).size
    k = min(9.0 / wpx, 5.85 / hpx)
    s.shapes.add_picture(path, Inches(0.4 + (9.0 - wpx * k) / 2), Inches(1.4 + (5.85 - hpx * k) / 2), Inches(wpx * k), Inches(hpx * k))
    x = 9.75
    text(s, x, 1.65, 3.2, 0.4, "想知道什麼", 16, ACC, True)
    text(s, x, 2.1, 3.2, 1.1, question, 20)
    text(s, x, 3.45, 3.2, 0.4, "資料來源", 16, ACC, True)
    text(s, x, 3.9, 3.2, 1.0, source, 16, SUB)
    text(s, x, 5.1, 3.2, 0.4, "限制與預設", 16, ACC, True)
    text(s, x, 5.55, 3.2, 1.7, limits, 16, SUB)
prs.save(OUT)
print("輸出", OUT)
