"""面向 E：期待分類中，哪些針對臺灣的小說平台（AI 依討論串主題與留言內容判定，2026-12-08）。

A 批（嚴格相關的 105 則）原本就是臺灣平台語境。B 批中列在 TW 的是針對臺灣平台（含臺灣業者的墨書、POPO、KadoKado、原創星球），
其餘為中國平台或泛指。
輸出：面向/E_網路討論/E_期待_臺灣與其他_20261208.md
"""
import glob
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TW = {435, 436, 428, 565, 694, 4773, 4774, 5011, 5159, 5348, 5360, 7086, 7588, 7603, 8279, 8340, 8437, 8456, 8463, 8473, 9237,
      11067, 11094, 11096, 11104, 11106, 11114, 11133, 11143, 11145, 11243, 11253, 11262, 11286, 11288, 11291, 11299, 11318,
      13878, 16207, 16208, 22308, 33548, 50572}
M = pd.read_csv(os.path.join(ROOT, "data_processed", "e_expectations_all.csv"), encoding="utf-8-sig", index_col=0)
cats = [c for c in M.columns if c not in ("討論串", "批")]
M["臺灣"] = (M["批"] == "A") | M.index.isin(TW)
t, o = M[M["臺灣"]], M[~M["臺灣"]]
ink = [i for i in t.index if i in range(11067, 11319)]
out = ["# E　期待分類：針對臺灣平台與其他（2026-12-08，AI 判定，未人工核對）", "",
       f"針對臺灣 {len(t)} 則（{t['討論串'].nunique()} 串），中國平台或泛指 {len(o)} 則（{o['討論串'].nunique()} 串）。針對臺灣的之中有 {len(ink)} 則來自墨書平台的兩串。", "",
       "| 期待 | 臺灣 | 臺灣占比 | 臺灣（不含墨書串） | 其他 |", "|---|---|---|---|---|"]
t2 = t.drop(ink)
for c in sorted(cats, key=lambda c: -t[c].sum()):
    out.append(f"| {c} | {int(t[c].sum())} | {t[c].mean():.0%} | {int(t2[c].sum())} | {int(o[c].sum())} |")
path = os.path.join(glob.glob(os.path.join(ROOT, "面向", "E_*"))[0], "E_期待_臺灣與其他_20261208.md")
open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
