"""面向 A：用 2025 年消費趨勢調查原始資料做邏輯迴歸（課堂：廣義線性模型，二元 y），回答「誰是小說平台使用者、誰有付費」。
模型一（全體 2,000 人）：y＝近一年用過小說相關平台（代理網路小說讀者）。
模型二（電子圖書讀者 694 人）：y＝每月有電子閱讀消費（E12ab 組距大於 0）。
自變數：女性、年齡（組別碼）、學歷（4 級）、個人月收入（組別碼）、北部居住；模型二另加「用過小說相關平台」。
全部未加權、網路樣本；係數是描述關聯，不是因果。
邏輯迴歸以 numpy 的 IRLS 實作（statsmodels 依賴的 scipy 在這台電腦被封鎖），p 值用常態近似的 Wald 檢定。
輸出：面向/A_讀者偏好與消費/A_邏輯迴歸_20261130.csv、A_邏輯迴歸_20261130.md
"""
import os
import re
import sys

import math

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(ROOT, "data_raw", "taicca", "2025_消費趨勢調查", "2025.trend_consumer.xlsx")
CACHE = os.path.join(ROOT, "data_processed", "raw_A_demo.pkl")
NEED = re.compile(r"(No|S[1-8]|E22_C1_slice\d+|E12ab_C2_slice)$")


def load():
    if os.path.exists(CACHE):
        return pd.read_pickle(CACHE)
    df = pd.read_excel(XLSX, sheet_name="Raw Data", usecols=lambda c: bool(NEED.match(str(c))))
    df.to_pickle(CACHE)
    return df


df = load()
plat = [c for c in df.columns if c.startswith("E22_C1_slice")]
ebook = df[plat].notna().any(axis=1)
NOVEL = ["E22_C1_slice12", "E22_C1_slice16", "E22_C1_slice17", "E22_C1_slice39", "E22_C1_slice47",
         "E22_C1_slice52", "E22_C1_slice53", "E22_C1_slice54", "E22_C1_slice55", "E22_C1_slice56"]
net = (df[[c for c in NOVEL if c in df]].fillna(0) == 1).any(axis=1).astype(int)
X = pd.DataFrame({
    "女性": (df["S1"] == 2).astype(int),
    "年齡組（每 5 歲一級）": df["S2"].astype(float),
    "學歷（4 級）": df["S7"].astype(float),
    "月收入組（每 1 萬一級）": df["S8"].astype(float),
    "居住北部": df["S3"].between(1, 7).astype(int),
})
ok = X.notna().all(axis=1)


def irls(Xm, y, iters=50):
    """邏輯迴歸（牛頓法／IRLS）。scipy 的原生元件被這台電腦的應用程式控制原則封鎖，所以只用 numpy 自行實作。"""
    A = np.column_stack([np.ones(len(Xm)), Xm.values.astype(float)])
    yy = y.values.astype(float)
    beta = np.zeros(A.shape[1])
    for _ in range(iters):
        eta = A @ beta
        mu = 1 / (1 + np.exp(-eta))
        W = mu * (1 - mu)
        H = A.T @ (A * W[:, None])
        step = np.linalg.solve(H, A.T @ (yy - mu))
        beta = beta + step
        if np.max(np.abs(step)) < 1e-9:
            break
    mu = 1 / (1 + np.exp(-(A @ beta)))
    cov = np.linalg.inv(A.T @ (A * (mu * (1 - mu))[:, None]))
    ll = float(np.sum(yy * np.log(mu) + (1 - yy) * np.log(1 - mu)))
    p0 = yy.mean()
    ll0 = float(len(yy) * (p0 * np.log(p0) + (1 - p0) * np.log(1 - p0)))
    return beta, np.sqrt(np.diag(cov)), mu, 1 - ll / ll0


def fit(y, Xm, name):
    beta, se, p, r2 = irls(Xm, y)
    out = []
    for i, k in enumerate(Xm.columns, start=1):
        z = beta[i] / se[i]
        pv = math.erfc(abs(z) / math.sqrt(2))
        out.append({"模型": name, "變數": k, "勝算比": math.exp(beta[i]), "下限": math.exp(beta[i] - 1.96 * se[i]), "上限": math.exp(beta[i] + 1.96 * se[i]), "p": pv})
    thr = y.mean()
    pred = (p >= thr).astype(int)
    tp = int(((pred == 1) & (y.values == 1)).sum()); fp = int(((pred == 1) & (y.values == 0)).sum())
    tn = int(((pred == 0) & (y.values == 0)).sum()); fn = int(((pred == 0) & (y.values == 1)).sum())
    order = pd.Series(p).rank().values
    n1, n0 = int((y == 1).sum()), int((y == 0).sum())
    auc = (order[(y == 1).values].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
    summ = {"模型": name, "n": len(y), "y 為 1 的比例": y.mean(), "McFadden R²": r2,
            "AUC": auc, "準確率（門檻＝y 的比例）": (tp + tn) / len(y), "基準（全猜多數）": max(y.mean(), 1 - y.mean()),
            "TP": tp, "FP": fp, "TN": tn, "FN": fn}
    return out, summ


o1, s1 = fit(net[ok], X[ok], "一：用過小說相關平台（全體）")
mask2 = ok & ebook & df["E12ab_C2_slice"].notna()
X2 = X[mask2].copy()
X2["用過小說相關平台"] = net[mask2]
y2 = (df.loc[mask2, "E12ab_C2_slice"] > 1).astype(int)
o2, s2 = fit(y2, X2, "二：每月有電子閱讀消費（電子圖書讀者）")

pd.DataFrame(o1 + o2).to_csv(os.path.join(ROOT, "面向", "A_讀者偏好與消費", "A_邏輯迴歸_20261130.csv"), index=False, encoding="utf-8-sig")
S = pd.DataFrame([s1, s2])


def tab(o):
    return "\n".join(f"| {r['變數']} | {r['勝算比']:.2f} | {r['下限']:.2f}–{r['上限']:.2f} | {r['p']:.3f} |" for r in o)


md = f"""# A　誰是小說平台使用者、誰有付費（邏輯迴歸，2026-11-30）

資料：2025 年消費趨勢調查原始資料，未加權網路樣本。勝算比大於 1 表示該變數增加時 y 為 1 的勝算較高。係數是關聯，不是因果。

## 模型一：用過小說相關平台（全體 n={s1['n']}，y 為 1 的比例 {s1['y 為 1 的比例']:.1%}）
| 變數 | 勝算比 | 95% 區間 | p |
|---|---|---|---|
{tab(o1)}

McFadden R²＝{s1['McFadden R²']:.3f}，AUC＝{s1['AUC']:.2f}；以 y 的比例為門檻的混淆矩陣：TP {s1['TP']}、FP {s1['FP']}、TN {s1['TN']}、FN {s1['FN']}，準確率 {s1['準確率（門檻＝y 的比例）']:.1%}（全猜多數是 {s1['基準（全猜多數）']:.1%}）。

## 模型二：每月有電子閱讀消費（電子圖書讀者 n={s2['n']}，y 為 1 的比例 {s2['y 為 1 的比例']:.1%}）
| 變數 | 勝算比 | 95% 區間 | p |
|---|---|---|---|
{tab(o2)}

McFadden R²＝{s2['McFadden R²']:.3f}，AUC＝{s2['AUC']:.2f}；混淆矩陣：TP {s2['TP']}、FP {s2['FP']}、TN {s2['TN']}、FN {s2['FN']}，準確率 {s2['準確率（門檻＝y 的比例）']:.1%}（全猜多數是 {s2['基準（全猜多數）']:.1%}）。

## 限制
- 網路樣本、未加權，偏重度讀者；結果不能推到全體民眾。
- p 值為 Wald 檢定的常態近似；邏輯迴歸以 numpy 實作。
- 小說相關平台使用者只有 {int(net.sum())} 人，區間寬。
- 自變數只有人口特徵，沒有閱讀偏好或平台體驗。
"""
open(os.path.join(ROOT, "面向", "A_讀者偏好與消費", "A_邏輯迴歸_20261130.md"), "w", encoding="utf-8").write(md)
print(md)
