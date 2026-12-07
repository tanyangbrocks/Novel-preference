"""讀回研究者填好的核對表，重算態度比例與相關性、原因類別的一致程度。
輸入：人工核對資料/核對表_E4與F1_20261207.xlsx（黃色欄由研究者填；留空視為同意 AI）。
輸出：終端機摘要；不改任何資料檔，數字確認後再同步第 7 章。
"""
import math
import os
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XL = os.path.join(ROOT, "人工核對資料", "核對表_E4與F1_20261207.xlsx")


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h


st = pd.read_excel(XL, sheet_name="F1 態度")
st["最終"] = st["你的代碼"].fillna(st["AI 代碼"])
changed = (st["最終"] != st["AI 代碼"]).sum()
print(f"F1：105 則中 {changed} 則改判；已填 {st['你的代碼'].notna().sum()} 則")
print("AI 判讀分布", st["AI 代碼"].value_counts().sort_index().to_dict())
print("核對後分布", st["最終"].value_counts().sort_index().to_dict())
for label, col in (("AI", "AI 代碼"), ("核對後", "最終")):
    v = st[col]
    k, n = (v == "S1").sum(), v.isin(["S1", "S2", "S3"]).sum()
    p, lo, hi = wilson(k, n)
    print(f"{label}：表態 {n} 則，期待臺灣平台 {k} 則 = {p:.1%}（Wilson 95% {lo:.1%} 至 {hi:.1%}）")

e4 = pd.read_excel(XL, sheet_name="E4 相關與原因")
done = e4["你的相關性"].notna()
print(f"\nE4：已填相關性 {done.sum()} / {len(e4)}")
if done.any():
    sub = e4[done]
    for who, col in (("初分", "初分相關性"), ("第二次判讀", "第二次判讀")):
        a = (sub[col].astype(str).str.startswith("Y")) == (sub["你的相關性"] == "Y")
        print(f"與{who}的相關性一致：{a.sum()}／{len(sub)}")
    y0 = sub[sub["初分相關性"] == "Y"]
    if len(y0):
        k = (y0["你的相關性"] == "Y").sum()
        p, lo, hi = wilson(k, len(y0))
        print(f"初分 Y 經你核對仍為相關：{k}／{len(y0)} = {p:.0%}（{lo:.0%} 至 {hi:.0%}）")
