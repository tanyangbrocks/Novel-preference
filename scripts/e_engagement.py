"""面向 E：每則期待留言的「投入程度」分數（1 至 10）。2026-12-08 定案：分兩級、各用七項，不做長度扣減。

共同四項：提到、明講需要或希望、說它是關鍵或前提、說明理由。
短（40 字以內）另加三項語氣：程度詞、貶抑或粗話、反問或驚嘆（詞表比對）。
長（超過 40 字，含具名創作者長文）另加三項：舉實例、提具體做法、講行動後果。
分數＝1＋（符合項數−1）×1.5。兩級量的不完全是同一件事，分數只宜在同級內比較。
第 2 至 7 項由 AI 讀全文判定（MANUAL，編號 2 至 7），未人工核對。
輸出：data_processed/e_engagement.csv（本機）、面向/E_網路討論/E_期待投入程度_20261208.md
"""
import glob
import os
import re

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P8 = r"超|非常|很|太|完全|根本|真的|絕對|極|一堆|最"
P9 = r"爛|垃圾|鬼島|慣老闆|糞|臭|笑死|激掰|靠北|白痴|智障|媽的|他媽|廢物|黑心|苛"
P10 = r"[?？!！]|難道|憑什麼|怎麼可能"
MANUAL_EXTRA = {4818: "6"}  # 全文重讀後補判
MANUAL = {  # 列號: 符合的第 2 至 7 項（未列者皆不符合）
    "4": [220, 300, 336, 341, 376, 428, 436, 468, 565, 612, 694, 728, 743, 836, 4425, 4647, 4773, 4827, 4985, 5004, 5039, 5042, 5159,
          5360, 5386, 5557, 5800, 5817, 6013, 7092, 7598, 7599, 8281, 8310, 8311, 8321, 8374, 8396, 8420, 8463, 8473, 8502, 8573,
          8622, 8912, 9745, 9850, 11082, 11094, 11104, 11106, 11253, 11299, 11302, 16208, 16677],
    "5": [372, 465, 613, 4960, 5003, 5040, 5041, 6621, 6623, 7594, 8277, 8314, 8913, 8932, 9237, 9953, 11067, 11262, 11327, 15869,
          15913, 33548],
    "3": [423, 435, 8429, 9934],
    "2": [11070, 11291],
    "6": [724, 5385, 7588, 7603, 8437, 9755, 22308],
    "45": [463, 481, 611, 4634, 4771, 4774, 5299, 5449, 5761, 5995, 8431, 8482, 8595, 8931, 9219, 9704, 11318],
    "34": [805, 8296, 8501, 11145],
    "46": [7605], "47": [8561, 11096, 11114, 11148, 11281], "57": [11143], "36": [8340], "26": [5011, 8282, 8613],
    "245": [4213], "345": [697, 4818, 5161, 5345, 5450, 5698, 7086, 8442, 8576, 11136, 11288, 11326],
    "456": [801, 5513, 6549, 8262, 8456, 10049, 11468], "246": [5566],
    "2346": [721, 5792, 11286], "3456": [4982, 5362, 8485], "2345": [5321, 5799], "4567": [9850, 13878],
    "23456": [5232, 5658, 5826, 11273],
}
ex = pd.read_csv(os.path.join(ROOT, "data_processed", "e_expectations_fine.csv"), encoding="utf-8-sig")
ex = ex[ex["臺灣"]]
t = pd.read_csv(os.path.join(ROOT, "data_processed", "ptt_comments.csv"), encoding="utf-8-sig")
items = {}
for key, ids in MANUAL.items():
    for i in ids:
        items.setdefault(i, set()).update(key)
ids = sorted(ex["列號"].unique())
for i, k in MANUAL_EXTRA.items():
    items.setdefault(i, set()).update(k)
unknown = set(items) - set(ids)
assert not unknown, unknown


def clean(i):
    s = " ".join(l for l in str(t.text[i]).split("\n") if not l.lstrip().startswith(("：", ":", "※", ">", "--")))
    s = re.sub(r"https?://\S+", "", s).split("window.dataLayer")[0]
    return re.sub(r"\s+", "", s)


rows = []
for i in ids:
    s = clean(i)
    it = items.get(i, set())
    level = "短" if len(s) <= 40 else "長"
    extra = sum(bool(re.search(p, s)) for p in (P8, P9, P10)) if level == "短" else sum(k in it for k in "567")
    hits = 1 + sum(k in it for k in "234") + extra
    rows.append({"列號": i, "字數": len(s), "組": level, "符合項": hits, "分數": 1 + (hits - 1) * 1.5})
d = pd.DataFrame(rows)
d.to_csv(os.path.join(ROOT, "data_processed", "e_engagement.csv"), index=False, encoding="utf-8-sig")

m = ex.merge(d[["列號", "分數"]], on="列號")
m = m[~m["期待"].str.startswith("籠統")]
g = m.groupby("期待").agg(則=("列號", "nunique"), 平均=("分數", "mean")).sort_values("則", ascending=False)
out = ["# E　期待留言的投入程度（2026-12-08，兩級各七項；AI 判讀部分未核對）", "", "做法見 scripts/e_engagement.py。", "",
       f"留言 {len(d)} 則：短 {int((d['組'] == '短').sum())} 則（平均 {d.loc[d['組'] == '短', '分數'].mean():.1f} 分）、"
       f"長 {int((d['組'] == '長').sum())} 則（平均 {d.loc[d['組'] == '長', '分數'].mean():.1f} 分）。分數範圍 {d['分數'].min():g}–{d['分數'].max():g}。", "",
       "| 期待 | 則數 | 平均分 |", "|---|---|---|"]
out += [f"| {k} | {int(r.則)} | {r.平均:.1f} |" for k, r in g.iterrows()]
path = os.path.join(glob.glob(os.path.join(ROOT, "面向", "E_*"))[0], "E_期待投入程度_20261208.md")
open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out[:6]))
