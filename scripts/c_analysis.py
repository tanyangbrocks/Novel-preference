"""面向 C：平台查核資料的分析。哪些項目是標配、哪些資訊查得到。

「公開比例」＝官方公開頁面確認提供（分潤、門檻則是確認有寫明）的平台比例。查不到不等於沒有。
可查平台：14 項功能中至少一半有確定結果（提供或未提供）者，用來排除官網維護、被擋造成的缺值。
輸出：面向/C_平台供給與制度/C_平台分析_20261207.md、report/figures/c_disclosure.png
"""
import csv
import os

import pandas as pd
from plotnine import (aes, coord_flip, element_blank, geom_col, geom_text, ggplot, labs, scale_fill_manual,
                      scale_x_discrete, scale_y_continuous, theme, theme_minimal)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "面向", "C_平台供給與制度")
rows = []
for f in ("C_平台查核表.csv", "C_平台查核表_補充_海外_20261129.csv"):
    rows += list(csv.DictReader(open(os.path.join(D, f), encoding="utf-8-sig")))
st = {(r["平台"], r["項目"]): r["狀態"] for r in rows}
PLATS = ["POPO原創", "鏡文學", "CxC", "KadoKado", "Penana", "小説家になろう", "カクヨム", "Wattpad", "Tapas", "Inkitt", "Royal Road", "Webnovel／起點", "番茄小說", "晉江文學城"]
GROUPS = {
    "讀者與找書": ["免費閱讀", "付費方式", "行動裝置閱讀", "排行榜", "題材或標籤分類", "站內搜尋"],
    "作者收益條件": ["作者收費設定", "分潤或分成比例", "提領門檻", "改編或 IP 授權"],
    "發表與營運": ["作者自行發表", "徵文與出版機會", "內容規範與成人內容", "客服管道"],
}
ITEMS = [i for v in GROUPS.values() for i in v]
ok = {p: sum(st.get((p, i)) in ("已確認提供", "已確認未提供") for i in ITEMS) for p in PLATS}
READ = [p for p in PLATS if ok[p] >= len(ITEMS) / 2]

out = []
for g, items in GROUPS.items():
    for i in items:
        yes = sum(st.get((p, i)) == "已確認提供" for p in PLATS)
        no = sum(st.get((p, i)) == "已確認未提供" for p in PLATS)
        yr = sum(st.get((p, i)) == "已確認提供" for p in READ)
        out.append({"類別": g, "項目": i, "提供": yes, "未提供": no, "不明": len(PLATS) - yes - no, "可查提供": yr, "比例": yr / len(READ)})
t = pd.DataFrame(out)
gm = t.groupby("類別", sort=False)["比例"].mean()

md = ["# C　平台查核資料分析（2026-12-07）", "",
      f"平台 {len(PLATS)} 個，可查平台 {len(READ)} 個：{'、'.join(READ)}。排除：{'、'.join(p for p in PLATS if p not in READ)}。", "",
      "| 類別 | 項目 | 14 平台：確認提供 | 確認未提供 | 不明 | 可查平台中公開比例 |", "|---|---|---|---|---|---|"]
md += [f"| {r.類別} | {r.項目} | {r.提供} | {r.未提供} | {r.不明} | {r.可查提供}／{len(READ)}（{r.比例:.0%}） |" for r in t.itertuples()]
md += ["", "## 類別平均（可查平台）"] + [f"- {g}：{v:.0%}" for g, v in gm.items()]
md += ["", "## 各平台確定結果項數"] + [f"- {p}：{ok[p]}／{len(ITEMS)}" for p in PLATS]
md += ["", "## 分潤比例確認公開的平台", "、".join(p for p in PLATS if st.get((p, "分潤或分成比例")) == "已確認提供")]
open(os.path.join(D, "C_平台分析_20261207.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))

t["標"] = [f"{r.可查提供}／{len(READ)}" for r in t.itertuples()]
order = list(t.sort_values("比例")["項目"])
p = (ggplot(t, aes("項目", "比例", fill="類別")) + geom_col(width=0.7)
     + geom_text(aes(label="標"), ha="left", nudge_y=0.012, size=9)
     + scale_x_discrete(limits=order)
     + scale_y_continuous(labels=lambda v: [f"{a:.0%}" for a in v], limits=(0, 1.1), breaks=[0, .25, .5, .75, 1])
     + scale_fill_manual(values={"讀者與找書": "#8a8a86", "作者收益條件": "#d96c2c", "發表與營運": "#2e5c8a"})
     + coord_flip() + labs(x="", y=f"官方公開頁面確認提供的比例（可查的 {len(READ)} 個平台）", fill="")
     + theme_minimal(base_family="Microsoft JhengHei", base_size=12)
     + theme(figure_size=(9, 5.4), legend_position="top", panel_grid_minor=element_blank()))
p.save(os.path.join(ROOT, "report", "figures", "c_disclosure.png"), dpi=200, verbose=False)
