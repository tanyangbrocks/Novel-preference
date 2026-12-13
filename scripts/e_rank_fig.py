"""期待總分排名圖：總分＝PTT 留言分數合計＋具名創作者長文分數合計；兩區各自排名，不互比。
輸出：面向/E_網路討論/E_期待總分排名_20261209.png、.csv、E_期待總分前三名_20261209.png
"""
import glob
import os

import pandas as pd
from plotnine import (aes, annotate, element_blank, element_text, geom_rect, geom_text, ggplot, labs,
                      scale_fill_manual, scale_x_continuous, scale_y_continuous, theme, theme_minimal)

from e_expectations_dcard import read_all
from e_points import point_scores

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "Microsoft JhengHei"
READER = {"持續改版、不擺爛", "介面好用、註冊容易、少廣告", "作品數量多", "作品品質好", "讀者付款方便（小額支付）",
          "讀者連得上（不被封鎖）", "題材多元", "更新穩定、寫到完結", "價格合理、可免費試閱", "推薦與找書機制"}


def read(name):
    return pd.read_csv(os.path.join(ROOT, "data_processed", name), encoding="utf-8-sig")


ex = read_all("e_expectations_fine.csv")
ex = ex[ex["臺灣"] & ~ex["期待"].str.startswith("籠統")]
m = ex.merge(point_scores(), on=["列號", "期待"])
cr = read("e_creator_longform.csv")
cr = cr[cr["期待"].isin(m["期待"])]
t = pd.DataFrame({"PTT則數": m.groupby("期待")["列號"].nunique(), "PTT分": m.groupby("期待")["分數"].sum(),
                  "創作者人數": cr.groupby("期待")["作者"].nunique(), "創作者分": cr.groupby("期待")["分數"].sum()}).fillna(0)
t["總分"] = t["PTT分"] + t["創作者分"]
t["區"] = ["讀者的期待" if k in READER else "創作者的期待" for k in t.index]
t = t.sort_values(["區", "總分", "PTT則數"], ascending=[True, False, False])
t["名次"] = t.groupby("區").cumcount() + 1
folder = glob.glob(os.path.join(ROOT, "面向", "E_*"))[0]
t.to_csv(os.path.join(folder, "E_期待總分排名_20261209.csv"), encoding="utf-8-sig")

full = t


def draw(t, path, height):
    # 創作者區在上、讀者區在下，中間留兩格放區名
    n_reader = int((t["區"] == "讀者的期待").sum())
    top = len(t) + 2
    t["y"] = [top - r.名次 + 1 if r.區 == "創作者的期待" else n_reader - r.名次 + 1 for r in t.itertuples()]
    t["名"] = [f"{r.名次}. {k}" for k, r in zip(t.index, t.itertuples())]
    bars = pd.concat([t.assign(來源="PTT 與 Dcard 討論", xmin=0, xmax=t["PTT分"]),
                      t.assign(來源="具名創作者長文", xmin=t["PTT分"], xmax=t["總分"])])
    bars["ymin"], bars["ymax"] = bars["y"] - 0.38, bars["y"] + 0.38
    t["字"] = t["總分"].round().astype(int).astype(str)
    t["tx"] = t["總分"] + 1.5

    p = (ggplot()
         + geom_rect(bars, aes(xmin="xmin", xmax="xmax", ymin="ymin", ymax="ymax", fill="來源"))
         + geom_text(t, aes("tx", "y", label="字"), ha="left", size=9, family=FONT)
         + annotate("text", x=0, y=[top + 1, n_reader + 1], label=["創作者的期待", "讀者的期待"], ha="left",
                    color="#D96C2C", size=13, fontweight="bold", family=FONT)
         + scale_fill_manual(values={"PTT 與 Dcard 討論": "#8a6d1d", "具名創作者長文": "#2e5c8a"})
         + scale_y_continuous(breaks=list(t["y"]), labels=list(t["名"]), limits=(0.4, top + 1.6))
         + scale_x_continuous(limits=(0, full['總分'].max() * 1.1))
         + labs(x="總分（各區內排名，兩區不互比）", y="", fill="")
         + theme_minimal(base_family=FONT, base_size=12)
         + theme(figure_size=(9, height), legend_position="top", panel_grid_minor=element_blank(),
                 panel_grid_major_y=element_blank(), axis_text_y=element_text(size=10)))
    p.save(path, dpi=200, verbose=False)
    print(path)


draw(full.copy(), os.path.join(folder, "E_期待總分排名_20261209.png"), 9)
draw(full[full["名次"] <= 3].copy(), os.path.join(folder, "E_期待總分前三名_20261209.png"), 4.2)
