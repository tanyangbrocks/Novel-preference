"""產生圖 2、3、4、5（資料都來自專案內已整理的檔案；初稿，待核對）。
圖 2 創作者想法矩陣（研究者初判，來源 B 面向 CSV）；圖 3 平台功能四態；圖 4 商業關係圖；圖 5 E 主題與原因類別。
輸出 report/figures/fig{2,3,4,5}_*.png 與 面向/B_創作者想法/B_想法矩陣.csv
"""
import csv
import os
import collections
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def P(*a):
    return os.path.join(ROOT, *a)


plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "PMingLiU", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.facecolor"] = "#FBF3DC"
plt.rcParams["axes.facecolor"] = "#FBF3DC"
plt.rcParams["savefig.facecolor"] = "#FBF3DC"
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
fig, ax = plt.subplots(figsize=(11, 11))
for i, (n, s, v) in enumerate(M):
    for j, x in enumerate(v):
        ax.add_patch(plt.Rectangle((j, len(M) - 1 - i), 0.92, 0.9, color="#4c72b0" if x else "#eeeeee"))
ax.set_xlim(0, len(THEMES))
ax.set_ylim(-0.9, len(M))
ax.set_xticks([j + 0.46 for j in range(len(THEMES))])
ax.set_xticklabels(THEMES, rotation=25, ha="left", fontsize=9)
ax.xaxis.tick_top()
ax.set_yticks([len(M) - 1 - i + 0.45 for i in range(len(M))])
ax.set_yticklabels([m[0] + "（" + m[1] + "）" for m in M], fontsize=9)
ax.tick_params(length=0)
for j in range(len(THEMES)):
    ax.text(j + 0.46, -0.6, f"{sum(m[2][j] for m in M)}／{len(M)}", ha="center", fontsize=9, color="#333")
for sp in ax.spines.values():
    sp.set_visible(False)
fig.suptitle("圖 2　創作者公開說法：談到哪些主題（至多 29 筆；研究者初判）", fontsize=12, y=0.99)
fig.text(0.01, 0.01, "最右欄為 0／29：沒有任何一筆明確談『臺灣缺乏本土平台』。來源：網頁 8、PTT 4、Dcard 10、作者自述文 4、媒體專訪 1、巴哈置頂串 2；跨來源可能重複；公開說法偏向談盜文與稿酬，不代表全體創作者。", fontsize=8, color="#555")
fig.tight_layout(rect=[0, 0.03, 1, 0.96])
fig.savefig(P("report", "figures", "fig2_creators.png"), dpi=160)
plt.close(fig)

# ---------------- 圖 3
rows = []
for f in ("C_平台查核表.csv", "C_平台查核表_補充_海外_20261129.csv"):
    rows += list(csv.DictReader(open(P("面向", "C_平台供給與制度", f), encoding="utf-8-sig")))
norm = {"地區與語言": "地區"}
for r in rows:
    r["項目"] = norm.get(r["項目"], r["項目"])
want = ["POPO原創", "鏡文學", "CxC", "KadoKado", "Penana", "小説家になろう", "カクヨム", "Wattpad", "Royal Road", "Webnovel／起點", "晉江文學城"]
plats = [p for p in want if any(r["平台"] == p for r in rows)]
COMMON = ["營運公司", "地區", "免費閱讀", "付費方式", "行動裝置閱讀", "排行榜", "題材或標籤分類", "站內搜尋", "作者自行發表", "作者收費設定", "分潤或分成比例", "提領門檻", "徵文與出版機會", "改編或 IP 授權", "內容規範與成人內容", "客服管道"]
items = COMMON  # 只畫各平台共同的固定項目；平台專屬項目留在查核表 CSV
COL = {"已確認提供": "#4c9f70", "已確認未提供": "#c44e52", "資訊不足": "#d9d9d9", "不適用": "#8172b2"}
st = {(r["平台"], r["項目"]): r["狀態"] for r in rows}
fig, ax = plt.subplots(figsize=(12.5, 8.5))
for i, it in enumerate(items):
    for j, p in enumerate(plats):
        s = st.get((p, it), "")
        ax.add_patch(plt.Rectangle((j, len(items) - 1 - i), 0.95, 0.9, fc=COL.get(s, "#ffffff"), ec="#bbbbbb" if not s else "none"))
ax.set_xlim(0, len(plats))
ax.set_ylim(0, len(items))
ax.set_xticks([j + 0.47 for j in range(len(plats))])
ax.set_xticklabels(plats, rotation=30, ha="left", fontsize=9)
ax.xaxis.tick_top()
ax.set_yticks([len(items) - 1 - i + 0.45 for i in range(len(items))])
ax.set_yticklabels(items, fontsize=9)
ax.tick_params(length=0)
for sp in ax.spines.values():
    sp.set_visible(False)
ax.legend(handles=[Patch(color=c, label=k) for k, c in COL.items()] + [Patch(fc="white", ec="#bbbbbb", label="該平台未查此項")],
          loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=5, frameon=False, fontsize=9)
fig.suptitle("圖 3　平台功能與制度（四態；官方公開頁面，2026-11-29 查核）", fontsize=12, y=0.995)
fig.text(0.01, 0.005, "灰＝資訊不足（含被 403／維護／亂碼擋住，不等於未提供）。POPO 官網維護中；海外平台說明多為工具摘要，待人工核對。", fontsize=8, color="#555")
fig.tight_layout(rect=[0, 0.03, 1, 0.97])
fig.savefig(P("report", "figures", "fig3_platforms.png"), dpi=160)
plt.close(fig)

# ---------------- 圖 4
fig, ax = plt.subplots(figsize=(12, 7))
ax.set_xlim(0, 12)
ax.set_ylim(0, 7)
ax.axis("off")


def box(x, y, w, h, t, c="#dbe7f5", fs=10):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=c, ec="#4c72b0"))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)


def arrow(x1, y1, x2, y2, t="", dy=0.15):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color="#555"))
    if t:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, t, ha="center", fontsize=8.5, color="#333")


box(0.2, 3.0, 1.8, 1.2, "讀者")
box(4.7, 3.0, 2.6, 1.2, "平台\nPOPO／鏡文學／CxC／\nKadoKado／Penana", "#f5e6c8")
box(10.0, 3.0, 1.8, 1.2, "作者")
box(4.7, 5.4, 2.6, 1.0, "出版社／影視與 IP 改編", "#e2f0d9")
box(4.7, 0.9, 2.6, 1.0, "廣告與徵文獎金", "#e2f0d9")
arrow(2.0, 3.8, 4.7, 3.8, "付費章節／打賞／訂閱")
arrow(4.7, 3.4, 2.0, 3.4, "閱讀（多數免費）", -0.3)
arrow(7.3, 3.8, 10.0, 3.8, "分潤／稿酬（比例多不公開）")
arrow(10.0, 3.4, 7.3, 3.4, "作品", -0.3)
arrow(6.0, 4.2, 6.0, 5.4, "簽約／授權", 0.0)
arrow(6.0, 1.9, 6.0, 3.0, "收入", 0.0)
ax.text(0.2, 0.2,
        "營運公司（經濟部商工登記，2026-11-29）：CxC＝創利內容（資本額 5,000 萬、2021 設立）；KadoKado＝臺灣角川（2.58 億、1999；日本 KADOKAWA 子公司）；\n"
        "鏡文學＝鏡文學股份（10 億、2017）與精鏡傳媒（16 億、2016）；POPO＝城邦原創（5,000 萬、2007）或城邦文化（8.55 億、1996），官方頁未寫清楚，未驗證。\n"
        "四家公司均不在上市、公開發行、上櫃、興櫃名單；POPO 母集團 TOM 2025 年報：臺灣出版集團營收 7.15 億港元（含全部出版業務）；可比公司：閱文集團 FY2025 收入約 73.7 億人民幣（一手，新聞稿）。",
        fontsize=8, va="bottom")
ax.text(6, 6.85, "圖 4　商業關係圖（角色與金流；比例與金額多未公開）", ha="center", fontsize=12)
fig.savefig(P("report", "figures", "fig4_business.png"), dpi=160)
plt.close(fig)

# ---------------- 圖 5
fp = [r for r in csv.DictReader(open(P("data_processed", "e_coding_firstpass.csv"), encoding="utf-8-sig")) if r["relevant_firstpass"] == "Y"]
tc = collections.Counter(t for r in fp for t in r["topics"].split("|") if t)
rc = collections.Counter(t for r in fp for t in r["reasons"].split("|") if t)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.5))
for a, c, ttl in [(a1, tc, "主題（可多選）"), (a2, rc, "「臺灣作者作品」的原因類別（可多選）")]:
    it5 = c.most_common()
    a.barh([k for k, _ in it5][::-1], [v for _, v in it5][::-1], color="#55a868")
    for y, (k, v) in enumerate(it5[::-1]):
        a.text(v + 0.5, y, str(v), va="center", fontsize=9)
    a.set_title(ttl, fontsize=11)
    a.tick_params(labelsize=9)
fig.suptitle(f"圖 5　PTT 討論主題與原因類別（AI 初分，嚴格相關 {len(fp)} 則；待研究者核對）", fontsize=12)
fig.text(0.01, 0.01, "限制：關鍵字規則初分，引述未去除；僅 PTT；最大討論串占 31%；相關留言多集中在 2020–2022 年。", fontsize=8, color="#555")
fig.tight_layout(rect=[0, 0.04, 1, 0.94])
fig.savefig(P("report", "figures", "fig5_discussion.png"), dpi=160)
plt.close(fig)
print("ok")
