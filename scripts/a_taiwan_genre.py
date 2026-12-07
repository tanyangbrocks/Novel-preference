"""面向 A：各題材讀者讀臺灣與非臺灣作品的比例（啞鈴圖），依本研究的類型／生活題材分區。

資料：文策院 2022 年跨域文化內容閱聽調查報告第 34、35 頁，作品形式對照取第 13、27 頁（讀頁面圖抄錄）。
分母是該題材的出版作品讀者（含小說、漫畫與非文學），臺灣與非臺灣可複選。
輸出：report/figures/a_taiwan_genre.png、面向/A_讀者偏好與消費/A_臺灣與非臺灣題材_20261207.csv
"""
import os

import pandas as pd
from plotnine import (aes, element_blank, element_text, facet_grid, geom_point, geom_segment, geom_text, ggplot,
                      labs, scale_color_manual, scale_x_continuous, theme, theme_minimal)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOLD, GRAY, INK = "#7E6725", "#9a958a", "#1f1c14"
DATA = [  # 類別, 題材, 臺灣 %, 非臺灣 %, 讀者數
    ("類型題材", "奇幻冒險", 45, 85, 442), ("類型題材", "推理懸疑", 50, 84, 472), ("類型題材", "歷史古裝", 52, 80, 315),
    ("類型題材", "武俠動作", 52, 79, 268), ("類型題材", "恐怖驚悚靈異", 59, 79, 277), ("類型題材", "浪漫愛情", 67, 82, 476),
    ("類型題材", "校園青春成長", 64, 75, 350),
    ("生活題材", "美食料理", 84, 59, 381), ("生活題材", "兒童親子", 81, 64, 188), ("生活題材", "日常生活家庭", 79, 66, 462),
    ("生活題材", "心靈治癒勵志", 73, 66, 503), ("生活題材", "自然環境動植物", 65, 77, 173),
]
d = pd.DataFrame(DATA, columns=["類別", "題材", "臺灣", "非臺灣", "n"])
d.to_csv(os.path.join(ROOT, "面向", "A_讀者偏好與消費", "A_臺灣與非臺灣題材_20261207.csv"), index=False, encoding="utf-8-sig")
form = pd.DataFrame([("作品形式", "文學作品（占全體）", 39, 40, 2000), ("作品形式", "漫畫（占全體）", 22, 49, 2000)], columns=d.columns)
d = pd.concat([form, d], ignore_index=True)
d["差"] = d["臺灣"] - d["非臺灣"]
d["差標"] = [f"{v:+d}" for v in d["差"]]
d["方向"] = ["臺灣較多" if v > 0 else "非臺灣較多" for v in d["差"]]
d["類別"] = pd.Categorical(d["類別"], ["作品形式", "類型題材", "生活題材"])
order = list(d["題材"])[::-1]
d["題材"] = pd.Categorical(d["題材"], order, ordered=True)
d["左"] = d[["臺灣", "非臺灣"]].min(axis=1)
d["右"] = d[["臺灣", "非臺灣"]].max(axis=1)
d["左標"] = d["左"].astype(str) + "%"
d.loc[d["右"] - d["左"] < 4, "左標"] = d["左"].astype(str) + "%"
d["右標"] = d["右"].astype(str) + "%"
d["x差"] = 100
pts = d.melt(id_vars=["類別", "題材"], value_vars=["臺灣", "非臺灣"], var_name="作品", value_name="值")

p = (ggplot(d, aes(y="題材"))
     + geom_segment(aes(x="左", xend="右", yend="題材"), color="#d8cda6", size=3)
     + geom_point(pts, aes(x="值", color="作品"), size=4.5)
     + geom_text(aes(x="左", label="左標"), nudge_x=-2.2, ha="right", size=10, color=INK)
     + geom_text(aes(x="右", label="右標"), nudge_x=2.2, ha="left", size=10, color=INK)
     + geom_text(aes(x="x差", label="差標"), size=11, color=INK, fontweight="bold")
     + facet_grid("類別 ~ .", scales="free_y", space="free_y")
     + scale_x_continuous(limits=(12, 104), breaks=[20, 30, 40, 50, 60, 70, 80, 90], labels=lambda v: [f"{a:.0f}%" for a in v])
     + scale_color_manual(values={"臺灣": GOLD, "非臺灣": GRAY}, breaks=["臺灣", "非臺灣"], labels=["讀臺灣作品", "讀非臺灣作品"])
     + labs(x="題材列：該題材讀者中的比例；作品形式列：占全體受訪者（右側：臺灣減非臺灣，百分點）", y="", color="")
     + theme_minimal(base_family="Microsoft JhengHei", base_size=12)
     + theme(figure_size=(9, 6.6), legend_position="top", panel_grid_minor=element_blank(),
             panel_grid_major_y=element_blank(), strip_text_y=element_text(size=12, color=GOLD)))
p.save(os.path.join(ROOT, "report", "figures", "a_taiwan_genre.png"), dpi=200, verbose=False)
