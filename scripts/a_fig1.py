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
T2022 = [("浪漫愛情", 37), ("推理懸疑", 36), ("奇幻冒險", 32), ("校園青春成長", 23), ("心靈治癒勵志", 21), ("武俠動作", 20),
         ("日常生活家庭", 19), ("歷史古裝", 19), ("恐怖驚悚靈異", 18), ("幽默喜劇", 17), ("社會議題犯罪", 15), ("醫療法律政治", 12),
         ("職場工作", 11), ("科技金融", 10), ("多元性別LGBT", 10), ("美食料理", 9), ("成人", 9), ("災難戰爭", 9),
         ("音樂舞蹈文藝", 7), ("兒童親子", 5), ("自然環境動植物", 5), ("體育", 3)]  # 全部 22 項，依報告第 15 頁（左右兩組）抄錄並依比例排序

from plotnine import scale_fill_identity, ggplot, aes, geom_col, geom_text, facet_wrap, coord_flip, scale_y_continuous, labs, theme, element_text
sys_path = os.path.join(ROOT, "scripts")
import sys
sys.path.insert(0, sys_path)
from fig_style import theme_report, MAIN, ACCENT

vals = [pick(p) for _, p in A]
# 依分母分成四個子圖：全體、文學圖書讀者、電子圖書讀者、2022 年小說／網路小說讀者
PANELS = [
    ("分母：全體受訪者 2,000 人（2025）", [0], MAIN),
    ("分母：文學圖書讀者 923 人（2025）", [1, 2], MAIN),
    ("分母：電子圖書讀者 694 人（2025）", [3, 4, 5, 6, 7], MAIN),
]
P22 = "2022 年：小說／網路小說讀者 894 人，題材前 10 項"
rows = []
for name, idxs, color in PANELS:
    for i in idxs:
        lab = A[i][0].replace(chr(10), "").replace("　", "")
        lab = lab.replace("（占文學圖書讀者）", "").replace("（占電子圖書讀者）", "").replace("（全體）", "").replace("（含非文學）", "（含非文學）")
        v = vals[i]
        rows.append({"panel": name, "label": lab, "value": v[0], "text": f"{v[0]:.1f}%（{v[1]}／{v[2]:,}）", "fill": color})
for n, v in T2022[:10]:
    rows.append({"panel": P22, "label": n, "value": float(v), "text": f"{v}%", "fill": ACCENT})
df = pd.DataFrame(rows)
order = []
for name in [x[0] for x in PANELS] + [P22]:
    order += list(df[df.panel == name]["label"])[::-1]
df["label"] = pd.Categorical(df["label"], categories=order, ordered=True)
df["panel"] = pd.Categorical(df["panel"], categories=[x[0] for x in PANELS] + [P22], ordered=True)
p = (ggplot(df, aes("label", "value", fill="fill"))
     + geom_col(width=0.7)
     + geom_text(aes(label="text"), ha="left", nudge_y=1.5, size=8.5)
     + scale_fill_identity()
     + coord_flip()
     + facet_wrap("~panel", scales="free", ncol=2)
     + scale_y_continuous(expand=(0, 0, 0.6, 0))
     + labs(title="圖 1　讀者偏好、付費與態度", x="", y="%（2025 年未加權；括號為人數／分母）",
            caption="資料：文策院 2025 年消費趨勢調查原始資料（本專案計算，未加權）；文策院 2022 年跨域閱聽調查報告第 15 頁。兩次調查不同母體，不可合併。" + chr(10) + "每個子圖的比例各有不同分母，不能跨子圖比較；「文學圖書」與「小說／網路小說」不等於臺灣原創網路小說。")
     + theme_report((13, 7.4))
     + theme(legend_position="none", plot_caption=element_text(size=8, ha="left", linespacing=1.6, margin={"t": 10})))
out = os.path.join(ROOT, "report", "figures", "fig1_readers.png")
p.save(out, dpi=160, verbose=False)

with open(os.path.join(ROOT, "面向", "A_讀者偏好與消費", "A_2022_題材表.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["題材", "小說／網路小說讀者選擇比率(%)", "Base", "來源", "備註"])
    for n, v in T2022:
        w.writerow([n, v, "N=894", "文策院2022跨域文化內容閱聽調查報告（上）第15頁", "由研究者讀頁面圖抄錄（PDF 文字層順序不明）；同頁另有散文與圖書繪本欄位；全部 22 項題材已依報告第 15 頁圖逐項抄錄"])
print("ok", out)
