"""面向 A：圖 1「讀者偏好、付費與態度長條圖」與 2022 題材表。
資料：data_processed/A_indicators.csv（scripts/a_indicators.py 產生）；
2022 跨域閱聽調查報告第 15 頁「近一年不同作品類型閱讀的內容」（小說／網路小說讀者 N=894，人工抄錄自 PDF 文字層）。
輸出：report/figures/fig1_readers.png、面向/A_讀者偏好與消費/A_2022_題材表.csv
"""
import csv, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "PMingLiU", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.facecolor"] = "#FBF3DC"
plt.rcParams["axes.facecolor"] = "#FBF3DC"
plt.rcParams["savefig.facecolor"] = "#FBF3DC"

ind = pd.read_csv(os.path.join(ROOT, "data_processed", "A_indicators.csv"), encoding="utf-8-sig")
def pick(prefix):
    r = ind[ind["指標"].str.startswith(prefix)].iloc[0]
    return r["比例"] * 100, int(r["人數"]), int(r["分母人數"])

A = [  # (標籤, 指標前綴)
    ("閱讀文學圖書\n（全體）", "閱讀文學圖書（E1"),
    ("閱讀臺灣創作者的文學圖書\n（占文學圖書讀者）", "閱讀臺灣創作者的文學圖書，占"),
    ("文學圖書讀者用數位電子閱讀", "文學圖書讀者用數位電子"),
    ("電子圖書讀者用過任一小說相關平台", "使用任一小說相關平台，占電子圖書讀者"),
    ("　用過 POPO 原創（占電子圖書讀者）", "電子圖書讀者使用 POPO"),
    ("　用過鏡文學（占電子圖書讀者）", "電子圖書讀者使用 鏡文學"),
    ("　用過 CxC（占電子圖書讀者）", "電子圖書讀者使用 CxC"),
    ("數位電子圖書每月有付費\n（含非文學）", "數位電子圖書每月有付費"),
]
T2022 = [("浪漫愛情", 37), ("推理懸疑", 36), ("奇幻冒險", 32), ("校園青春成長", 23), ("心靈治癒勵志", 21),
         ("日常生活家庭", 19), ("幽默喜劇", 17), ("職場工作", 11), ("科技金融", 10), ("美食料理", 9)]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={"width_ratios": [1.25, 1]})
vals = [pick(p) for _, p in A]
labels = [l for l, _ in A]
y = range(len(A))[::-1]
bars = ax1.barh(list(y), [v[0] for v in vals], color="#4c72b0")
for yy, v in zip(y, vals):
    ax1.text(v[0] + 1, yy, f"{v[0]:.1f}%（{v[1]}／{v[2]:,}）", va="center", fontsize=9)
ax1.set_yticks(list(y)); ax1.set_yticklabels(labels, fontsize=9)
ax1.set_xlim(0, 100); ax1.set_xlabel("%（未加權；括號為人數／分母）")
ax1.set_title("2025 年消費趨勢調查（n=2,000，15–69 歲網路樣本）", fontsize=11)

ax2.barh(list(range(len(T2022)))[::-1], [v for _, v in T2022], color="#dd8452")
for yy, (_, v) in zip(range(len(T2022))[::-1], T2022):
    ax2.text(v + 0.8, yy, f"{v}%", va="center", fontsize=9)
ax2.set_yticks(list(range(len(T2022)))[::-1]); ax2.set_yticklabels([n for n, _ in T2022], fontsize=9)
ax2.set_xlim(0, 50); ax2.set_xlabel("%")
ax2.set_title("2022 年跨域閱聽調查：小說／網路小說讀者讀的題材\n（N=894，15–49 歲，前 10 項）", fontsize=11)

fig.suptitle("圖 1　讀者偏好、付費與態度（官方調查；「文學圖書」與「小說／網路小說」不等於臺灣原創網路小說）", fontsize=12)
fig.text(0.01, 0.01, "資料：文策院 2025 年臺灣文化內容消費趨勢調查原始資料（本專案計算，未加權）；文策院 2022 年跨域文化內容閱聽調查報告第 15 頁。兩次調查不同母體，不可合併。",
         fontsize=8, color="#555")
fig.tight_layout(rect=[0, 0.03, 1, 0.94])
out = os.path.join(ROOT, "report", "figures", "fig1_readers.png")
fig.savefig(out, dpi=160)

with open(os.path.join(ROOT, "面向", "A_讀者偏好與消費", "A_2022_題材表.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["題材", "小說／網路小說讀者選擇比率(%)", "Base", "來源", "備註"])
    for n, v in T2022:
        w.writerow([n, v, "N=894", "文策院2022跨域文化內容閱聽調查報告（上）第15頁", "人工抄錄自 PDF 文字層；同頁另有散文與圖書繪本欄位；第二組題材（歷史古裝、恐怖驚悚等）文字層順序不明未抄"])
print("ok", out)
