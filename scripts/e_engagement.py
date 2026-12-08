"""面向 E：每則期待留言的「投入程度」分數（1 至 10），並按長度平衡。2026-12-08。

對象：針對臺灣平台、有期待或要求的留言（e_expectations_fine.csv，臺灣＝True）。
十項各 1 分：
  1 提到這件事（每則都有）
  2 明講「需要、應該、希望」　3 說它是關鍵或前提　4 說明理由　5 舉實例或親身經驗　6 提出具體做法　7 講到行動後果
  　（2 至 7 由 AI 逐則閱讀判定，記在下面 MANUAL；長留言讀前 300 字與末 110 字）
  8 程度詞　9 貶抑詞或粗話　10 反問、驚嘆　（8 至 10 由下面的詞表比對，任何人重跑結果相同）
長度平衡：分短（40 字以內）與長（40 字以上）兩組，分數減去同組平均。中段字數的留言太少，不另分組。
分數是整則留言的，同一則提到多項期待時，各項共用同一分數。量的是「講得多投入」，不等於「多在意」；未人工核對。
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
unknown = set(items) - set(ids)
assert not unknown, unknown


def clean(i):
    s = " ".join(l for l in str(t.text[i]).split("\n") if not l.lstrip().startswith(("：", ":", "※", ">", "--")))
    s = re.sub(r"https?://\S+", "", s).split("window.dataLayer")[0]
    return re.sub(r"\s+", "", s)


rows = []
for i in ids:
    s = clean(i)
    manual = len(items.get(i, ()))
    auto = [bool(re.search(p, s)) for p in (P8, P9, P10)]
    rows.append({"列號": i, "字數": len(s), "人讀項": manual, "第8": int(auto[0]), "第9": int(auto[1]), "第10": int(auto[2]),
                 "分數": 1 + manual + sum(auto)})
d = pd.DataFrame(rows)
d["組"] = d["字數"].map(lambda n: "短" if n <= 40 else "長")
d["平衡分"] = d["分數"] - d.groupby("組")["分數"].transform("mean")
d.to_csv(os.path.join(ROOT, "data_processed", "e_engagement.csv"), index=False, encoding="utf-8-sig")

m = ex.merge(d[["列號", "平衡分", "分數"]], on="列號")
m = m[~m["期待"].str.startswith("籠統")]
g = m.groupby("期待").agg(則=("列號", "nunique"), 平均=("平衡分", "mean"), 原始=("分數", "mean")).sort_values("則", ascending=False)
out = ["# E　期待留言的投入程度（2026-12-08，第 2 至 7 項為 AI 判讀、未核對；8 至 10 項為詞表比對）", "",
       "做法見 scripts/e_engagement.py。", "",
       f"留言 {len(d)} 則：短 {int((d['組'] == '短').sum())} 則（平均 {d.loc[d['組'] == '短', '分數'].mean():.1f} 分）、"
       f"長 {int((d['組'] == '長').sum())} 則（平均 {d.loc[d['組'] == '長', '分數'].mean():.1f} 分）。原始分數範圍 {d['分數'].min()}–{d['分數'].max()}。",
       f"圖上的點（一則提到一項期待）：{len(m)}。", "",
       "| 期待 | 則數 | 平衡後平均 | 原始平均 |", "|---|---|---|---|"]
out += [f"| {k} | {int(r.則)} | {r.平均:+.2f} | {r.原始:.1f} |" for k, r in g.iterrows()]
path = os.path.join(glob.glob(os.path.join(ROOT, "面向", "E_*"))[0], "E_期待投入程度_20261208.md")
open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
