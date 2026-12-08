"""面向 D：網路小說占數位圖書消費比例的間接推算（2026-12-08）。

1. 小說平台使用者的數位圖書花費中，文學圖書所占比例：2025 年調查，只讀文學者全算、兩類都讀者各算一半。
2. 乘上小說讀者的類型化程度 76%（a_genre_index.py，2022 年題材資料）。
結果是推估，不改模型參數（中值仍為 40%）。
"""
import contextlib
import io
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")):
    import d_market_estimate as M

raw = pd.read_excel(os.path.join(os.path.dirname(HERE), "data_raw", "taicca", "2025_消費趨勢調查", "2025.trend_consumer.xlsx"),
                    sheet_name="Raw Data", usecols=["E4_C1_slice2", "E4_C2_slice2"])
assert len(raw) == len(M.df)
user = (M.ebook & M.net).values
lit, non = (raw["E4_C1_slice2"] == 1).values, (raw["E4_C2_slice2"] == 1).values
spend = M.spend.fillna(0).values
w = np.where(lit & non, 0.5, np.where(lit, 1.0, 0.0))
v = user & (lit | non)
share = (spend * w)[v].sum() / spend[v].sum()
GENRE = 0.76
print(f"使用者 {v.sum()} 人；文學占數位圖書花費 {share:.1%}；乘類型化 {GENRE:.0%} = {share * GENRE:.1%}")
