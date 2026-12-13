"""期待點圖（從 build_ppt_three42.py 抽出，2026-12-13 起含 Dcard）。只出圖，不動任何簡報檔。

重跑順序：e_expectations_fine.py、e_engagement.py、e_expectations_dcard.py、e_creator_longform.py，再跑本檔。
"""
import os
import shutil

import numpy as np
import pandas as pd
from plotnine import (aes, annotate, element_blank, geom_point, geom_text, geom_vline, ggplot, labs,
                      scale_x_continuous, scale_y_continuous, theme, theme_minimal)

from e_expectations_dcard import read_all
from e_points import point_scores

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "簡報", "figs")
FONT = "Microsoft JhengHei"
GOLD, GRAY, ORANGE, INKHEX = "#7E6725", "#9a958a", "#d96c2c", "#1f1c14"

# 4 期待：一點是一則留言提到的一項期待；橫軸為那項期待的投入分數（e_points.py）
ex = read_all("e_expectations_fine.csv")
ex = ex[ex["臺灣"] & ~ex["期待"].str.startswith("籠統")]
sc = read_all("e_engagement.csv")
cr = pd.read_csv(os.path.join(ROOT, "data_processed", "e_creator_longform.csv"), encoding="utf-8-sig")
base = float(pd.concat([sc["分數"], cr.drop_duplicates("作者")["分數"]]).mean())
m = ex.merge(point_scores(), on=["列號", "期待"])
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
KEY = {name[k] for k in ("有足夠多的讀者", "收入夠作者維生", "持續改版、不擺爛", "介面好用、註冊容易、少廣告", "讀者連得上（不被封鎖）", "讀者回饋與互動")}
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
p4.save(os.path.join(FIG, "three_4_engage.png"), dpi=200, verbose=False)
shutil.copy(os.path.join(FIG, "three_4_engage.png"), os.path.join(ROOT, "report", "figures", "e_engage.png"))
