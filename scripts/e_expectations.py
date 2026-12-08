"""面向 E：提到臺灣平台的 105 則留言，對平台「有什麼期待或要求」（AI 單一判讀，可複選，2026-12-08 全文重讀重編）。

明說的期待與抱怨中明確指向的要求都算；業者自己的宣傳（第 42、92、95 則）不算。
輸出：data_processed/e_expectations.csv（本機）、面向/E_網路討論/E_對平台的期待_20261208.md
"""
import glob
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATS = {  # 類別: 留言序號（依 e_platform_stance.csv 的順序，1 起）
    "作者拿得到穩定收益": [2, 7, 38, 41, 54, 57, 58, 74, 85, 86, 91, 99],
    "有讀者、流量與曝光": [12, 37, 40, 54, 55, 69, 70, 71, 81, 82, 86, 99],
    "作品夠多、夠好看": [19, 27, 28, 32, 36, 45, 50, 57, 84, 86, 87],
    "平台成熟、用心經營": [12, 23, 31, 49, 53, 60, 62, 68, 90, 91, 93, 102],
    "創作自由、作者安全": [5, 13, 14, 19, 21, 24, 27, 47, 52, 59, 61],
    "付款方便、價格合理": [14, 16, 29, 30, 31, 33, 41, 86],
    "改編、翻譯與外銷出路": [4, 34, 44, 46, 74, 78, 79, 88],
    "合約公平、版權保障": [14, 47, 78, 97],
    "編輯培養、比賽": [26, 38, 39, 88],
    "讀者社群、推薦交流": [36, 37, 40, 51, 91],
    "處理盜版": [14, 16, 17],
}
st = pd.read_csv(os.path.join(ROOT, "data_processed", "e_platform_stance.csv"))
M = pd.DataFrame(0, index=range(1, len(st) + 1), columns=list(CATS))
for c, ids in CATS.items():
    M.loc[ids, c] = 1
M["討論串"] = st["討論串"].values
M.to_csv(os.path.join(ROOT, "data_processed", "e_expectations.csv"), encoding="utf-8-sig")
has = M[list(CATS)].sum(axis=1) > 0
sub = M[has]
n = len(sub)
g = sub.groupby("討論串")
num, den = g[list(CATS)].sum(), g.size()
rng = np.random.default_rng(2026)
w = rng.multinomial(len(den), np.ones(len(den)) / len(den), size=20000)
S = (w @ num.values) / (w @ den.values)[:, None]
lo, hi = np.percentile(S, [2.5, 97.5], axis=0)
big = den.idxmax()
rest = num.drop(big).sum() / den.drop(big).sum()
rows = sorted(((c, int(sub[c].sum()), lo[i], hi[i], rest[c]) for i, c in enumerate(CATS)), key=lambda r: -r[1])
out = ["# E　對臺灣平台有什麼期待（2026-12-08，AI 單一判讀、可複選、未人工核對）", "",
       f"105 則中有期待或要求的 {n} 則、{len(den)} 串（最大串 {den.max()} 則）。", "",
       "| 期待 | 則數 | 占有期待者 | 按串重抽樣 95% | 拿掉最大串 |", "|---|---|---|---|---|"]
out += [f"| {c} | {k} | {k / n:.0%} | {a:.0%}–{b:.0%} | {r:.0%} |" for c, k, a, b, r in rows]
S1 = set(st.index[st["代碼"] == "S1"] + 1)
out += ["", f"原先歸為「期待或支持」的 {len(S1)} 則中，有具體要求者 {len(S1 & set(sub.index))} 則；有具體要求的 {n} 則中，原先歸為期待或支持的只有 {len(S1 & set(sub.index))} 則。"]
path = os.path.join(glob.glob(os.path.join(ROOT, "面向", "E_*"))[0], "E_對平台的期待_20261208.md")
open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
