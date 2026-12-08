"""面向 E：原因分類與對臺灣平台態度的穩健性檢查。

以討論串為單位重抽樣（同一串的留言不獨立），抽樣 20,000 次；另做拿掉最大串、逐串剔除與誤判敏感度。
原因分類與態度都是 AI 初分，重抽樣只處理「樣本由哪些討論串組成」的不確定，處理不了編碼錯誤。
輸出：面向/E_網路討論/E_穩健性檢查_20261208.md（資料夾不存在時放在 面向/）
"""
import glob
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = 20000
rng = np.random.default_rng(2026)
out = ["# E　網路討論穩健性檢查（2026-12-08）", ""]


def boot(num, den):
    """num、den：每串的分子（n 串 × k）與分母（n 串）。回傳重抽樣比例（B × k）。"""
    n = len(den)
    w = rng.multinomial(n, np.ones(n) / n, size=B)
    return (w @ num) / np.maximum(w @ den, 1)[:, None]


# 原因分類
fp = pd.read_csv(os.path.join(ROOT, "data_processed", "e_coding_firstpass.csv"))
fp = fp[fp["relevant_firstpass"] == "Y"].copy()
lists = fp["reasons"].fillna("").apply(lambda r: [t.split(" ", 1)[-1] for t in r.split("|") if t])
cats = [c for c, _ in pd.Series([t for l in lists for t in l]).value_counts().items()]
for c in cats:
    fp[c] = lists.apply(lambda l: int(c in l))
g = fp.groupby("thread_key")
num, den = g[cats].sum(), g.size()
big = den.idxmax()
full = num.sum() / den.sum()
rest = num.drop(big).sum() / den.drop(big).sum()
S = boot(num.values, den.values)
rank = (-S).argsort(axis=1).argsort(axis=1) + 1
out += [f"## 原因分類（相關留言 {len(fp)} 則、{len(den)} 串；最大串 {den.max()} 則）",
        "| 原因 | 占比 | 95% 區間（按串重抽樣） | 進前三名的機率 | 拿掉最大串 |", "|---|---|---|---|---|"]
for i, c in enumerate(cats):
    lo, hi = np.percentile(S[:, i], [2.5, 97.5])
    out.append(f"| {c} | {full[c]:.1%} | {lo:.1%}–{hi:.1%} | {(rank[:, i] <= 3).mean():.0%} | {rest[c]:.1%} |")
q = [i for i, c in enumerate(cats) if "作品品質" in c][0]
out.append("")
for name in cats[:3]:
    i = cats.index(name)
    out.append(f"- 「{name}」多於「{cats[q]}」的機率：{(S[:, i] > S[:, q]).mean():.1%}")
top = [cats.index(c) for c in cats[:3]]
out.append(f"- 第 1 名多於第 2 名的機率：{(S[:, top[0]] > S[:, top[1]]).mean():.0%}；第 3 名多於第 4 名：{(S[:, top[2]] > S[:, cats.index(cats[3])]).mean():.0%}")
out.append(f"- 拿掉最大串後的排序：{'、'.join(rest.sort_values(ascending=False).index)}")
out.append("")

# 態度
st = pd.read_csv(os.path.join(ROOT, "data_processed", "e_platform_stance.csv"))
v = st[st["代碼"].isin(["S1", "S2", "S3"])]
g = v.groupby("討論串")
y, n = g["代碼"].apply(lambda s: (s == "S1").sum()), g.size()
p = y.sum() / n.sum()
S = boot(y.values[:, None], n.values)[:, 0]
lo, hi = np.percentile(S, [2.5, 97.5])
bg = n.idxmax()
loo = [(y.sum() - y[t]) / (n.sum() - n[t]) for t in n.index]
out += [f"## 對臺灣平台的態度（表態 {n.sum()} 則、{len(n)} 串；最大串 {n.max()} 則）",
        f"- 期待或支持：{y.sum()}／{n.sum()}＝{p:.1%}；按串重抽樣 95% 區間 {lo:.1%}–{hi:.1%}",
        f"- 期待者少於三成的機率：{(S < 0.3).mean():.1%}；少於一半：{(S < 0.5).mean():.1%}",
        f"- 拿掉最大串：{(y.sum() - y[bg]) / (n.sum() - n[bg]):.1%}；逐串剔除範圍 {min(loo):.1%}–{max(loo):.1%}",
        f"- 期待者來自 {int((y > 0).sum())} 串", "", "| 若有 k 則原判不期待者應改為期待 | 比例 |", "|---|---|"]
for k in (3, 6, 10, 15, 21):
    out.append(f"| {k} | {(y.sum() + k) / n.sum():.0%} |")
dirs = glob.glob(os.path.join(ROOT, "面向", "E_*"))
path = os.path.join(dirs[0] if dirs else os.path.join(ROOT, "面向"), "E_穩健性檢查_20261208.md")
open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
