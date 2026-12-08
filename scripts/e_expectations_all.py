"""面向 E：所有提到「平台」的留言中，對小說平台有什麼期待或要求（AI 單一判讀、可複選）。

來源兩批：A＝嚴格相關且提到平台的 105 則（臺灣平台語境，見 e_expectations.py）；
B＝其餘提到「平台」的 424 則（2026-12-08 讀完；長留言只讀「平台」前後約 150 字），多為一般小說平台語境。
只算小說平台；電子書定價與抽成、漫畫、遊戲、徵文公告與業者宣傳不算。
輸出：面向/E_網路討論/E_對平台的期待_全部_20261208.md、data_processed/e_expectations_all.csv、
人工核對資料/核對表_期待分類_20261208.xlsx（本機，不進 git）
"""
import glob
import os
import re

import numpy as np
import pandas as pd

import e_expectations as A

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = {  # 類別: e_coding_firstpass.csv 的列號
    "作者拿得到穩定收益": [435, 4774, 7086, 8279, 8340, 11104, 15336, 22308],
    "有讀者、流量與曝光": [436, 8279, 8456, 8463, 11104, 11299, 13852, 13878, 15330, 16207, 16208],
    "作品夠多、夠好看": [7588, 11253, 11870, 12895, 12897],
    "平台成熟、用心經營": [428, 436, 694, 4773, 4774, 5011, 5159, 5348, 5360, 9237, 10146, 11133, 11143, 11286, 11288, 11291, 12854, 13208, 16207],
    "創作自由、作者安全": [6751, 8437, 33548],
    "付款方便、價格合理": [8473, 11262, 15019],
    "改編、翻譯與外銷出路": [7603],
    "合約公平、版權保障": [3471, 11067, 11094, 11096, 11104, 11106, 11114, 11145, 11318, 14246, 16628, 30474, 30524, 35485],
    "編輯培養、比賽": [7086, 50572],
    "讀者社群、推薦交流": [565, 11243, 11291, 13878],
    "處理盜版": [13329, 13463, 13844, 26060],
    "AI：不拿作品訓練、控管 AI 文": [12915, 13771, 13773, 15954],
    "連載穩定、不斷更": [13199],
}
fp = pd.read_csv(os.path.join(ROOT, "data_processed", "e_coding_firstpass.csv"))
st = pd.read_csv(os.path.join(ROOT, "data_processed", "e_platform_stance.csv"))
a = pd.read_csv(os.path.join(ROOT, "data_processed", "e_expectations.csv"), encoding="utf-8-sig", index_col=0)
cats = list(B)
rows = {}
for i, r in a.iterrows():
    row = int(st.iloc[i - 1]["列號"])
    rows[row] = {c: int(r.get(c, 0)) for c in cats}
for c, ids in B.items():
    for j in ids:
        rows.setdefault(j, {k: 0 for k in cats})[c] = 1
M = pd.DataFrame(rows).T
M = M[M.sum(axis=1) > 0].sort_index()
M["討論串"] = fp.loc[M.index, "thread_key"].values
M["批"] = np.where(M.index.isin(st["列號"]), "A", "B")
M.to_csv(os.path.join(ROOT, "data_processed", "e_expectations_all.csv"), encoding="utf-8-sig")
n = len(M)
g = M.groupby("討論串")
num, den = g[cats].sum(), g.size()
rng = np.random.default_rng(2026)
w = rng.multinomial(len(den), np.ones(len(den)) / len(den), size=20000)
S = (w @ num.values) / (w @ den.values)[:, None]
lo, hi = np.percentile(S, [2.5, 97.5], axis=0)
res = sorted(((c, int(M[c].sum()), int(M.loc[M["批"] == "A", c].sum()), int(M.loc[M["批"] == "B", c].sum()), lo[i], hi[i]) for i, c in enumerate(cats)), key=lambda r: -r[1])
out = ["# E　對小說平台有什麼期待（全部提到「平台」的留言，2026-12-08）", "",
       f"有期待或要求的 {n} 則（A 臺灣平台語境 {(M['批'] == 'A').sum()}、B 其他 {(M['批'] == 'B').sum()}），{len(den)} 串，最大串 {den.max()} 則。AI 單一判讀，未人工核對。", "",
       "| 期待 | 則數 | A | B | 占有期待者 | 按串重抽樣 95% |", "|---|---|---|---|---|---|"]
out += [f"| {c} | {k} | {x} | {y} | {k / n:.0%} | {p:.0%}–{q:.0%} |" for c, k, x, y, p, q in res]
path = os.path.join(glob.glob(os.path.join(ROOT, "面向", "E_*"))[0], "E_對平台的期待_全部_20261208.md")
open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))

t = pd.read_csv(os.path.join(ROOT, "data_processed", "ptt_comments.csv"), encoding="utf-8-sig")
pick = M.sample(30, random_state=2026)
sheet = pd.DataFrame({"列號": pick.index, "討論串標題": fp.loc[pick.index, "thread_title"].values,
                      "留言全文": [re.sub(r"[\x00-\x08\x0b-\x1f]", "", str(t.text[i]))[:3000] for i in pick.index],
                      "AI 的分類": ["、".join(c for c in cats if pick.loc[i, c]) for i in pick.index],
                      "你同意嗎（同意／不同意）": "", "你認為應該是": ""})
os.makedirs(os.path.join(ROOT, "人工核對資料"), exist_ok=True)
with pd.ExcelWriter(os.path.join(ROOT, "人工核對資料", "核對表_期待分類_20261208.xlsx")) as x:
    sheet.to_excel(x, index=False, sheet_name="核對")
    pd.DataFrame({"類別": cats}).to_excel(x, index=False, sheet_name="類別清單")
