"""面向 A：讀者選文學作品時最在意的元素。

資料：文策院 2022 年跨域文化內容閱聽調查報告第 23 頁（讀頁面圖抄錄），文學作品讀者 1,041 人，前五重要的提及比例。
輸出：report/figures/a_elements.png
"""
import os

import pandas as pd
from plotnine import (aes, coord_flip, element_blank, geom_col, geom_text, ggplot, labs, scale_fill_identity,
                      scale_x_discrete, scale_y_continuous, theme, theme_minimal)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = [("故事／內容吸引人", 61), ("劇情流暢度", 43), ("主題或風格符合個人偏好", 40), ("中文翻譯的品質", 35), ("內容有趣／具娛樂性", 29),
        ("感同身受／有共鳴", 28), ("敘事手法", 28), ("文字風格", 25), ("系列完整推出或穩定更新", 24), ("容易理解／不艱澀", 21),
        ("帶有新知／讓人省思", 20), ("主題或風格有獨特性", 20)]
d = pd.DataFrame(DATA, columns=["元素", "比例"])
d["色"] = ["#7E6725" if i < 3 else "#b9b09a" for i in range(len(d))]
d["標"] = d["比例"].astype(str) + "%"
p = (ggplot(d, aes("元素", "比例", fill="色")) + geom_col(width=0.7) + scale_fill_identity()
     + geom_text(aes(label="標"), nudge_y=2.6, size=10)
     + scale_x_discrete(limits=list(d["元素"])[::-1])
     + scale_y_continuous(limits=(0, 68))
     + coord_flip() + labs(x="", y="列為前五重要的比例（%；調查的文學類讀者，含小說、散文、繪本）")
     + theme_minimal(base_family="Microsoft JhengHei", base_size=12)
     + theme(figure_size=(9, 4.8), panel_grid_minor=element_blank(), panel_grid_major_y=element_blank()))
p.save(os.path.join(ROOT, "report", "figures", "a_elements.png"), dpi=200, verbose=False)
