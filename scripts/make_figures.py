"""產生圖 2、3、4、5（資料都來自專案內已整理的檔案；初稿，待核對）。
圖 2 創作者想法矩陣（研究者初判，來源 B 面向 CSV）；圖 3 平台功能四態；圖 4 商業關係圖；圖 6 E 主題與原因類別。
輸出 report/figures/fig{2,3,4,6}_*.png 與 面向/B_創作者想法/B_想法矩陣.csv
"""
import csv
import os
import collections
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
import sys
import pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
from fig_style import theme_report, MAIN, ACCENT, GRAY, LIGHT, DARK
from plotnine import (ggplot, aes, geom_tile, geom_col, geom_text, facet_wrap, coord_flip, labs, theme, element_text,
                      scale_fill_manual, scale_fill_identity, scale_x_discrete, scale_y_continuous, guides, guide_legend)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NL_ = chr(10)


def P(*a):
    return os.path.join(ROOT, *a)


plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "PMingLiU", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False



os.makedirs(P("report", "figures"), exist_ok=True)

# ---------------- 圖 2
THEMES = ["讀者規模與流量", "盜文", "稿酬與收益", "出版與簽約機會", "跨平台經營", "臺灣／非臺灣平台考量", "明確談『臺灣缺乏本土平台』"]
M = [
    ("W1 鬱兔", "網頁", [1, 1, 0, 0, 0, 0, 0]), ("W2 莫莫", "網頁", [1, 1, 0, 0, 1, 0, 0]),
    ("W3 小葉白筆", "網頁", [0, 0, 1, 0, 1, 0, 0]), ("W4 藏鏡人", "網頁", [0, 1, 0, 0, 0, 0, 0]),
    ("W5 曉潔", "網頁", [0, 1, 0, 0, 1, 0, 0]), ("W6 a262237", "網頁", [0, 0, 1, 1, 1, 0, 0]),
    ("W7 方然", "網頁", [0, 0, 0, 1, 1, 0, 0]), ("W8 Ms. Chen", "網頁", [0, 0, 1, 0, 1, 0, 0]),
    ("P1 PTT", "PTT", [1, 0, 1, 0, 0, 0, 0]), ("P2 PTT", "PTT", [1, 0, 1, 1, 0, 0, 0]),
    ("P3 PTT", "PTT", [0, 0, 0, 1, 0, 0, 0]), ("P4 PTT", "PTT", [0, 0, 0, 1, 0, 0, 0]),
    ("D1 若央", "Dcard", [1, 1, 1, 0, 1, 1, 0]), ("D2 又又的爸爸", "Dcard", [1, 0, 1, 1, 0, 1, 0]),
    ("D3 留言者", "Dcard", [1, 0, 0, 0, 0, 0, 0]),
    ("D4 嘎啦", "Dcard", [1, 0, 0, 0, 1, 0, 0]), ("D5 丹小雙", "Dcard", [1, 0, 0, 0, 1, 0, 0]),
    ("D6 留言者2025", "Dcard", [1, 0, 0, 0, 0, 0, 0]), ("D7 慕容紫煙", "Dcard", [1, 0, 0, 0, 0, 0, 0]),
    ("D8 莎菲娜", "Dcard", [0, 0, 0, 0, 1, 0, 0]),
    ("D9 沒有養貓", "Dcard", [0, 1, 1, 1, 0, 1, 0]), ("D10 中興發文者", "Dcard", [0, 0, 1, 0, 0, 1, 0]),
    ("N1 斑斕之野", "作者自述文", [0, 0, 1, 1, 1, 1, 0]), ("N2 Maggie媽", "作者自述文", [0, 0, 1, 1, 0, 0, 0]),
    ("N3 佐渡遼歌（原匿名）", "作者自述文", [0, 0, 0, 1, 1, 1, 0]),
    ("H1 夏目上將", "作者自述文", [1, 1, 0, 1, 0, 1, 0]), ("H6 懷觀夫婦", "媒體專訪", [0, 0, 1, 1, 0, 0, 0]),
    ("H7 午夜藍", "巴哈置頂串", [0, 0, 0, 1, 0, 0, 0]), ("H7 青虎醬", "巴哈置頂串", [0, 0, 0, 1, 0, 0, 0]),
]
with open(P("面向", "B_創作者想法", "B_想法矩陣.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["編號與來源", "來源類型"] + THEMES + ["備註"])
    for n, s, v in M:
        w.writerow([n, s] + v + ["研究者初判，依各筆改述重點；跨來源可能同一人；待核對"])
rows2 = []
for i, (n, src, v) in enumerate(M):
    for j, x in enumerate(v):
        rows2.append({"label": f"{n}（{src}）", "theme": THEMES[j], "val": "談到" if x else "未談"})
d2 = pd.DataFrame(rows2)
cnt = {t: sum(m[2][j] for m in M) for j, t in enumerate(THEMES)}
tl = [f"{t}" + NL_ + f"{cnt[t]}／{len(M)}" for t in THEMES]
d2["theme"] = pd.Categorical(d2["theme"].map(dict(zip(THEMES, tl))), categories=tl, ordered=True)
d2["label"] = pd.Categorical(d2["label"], categories=[f"{n}（{s_}）" for n, s_, _ in M][::-1], ordered=True)
p2 = (ggplot(d2, aes("theme", "label", fill="val"))
      + geom_tile(color="white", size=0.6)
      + scale_fill_manual(values={"談到": MAIN, "未談": LIGHT})
      + labs(title="圖 2　創作者公開說法談到哪些主題（至多 29 筆；研究者初判）", x="", y="",
             caption="最右欄 0／29：沒有任何一筆明確談「臺灣缺乏本土平台」。" + NL_ + "來源：網頁 8、PTT 4、Dcard 10、作者自述文 4、媒體專訪 1、巴哈置頂串 2；跨來源可能重複。" + NL_ + "公開說法偏向談盜文與稿酬，不代表全體創作者。")
      + theme_report((9.5, 11))
      + theme(axis_text_x=element_text(size=9, ha="right", rotation=30), legend_position="none",
              plot_caption=element_text(size=8, ha="left", linespacing=1.6, margin={"t": 10})))
p2.save(P("report", "figures", "fig2_creators.png"), dpi=160, verbose=False)

# ---------------- 圖 3
rows = []
for f in ("C_平台查核表.csv", "C_平台查核表_補充_海外_20261129.csv"):
    rows += list(csv.DictReader(open(P("面向", "C_平台供給與制度", f), encoding="utf-8-sig")))
norm = {"地區與語言": "地區"}
for r in rows:
    r["項目"] = norm.get(r["項目"], r["項目"])
want = ["POPO原創", "鏡文學", "CxC", "KadoKado", "Penana", "小説家になろう", "カクヨム", "Wattpad", "Tapas", "Inkitt", "Royal Road", "Webnovel／起點", "番茄小說", "晉江文學城"]
plats = [p for p in want if any(r["平台"] == p for r in rows)]
COMMON = ["營運公司", "地區", "免費閱讀", "付費方式", "行動裝置閱讀", "排行榜", "題材或標籤分類", "站內搜尋", "作者自行發表", "作者收費設定", "分潤或分成比例", "提領門檻", "徵文與出版機會", "改編或 IP 授權", "內容規範與成人內容", "客服管道"]
items = COMMON  # 只畫各平台共同的固定項目；平台專屬項目留在查核表 CSV
COL = {"已確認提供": MAIN, "已確認未提供": ACCENT, "資訊不足": GRAY, "不適用": DARK, "未查": "white"}
st = {(r["平台"], r["項目"]): r["狀態"] for r in rows}
rows3 = [{"platform": p_, "item": it, "state": st.get((p_, it), "未查")} for it in items for p_ in plats]
d3 = pd.DataFrame(rows3)
d3["platform"] = pd.Categorical(d3["platform"], categories=plats, ordered=True)
d3["item"] = pd.Categorical(d3["item"], categories=items[::-1], ordered=True)
d3["state"] = pd.Categorical(d3["state"], categories=list(COL), ordered=True)
p3 = (ggplot(d3, aes("platform", "item", fill="state"))
      + geom_tile(color="#CFCFCF", size=0.5)
      + scale_fill_manual(values=COL)
      + labs(title="圖 3　平台功能與制度（四態；官方公開頁面，2026-11-29 至 30 查核）", x="", y="",
             caption="灰＝資訊不足（含被 403、維護、亂碼擋住，不等於未提供）。白＝該平台未查此項。" + NL_ + "POPO 官網維護中；海外平台說明多為工具摘要，待人工核對。")
      + theme_report((12.5, 8.2))
      + theme(axis_text_x=element_text(size=9, ha="right", rotation=30),
              plot_caption=element_text(size=8, ha="left", linespacing=1.6, margin={"t": 10})))
p3.save(P("report", "figures", "fig3_platforms.png"), dpi=160, verbose=False)

# ---------------- 圖 4
fig, ax = plt.subplots(figsize=(12, 7))
fig.patch.set_facecolor("white")
ax.set_xlim(0, 12)
ax.set_ylim(0, 7)
ax.axis("off")


def box(x, y, w, h, t, c="#DCE6F0", fs=10):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=c, ec=MAIN))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)


def arrow(x1, y1, x2, y2, t="", dy=0.15):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color="#555"))
    if t:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, t, ha="center", fontsize=8.5, color="#333")


box(0.2, 3.0, 1.8, 1.2, "讀者")
box(4.7, 3.0, 2.6, 1.2, "平台\nPOPO／鏡文學／CxC／\nKadoKado／Penana", "#F6E3D2")
box(10.0, 3.0, 1.8, 1.2, "作者")
box(4.7, 5.4, 2.6, 1.0, "出版社／影視與 IP 改編", "#EDEDED")
box(4.7, 0.9, 2.6, 1.0, "廣告與徵文獎金", "#EDEDED")
arrow(2.0, 3.8, 4.7, 3.8, "付費章節／打賞／訂閱")
arrow(4.7, 3.4, 2.0, 3.4, "閱讀（多數免費）", -0.3)
arrow(7.3, 3.8, 10.0, 3.8, "分潤／稿酬（比例多不公開）")
arrow(10.0, 3.4, 7.3, 3.4, "作品", -0.3)
arrow(6.0, 4.2, 6.0, 5.4, "簽約／授權", 0.0)
arrow(6.0, 1.9, 6.0, 3.0, "收入", 0.0)
ax.text(0.2, 0.2,
        "營運公司（經濟部商工登記，2026-11-29）：CxC＝創利內容（資本額 5,000 萬、2021 設立）；KadoKado＝臺灣角川（2.58 億、1999；日本 KADOKAWA 子公司）；\n"
        "鏡文學＝鏡文學股份（10 億、2017）與精鏡傳媒（16 億、2016）；POPO＝城邦文化（8.55 億、1996；旗下城邦原創運營，使用者提供，未用官方頁面驗證）。\n"
        "四家公司均不在上市、公開發行、上櫃、興櫃名單；POPO 母集團 TOM 2025 年報：臺灣出版集團營收 7.15 億港元（含全部出版業務）；可比公司：閱文集團 FY2025 收入約 73.7 億人民幣（一手，新聞稿）。",
        fontsize=8, va="bottom")
ax.text(6, 6.85, "圖 4　商業關係圖（角色與金流；比例與金額多未公開）", ha="center", fontsize=12)
fig.savefig(P("report", "figures", "fig4_business.png"), dpi=160, facecolor="white")
plt.close(fig)

# ---------------- 圖 6（討論主題與原因類別）
fp = [r for r in csv.DictReader(open(P("data_processed", "e_coding_firstpass.csv"), encoding="utf-8-sig")) if r["relevant_firstpass"] == "Y"]
tc = collections.Counter(t for r in fp for t in r["topics"].split("|") if t)
rc = collections.Counter(t for r in fp for t in r["reasons"].split("|") if t)
ptitle1, ptitle2 = "主題（可多選）", "「臺灣作者作品」的原因類別（可多選）"
rows5 = [{"panel": ptitle1, "label": k, "value": v} for k, v in tc.most_common()]
rows5 += [{"panel": ptitle2, "label": k, "value": v} for k, v in rc.most_common()]
d5 = pd.DataFrame(rows5)
order5 = []
for pn in (ptitle1, ptitle2):
    order5 += list(d5[d5.panel == pn].sort_values("value")["label"])
d5["label"] = pd.Categorical(d5["label"], categories=order5, ordered=True)
d5["panel"] = pd.Categorical(d5["panel"], categories=[ptitle1, ptitle2], ordered=True)
p5 = (ggplot(d5, aes("label", "value"))
      + geom_col(fill=MAIN, width=0.7)
      + geom_text(aes(label="value"), ha="left", nudge_y=3, size=8.5)
      + coord_flip()
      + facet_wrap("~panel", scales="free", ncol=2)
      + scale_y_continuous(expand=(0, 0, 0.15, 0))
      + labs(title=f"圖 6　PTT 討論主題與原因類別（AI 初分，嚴格相關 {len(fp)} 則；待研究者核對）", x="", y="則數",
             caption="限制：關鍵字規則初分，引述未去除；僅 PTT；最大討論串占 31%；相關留言多集中在 2020–2022 年。")
      + theme_report((12, 5.4))
      + theme(plot_caption=element_text(size=8, ha="left", margin={"t": 10})))
p5.save(P("report", "figures", "fig6_discussion.png"), dpi=160, verbose=False)
print("ok")
