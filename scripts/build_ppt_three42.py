"""上台用三面向簡報 2.8：讀者一頁、商業兩頁（市場與敏感度）、網路討論一頁。沒有封面與結尾。

四張圖都是投影用版本（字較大），報告的圖不動。每頁：標題寫結論、左邊圖、右欄寫想知道什麼／資料來源／限制與預設。
市場頁只講市場：SAM 分布圖、SOM（取 5%）分布曲線與 TAM／SAM／SOM 三格，不放成本與打平。
輸出：簡報/三面向_v4.2.pptx、簡報/figs/three_*.png（已存在時加 --force 覆蓋）。
"""
import contextlib
import importlib
import io
import os
import sys

import numpy as np
import pandas as pd
from matplotlib.patheffects import withStroke
from PIL import Image
from plotnine import (scale_y_discrete, aes, annotate, coord_flip, element_blank, element_text, facet_grid, geom_col, geom_errorbar,
                      geom_area, geom_hline, geom_label, geom_line, geom_point, geom_rect, geom_segment, geom_text, geom_vline, ggplot, labs,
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
OUT = os.path.join(ROOT, "簡報", "三面向_v4.2.pptx")
FONT = "Microsoft JhengHei"
GOLD, GRAY, PALE, ORANGE, INKHEX = "#7E6725", "#9a958a", "#d8cda6", "#d96c2c", "#1f1c14"
INK, SUB, ACC = RGBColor(0x1F, 0x1C, 0x14), RGBColor(0x3F, 0x38, 0x22), RGBColor(0x7E, 0x67, 0x25)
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
# 平均文字放在既有各列的空白處（題材列, x 位置），以顏色對應虛線
SPOT = {("類型題材", "臺灣"): ("校園青春成長", 53, "right"), ("類型題材", "非臺灣"): ("校園青春成長", 83, "left"),
        ("生活題材", "非臺灣"): ("心靈治癒勵志", 57, "right"), ("生活題材", "臺灣"): ("心靈治癒勵志", 83, "left")}
spot = [SPOT[(k, w)] for k, w in zip(mean["類別"], mean["作品"])]
mean["題材"] = pd.Categorical([v[0] for v in spot], d["題材"].cat.categories, ordered=True)
mean["類別"] = pd.Categorical(mean["類別"], ["類型題材", "生活題材"])
mean["位"], mean["齊"] = [v[1] for v in spot], [v[2] for v in spot]
mean["字"] = [f"平均 {v:.0f}%" for v in mean["值"]]
ZONE = {"類型題材": "娛樂題材", "生活題材": "生活題材"}
d["類別"] = d["類別"].cat.rename_categories(ZONE)
mean["類別"] = mean["類別"].cat.rename_categories(ZONE)
pts["類別"] = pts["類別"].cat.rename_categories(ZONE)
save(ggplot(d, aes(y="題材"))
     + geom_vline(mean, aes(xintercept="值", color="作品"), linetype="dashed", size=0.9, alpha=0.7, show_legend=False)
     + geom_segment(aes(x="左", xend="右", yend="題材"), color=PALE, size=3.5)
     + geom_point(pts, aes(x="值", color="作品"), size=5.5)
     + geom_label(aes(x="左", label="左標"), nudge_x=-3.4, size=13, color=INKHEX, fill="white", label_size=0, label_padding=0.1)
     + geom_label(aes(x="右", label="右標"), nudge_x=3.4, size=13, color=INKHEX, fill="white", label_size=0, label_padding=0.1)
     + geom_text(mean[mean["齊"] == "left"], aes(x="位", y="題材", label="字", color="作品"), ha="left", size=11, family=FONT, show_legend=False)
     + geom_text(mean[mean["齊"] == "right"], aes(x="位", y="題材", label="字", color="作品"), ha="right", size=11, family=FONT, show_legend=False)
     + facet_grid("類別 ~ .", scales="free_y", space="free_y")
     + scale_x_continuous(limits=(34, 96), breaks=[40, 50, 60, 70, 80, 90], labels=lambda v: [f"{a:.0f}%" for a in v])
     + scale_color_manual(values={"臺灣": ORANGE, "非臺灣": "#2e5c8a"}, breaks=["臺灣", "非臺灣"], labels=["讀臺灣作品", "讀非臺灣作品"])
     + labs(x="", y="", color="")
     + base_theme(legend_position="top", panel_grid_major_y=element_blank(), strip_text_y=element_text(size=15, color=GOLD)),
     "three_1_genre.png")

# 2 市場：SAM 直方圖
net = 0.30 - C.PAY_FEE
sam = MC.sam / 1e8
lo, med, hi = np.percentile(sam, [5, 50, 95])
h, e = np.histogram(sam, bins=80, range=(0.5, 7.0))
hist = pd.DataFrame({"x": (e[:-1] + e[1:]) / 2, "y": h})
hist["色"] = np.where((hist["x"] >= lo) & (hist["x"] <= hi), GOLD, PALE)
top = h.max()
save(ggplot(hist, aes("x", "y", fill="色")) + geom_col(width=(e[1] - e[0]) * 0.85) + scale_fill_identity()
     + annotate("segment", x=[med, med], xend=[med, med], y=[0, top * 0.43], yend=[top * 0.21, top * 1.1], linetype="dashed", size=1, color=INKHEX)
     + annotate("text", x=med - 0.1, y=top * 1.06, label=f"中位數 {med:.1f} 億", color=INKHEX, size=13, family=FONT, ha="right")
     + annotate("segment", x=[lo, hi], xend=[lo, hi], y=0, yend=top * 0.55, size=1, color=INKHEX)
     + annotate("text", x=(lo + hi) / 2 + 0.12, y=top * 0.32, label="90%", color="white", size=30, family="Arial", fontweight="black",
                path_effects=[withStroke(linewidth=7, foreground="#D96C2C")])
     + annotate("text", x=lo - 0.06, y=top * 0.55, label=f"{lo:.1f} 億", color=INKHEX, size=14, family=FONT, ha="right")
     + annotate("text", x=hi + 0.06, y=top * 0.55, label=f"{hi:.1f} 億", color=INKHEX, size=14, family=FONT, ha="left")
     + annotate("text", x=med + 0.1, y=top * 1.06, label=f"最高 {top:,} 次", color=INKHEX, size=13, family=FONT, ha="left")
     + scale_y_continuous(breaks=list(range(0, int(top) + 1, 500)), labels=lambda v: [f"{int(i):,}" for i in v], limits=(0, top * 1.1))
     + scale_x_continuous(breaks=list(range(1, 8)))
     + labs(x="網路小說年消費 SAM（億元）", y="模擬次數（共 50,000 次）") + base_theme()
     + theme(figure_size=(9, 4.8), axis_text_y=element_text(size=12)), "three_2_market.png")

# 3 龍捲風圖（標出各參數範圍）
base = M.res["中"][2] / 1e8
span = {}
for key, level, v in M.sens:
    span.setdefault(key, {})[level] = v / 1e8
nm = {"users_share": "使用者占比", "monthly": "每月消費", "calib": "校正係數", "novel_share": "網路小說占比"}
rng_txt = {"users_share": f"{M.SC['users_share'][0]:.1%}–{M.SC['users_share'][2]:.1%}", "monthly": f"{M.SC['monthly'][0]:.0f}–{M.SC['monthly'][2]:.0f} 元",
           "calib": "0.17–0.24", "novel_share": "20%–60%（無直接資料）"}
order = sorted(span, key=lambda k: span[k]["高"] - span[k]["低"], reverse=True)
tor = pd.DataFrame([{"y": len(order) - i, "end": span[k][lv], "取值": f"取{lv}值"} for i, k in enumerate(order) for lv in ("低", "高")])
tor["xmin"], tor["xmax"] = np.minimum(tor["end"], base), np.maximum(tor["end"], base)
tor["ymin"], tor["ymax"] = tor["y"] - 0.34, tor["y"] + 0.34
tor["位"] = tor["end"] + np.where(tor["end"] < base, -0.25, 0.25)
tor["標"] = tor["end"].map("{:.1f}".format)
save(ggplot(tor) + geom_rect(aes(xmin="xmin", xmax="xmax", ymin="ymin", ymax="ymax", fill="取值"))
     + geom_text(aes("位", "y", label="標"), size=14) + geom_vline(xintercept=base, linetype="dashed", size=1.1)
     + scale_fill_manual(values={"取低值": "#c4c4c0", "取高值": GOLD})
     + scale_y_continuous(breaks=list(range(1, len(order) + 1)), labels=[f"{nm[k]}\n{rng_txt[k]}" for k in order][::-1], limits=(0.5, len(order) + 0.5))
     + scale_x_continuous(limits=(1.0, 5.3), breaks=[1, 2, 3, 4, 5])
     + labs(x=f"只改一個參數時的市場規模（億元；中值 {base:.1f}）", y="", fill="")
     + base_theme(legend_position="top"), "three_3_tornado.png")

# 4 期待：一點是一則留言提到的一項期待；橫軸為兩級投入分數（e_engagement.py）
ex = pd.read_csv(os.path.join(ROOT, "data_processed", "e_expectations_fine.csv"), encoding="utf-8-sig")
ex = ex[ex["臺灣"] & ~ex["期待"].str.startswith("籠統")]
sc = pd.read_csv(os.path.join(ROOT, "data_processed", "e_engagement.csv"), encoding="utf-8-sig")
cr = pd.read_csv(os.path.join(ROOT, "data_processed", "e_creator_longform.csv"), encoding="utf-8-sig")
base = float(pd.concat([sc["分數"], cr.drop_duplicates("作者")["分數"]]).mean())
m = ex.merge(sc[["列號", "分數", "組"]], on="列號")
cnt = m.groupby("期待")["列號"].nunique().sort_values(ascending=False)
# 重要性＝缺了會怎樣＋與研究目標的關係（AI 依使用者同意的標準給分，1 至 3，未核對）＋多少人提（10 則以上 3、5 至 9 則 2、4 則以下 1）
IMP = {  # 期待: (缺了會怎樣, 與臺灣平台的關係)
    "有足夠多的讀者": (3, 3), "收入夠作者維生": (3, 3), "持續改版、不擺爛": (2, 3), "介面好用、註冊容易、少廣告": (2, 3),
    "讀者連得上（不被封鎖）": (3, 1), "內容尺度自由": (2, 2), "跨境匯款能到作者手上": (3, 1), "讀者回饋與互動": (2, 3),
    "作品數量多": (3, 3), "作品品質好": (3, 3), "合約條款公平": (3, 3), "版權不被買斷或轉讓": (3, 3), "有資金、能長期經營不倒": (3, 3),
    "防盜版": (2, 3), "有打賞、分潤、提領的管道": (3, 3), "作者免審查、身分安全": (3, 1), "翻譯、外銷": (1, 2),
    "讀者付款方便（小額支付）": (3, 3), "作品有曝光、被宣傳": (3, 3), "保底、稿費有保障不倒帳": (2, 3), "更新穩定、寫到完結": (2, 3),
    "比賽的授權條件合理": (2, 3), "題材多元": (2, 3), "改編影視、遊戲": (1, 3), "比賽徵文": (1, 3), "價格合理、可免費試閱": (2, 3),
    "推薦與找書機制": (2, 3), "制度與排名透明": (2, 3), "編輯指導培養": (1, 3), "改編收益分給作者": (2, 3),
}
total = {k: sum(IMP[k]) + (3 if v >= 10 else 2 if v >= 5 else 1) for k, v in cnt.items()}
cnt = cnt.loc[sorted(cnt.index, key=lambda k: (-total[k], -cnt[k]))]
pd.DataFrame([{"期待": k, "缺了會怎樣": IMP[k][0], "與臺灣平台的關係": IMP[k][1], "則數": int(v), "重要性": total[k]} for k, v in cnt.items()]
             ).to_csv(os.path.join(ROOT, "面向", "E_網路討論", "E_期待重要性排序_20261208.csv"), index=False, encoding="utf-8-sig")
SHORT = {"介面好用、註冊容易、少廣告": "介面好用", "讀者連得上（不被封鎖）": "讀者連得上", "有資金、能長期經營不倒": "有資金能撐住",
         "有打賞、分潤、提領的管道": "打賞分潤管道", "讀者付款方便（小額支付）": "小額支付", "保底、稿費有保障不倒帳": "保底不倒帳",
         "跨境匯款能到作者手上": "跨境匯款", "持續改版、不擺爛": "持續改版", "價格合理、可免費試閱": "價格與試閱"}
# 依這項期待主要關係到誰分區（不是留言者身分，留言認不出身分）
READER = {"持續改版、不擺爛", "介面好用、註冊容易、少廣告", "作品數量多", "作品品質好", "讀者付款方便（小額支付）", "讀者連得上（不被封鎖）",
          "題材多元", "更新穩定、寫到完結", "價格合理、可免費試閱", "推薦與找書機制"}
cnt = cnt.loc[sorted(cnt.index, key=lambda k: (k in READER, -total[k], -cnt[k]))]
name = {k: f"{SHORT.get(k, k)}  {v}則" for k, v in cnt.items()}
order = [name[k] for k in cnt.index][::-1]
rng = np.random.default_rng(2026)
n_reader = sum(k in READER for k in cnt.index)
# 讀者區在下，創作者區在上，中間留一格
pos = {n: (i + 1 if i < n_reader else i + 2) for i, n in enumerate(order)}
m["y"] = m["期待"].map(name).map(pos) + rng.uniform(-0.28, 0.28, len(m))
m["x"] = m["分數"] + rng.uniform(-0.28, 0.28, len(m))
# 具名創作者長文：一位一類一點
cr = cr[cr["期待"].isin(name)].copy()
cr["y"] = cr["期待"].map(name).map(pos) + rng.uniform(-0.28, 0.28, len(cr))
cr["x"] = cr["分數"] + rng.uniform(-0.28, 0.28, len(cr))
print("創作者點", len(cr), "位", cr["作者"].nunique(), "範圍", round(cr["分數"].min(), 1), round(cr["分數"].max(), 1))
# 虛線為同一批點的平均
from e_adjusted_means import overall
base = float(overall)
print("點數", len(m), "讀者類", n_reader, "創作者類", len(order) - n_reader)
top = len(order) + 1
# 要講的幾項名稱加粗，其餘淡掉（順序與座標由下而上一致）
KEY = {name[k] for k in ("有足夠多的讀者", "收入夠作者維生", "持續改版、不擺爛", "介面好用、註冊容易、少廣告", "讀者連得上（不被封鎖）")}
lab = pd.DataFrame({"x": 0.25, "y": [pos[n] for n in order], "名": order, "重點": [n in KEY for n in order]})
p4 = (ggplot(m, aes("x", "y"))
      + geom_vline(xintercept=base, linetype="dashed", color=GRAY)
      + geom_text(lab[lab["重點"]], aes("x", "y", label="名"), ha="right", size=10, color=INKHEX, fontweight="bold", family=FONT)
      + geom_text(lab[~lab["重點"]], aes("x", "y", label="名"), ha="right", size=10, color="#8f897d", family=FONT)
      + annotate("text", x=-3.9, y=[(n_reader + 2 + top) / 2, (1 + n_reader) / 2], label=["創作者的期待", "讀者的期待"], angle=90, color=ORANGE, size=15, fontweight="bold", family=FONT)
      + geom_point(m[m["組"] == "短"], size=3.6, alpha=0.4, color=GOLD, stroke=0)
      + geom_point(m[m["組"] == "長"], size=3.8, alpha=0.6, color="#4f7a3a", stroke=0)
      + geom_point(cr, shape="D", size=3.6, alpha=0.55, color="#2e5c8a", stroke=0)
      + scale_y_continuous(limits=(0.4, top + 1.4))
      + scale_x_continuous(breaks=list(range(1, 11)), limits=(-4.3, 10.4))
      + labs(x="投入分數 1 至 10", y="")
      + annotate("text", x=base + 0.08, y=top + 1.05, label=f"平均 {base:.1f}", ha="left", color="#6f6a5e", size=11, family=FONT)
      + theme_minimal(base_family=FONT, base_size=14)
      + theme(figure_size=(9, 6.6), panel_grid_minor=element_blank(), panel_grid_major_y=element_blank(),
              axis_text_y=element_blank()))
save(p4, "three_4_engage.png")

PAGES = [
    ("臺灣人有讀臺灣的類型作品，但非臺灣讀得更多", "three_1_genre.png",
     "臺灣人讀不讀臺灣的類型作品？", "2022 年跨域閱聽調查，15 至 49 歲網路問卷 2,000 人；22 個題材中取 12 個",
     ["題材比例含漫畫，不能直接代表小說", "漫畫 22% 對 49%，文學 39% 對 40%", "樣本排除只接觸圖書的人"]),
    ("網路小說市場約 3 億元", "three_2_market.png",
     "網路小說市場有多大？", "戶籍人口、官方調查、文化部資料推估",
     ["網路小說占比為間接推估", "5% 為假設（進入順序法則約 5.7%）", "三者都是讀者的年消費額"]),
    ("最大的不確定是沒有資料的「網路小說占比」", "three_3_tornado.png",
     "市場估計最怕哪個假設猜錯？", "同上一頁；一次只改一個參數，其餘固定中值",
     ["高低範圍依調查或研究者設定"]),
    ("創作者最要讀者與收入；讀者要持續改版、好用又連得上", "three_4_engage.png",
     "讀者和創作者對小說平台有什麼期待？", "PTT 針對臺灣平台、有具體期待的 174 則（金點為 40 字內、綠點為長文），另加具名創作者 13 位（藍菱形）",
     ["投入程度各類無顯著差異，看則數", "名稱後為 PTT 則數", "分類與評分含 AI 判斷，未核對"]),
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
    if fig == "three_2_market.png":
        s.shapes.add_picture(path, Inches(0.4), Inches(1.2), Inches(9.0), Inches(9.0 * hpx / wpx))
    else:
        k = min(9.0 / wpx, 5.85 / hpx)
        s.shapes.add_picture(path, Inches(0.4 + (9.0 - wpx * k) / 2), Inches(1.3 + (5.85 - hpx * k) / 2), Inches(wpx * k), Inches(hpx * k))
    if fig == "three_2_market.png":
        boxes = [("TAM　整個電子圖書消費", f"約 {M.res['中'][1] / 1e8:.0f} 億元"),
                 ("SAM　網路小說（圖）", f"約 {M.res['中'][2] / 1e8:.1f} 億元"),
                 ("SOM　新平台可取得（5%）", "約 1,500 萬元")]
        for i, (head, value) in enumerate(boxes):
            bx = 0.5 + i * 3.02
            r = s.shapes.add_shape(1, Inches(bx), Inches(6.12), Inches(2.88), Inches(1.05))
            r.fill.solid()
            r.fill.fore_color.rgb = RGBColor(0xF3, 0xEE, 0xDC) if i != 1 else RGBColor(0xE6, 0xDB, 0xB4)
            r.line.fill.background()
            text(s, bx + 0.08, 6.18, 2.75, 0.35, head, 13, ACC, True, 0)
            text(s, bx + 0.08, 6.55, 2.75, 0.5, value, 22, INK, True, 0)
    x = 9.75
    text(s, x, 1.65, 3.2, 0.4, "想知道什麼", 16, ACC, True)
    text(s, x, 2.1, 3.2, 1.1, question, 20)
    text(s, x, 3.45, 3.2, 0.4, "資料來源", 16, ACC, True)
    text(s, x, 3.9, 3.2, 1.0, source, 16, SUB)
    text(s, x, 5.1, 3.2, 0.4, "限制與預設", 16, ACC, True)
    text(s, x, 5.55, 3.2, 1.7, limits, 16, SUB)
# 第 5 頁：建議
s = prs.slides.add_slide(prs.slide_layouts[6])
text(s, 0.5, 0.35, 12.4, 0.8, "建議：分階段做，從小型原型開始", 30, INK, True)
cards = [("怎麼做", ["愛情、推理、奇幻", "選一到兩類", "做 6 個月原型", "每年成本約 400 萬元"]),
         ("靠什麼吸引人", ["作者曝光機會", "比賽獎金或保底", "分潤比照同業七成"]),
         ("做之前要確認", ["作者願不願意換平台", "讀者願不願意付費", "問卷與訪談"])]
for i, (head, lines) in enumerate(cards):
    bx = 0.5 + i * 4.16
    r = s.shapes.add_shape(1, Inches(bx), Inches(1.55), Inches(4.0), Inches(4.0))
    r.fill.solid()
    r.fill.fore_color.rgb = RGBColor(0xF3, 0xEE, 0xDC)
    r.line.fill.background()
    text(s, bx + 0.2, 1.8, 3.6, 0.6, head, 24, ACC, True, 0)
    text(s, bx + 0.2, 2.75, 3.6, 2.6, lines, 24, INK, False, 24)
r = s.shapes.add_shape(1, Inches(0.5), Inches(5.85), Inches(12.32), Inches(1.25))
r.fill.solid()
r.fill.fore_color.rgb = RGBColor(0xE6, 0xDB, 0xB4)
r.line.fill.background()
text(s, 0.7, 6.0, 12.0, 0.5, "打平需要拿到 4.8% 的市場，假設能拿到 5%", 24, INK, True, 0)
text(s, 0.7, 6.55, 12.0, 0.4, "幾乎沒有餘裕，成本再高就打不平", 18, SUB, False, 0)
prs.save(OUT)
print("輸出", OUT)
