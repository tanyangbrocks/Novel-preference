"""面向 D：蒙地卡羅模擬，取代第 6 章與第 9 章的三點情境。
把市場推估的每個參數改成機率分布，抽樣 50,000 次，得到 SAM 與 SOM 的分布、損益兩平的機率，以及完全資訊的價值 EVPI。
分布（皆為假設或由調查推得）：
  小說平台使用者占比：Beta（146 人／2,000 人，確切的抽樣誤差）
  每月電子閱讀消費：對 146 位小說平台使用者的金額組距中點做自助法重抽，最高組（1,001 元以上）在 1,001–1,500 元均勻抽樣（推估）
  自述金額校正係數：三角分布（0.17、0.21、0.24）；網路小說占比：三角分布（0.2、0.4、0.6）；新平台取得比例：三角分布（2%、5%、19%）（假設）
平台抽成 30%，固定成本 300、500、1,000 萬元，期間 3 年，皆為假設；各參數視為彼此獨立。
numpy 實作（scipy 的原生元件被這台電腦的應用程式控制原則封鎖）。
輸出：面向/D_商業環境/D_蒙地卡羅_20261130.csv、D_蒙地卡羅_20261130.md、report/figures/fig14_montecarlo.png
"""
import csv
import io
import os
import sys

import numpy as np
import pandas as pd
from plotnine import aes, element_text, facet_wrap, geom_col, geom_vline, ggplot, labs, scale_fill_identity, scale_x_continuous, theme

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
_real = sys.stdout


class _Quiet(io.TextIOBase):
    def reconfigure(self, **kw):
        pass

    def write(self, t):
        return len(t)


sys.stdout = _Quiet()
import d_market_estimate as M  # noqa: E402
sys.stdout = _real
from fig_style import ACCENT, MAIN, theme_report  # noqa: E402


def P(*a):
    return os.path.join(ROOT, *a)


rng = np.random.default_rng(20261130)
N = 50_000
POP = M.POP
TAU, H = 0.30, 3
import d_cost_bottom_up as C  # noqa: E402

NET = TAU - C.PAY_FEE
COSTS = {k: round(v["total"], -4) for k, v in C.res.items()}

us = rng.beta(M.n_net + 0.5, M.n - M.n_net + 0.5, N)
mask = (M.ebook & M.net).values
raw = M.df["E12ab_C2_slice"][mask].values.astype(int)
base = np.array([M.MID[v] for v in raw], dtype=float)
top = raw == 12
idx = rng.integers(0, len(raw), size=(N, len(raw)))
vals = base[idx]
topdraw = rng.uniform(1001, 1500, size=(N, len(raw)))
vals = np.where(top[idx], topdraw, vals)
monthly = vals.mean(axis=1)
def tri_ppf(u, a, c, b):
    fc = (c - a) / (b - a)
    return np.where(u < fc, a + np.sqrt(u * (b - a) * (c - a)), b - np.sqrt((1 - u) * (b - a) * (b - c)))


def simulate(mode, cap_par):
    """mode：'獨立' 或 '同向'（校正係數、網路小說占比、取得比例共用同一個分位數，極端值一起出現）。"""
    if mode == "同向":
        u = rng.uniform(0, 1, N)
        u1 = u2 = u3 = u
    else:
        u1, u2, u3 = rng.uniform(0, 1, N), rng.uniform(0, 1, N), rng.uniform(0, 1, N)
    calib = tri_ppf(u1, 0.17, 0.21, 0.24)
    novel = tri_ppf(u2, 0.2, 0.4, 0.6)
    cap = tri_ppf(u3, *cap_par)
    sam = POP * us * monthly * 12 * calib * novel
    return sam, sam * cap, sam * cap * NET, calib, novel, cap


VARIANTS = {
    "A 獨立，取得 2%／5%／19%": ("獨立", (0.02, 0.05, 0.19)),
    "B 同向，取得 2%／5%／19%": ("同向", (0.02, 0.05, 0.19)),
    "C 獨立，取得 0.5%／2%／10%": ("獨立", (0.005, 0.02, 0.10)),
    "D 同向，取得 0.5%／2%／10%": ("同向", (0.005, 0.02, 0.10)),
}
SIM = {k: simulate(*v) for k, v in VARIANTS.items()}
sam, som, rev, calib, novel, cap = SIM["A 獨立，取得 2%／5%／19%"]

pct = (5, 25, 50, 75, 95)
rows = []
for name, arr, unit, div in (("SAM（網路小說年消費）", sam, "億元", 1e8), ("SOM（新平台可取得）", som, "萬元", 1e4), ("平台年收入（SOM×27.25%）", rev, "萬元", 1e4)):
    q = np.percentile(arr, pct) / div
    rows.append([name, unit] + [f"{x:,.1f}" for x in q] + [f"{arr.mean() / div:,.1f}"])
vr = []
for vn, (vsam, vsom, vrev, *_) in SIM.items():
    q = np.percentile(vsam, (5, 50, 95)) / 1e8
    vr.append((vn, *q))
prob = []
for vn, (vsam, vsom, vrev, *_) in SIM.items():
    for cn, c in COSTS.items():
        net = H * (vrev - c)
        emv = net.mean()
        evpi = np.maximum(0, net).mean() - max(0, emv)
        prob.append([vn, cn, c / 1e4, float((vrev >= c).mean()), emv / 1e4, evpi / 1e4, float(np.median(vsam) / 1e8), float(np.median(vsom) / 1e4)])

# 敏感度：各輸入與 SAM 的等級相關
inputs = {"小說平台使用者占比": us, "每月電子閱讀消費": monthly, "自述金額校正係數": calib, "網路小說占比": novel}
def rank(x):
    return pd.Series(x).rank().values
rs = rank(sam)
sens = []
for k, v in inputs.items():
    sens.append((k, float(np.corrcoef(rank(v), rs)[0, 1])))
sens.sort(key=lambda x: -abs(x[1]))

with open(P("面向", "D_商業環境", "D_蒙地卡羅_20261130.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["類別", "項目", "P5", "P25", "中位數", "P75", "P95", "平均", "單位"])
    for r in rows:
        w.writerow(["分布", r[0], *r[2:7], r[7], r[1]])
    for vn, cn, c, pb, emv, evpi, ms, mo in prob:
        w.writerow(["損益兩平", f"{vn}；固定成本 {c:,.0f} 萬／年（{cn}）", "", "", f"收入達損益兩平的機率 {pb:.0%}", "", "", f"3 年期望淨額 {emv:,.0f} 萬；EVPI {evpi:,.0f} 萬", "萬元"])
    for k, v in sens:
        w.writerow(["敏感度", f"{k} 與 SAM 的等級相關", "", "", f"{v:.2f}", "", "", "", ""])

# 圖：SAM 與 SOM 的分布（對數座標）
def hist(arr, div, label, color):
    lg = np.log10(arr / div)
    h, e = np.histogram(lg, bins=48)
    return pd.DataFrame({"x": (e[:-1] + e[1:]) / 2, "密度": h / h.sum(), "面板": label, "fill": color})

sam_bil = np.log10(sam / 1e8)
som_bil = np.log10(som / 1e8)
d1 = hist(sam, 1e8, "SAM　網路小說年消費（億元）", MAIN)
d2 = hist(som, 1e8, "SOM　新平台可取得（億元）", MAIN)
dd = pd.concat([d1, d2])
dd["面板"] = pd.Categorical(dd["面板"], categories=["SAM　網路小說年消費（億元）", "SOM　新平台可取得（億元）"], ordered=True)
be = COSTS["基準"] / NET / 1e8   # 基準成本的損益兩平消費額（億元）
vl = pd.DataFrame({"x": [np.log10(np.median(sam) / 1e8), np.log10(np.median(som) / 1e8), np.log10(be)],
                   "面板": pd.Categorical(["SAM　網路小說年消費（億元）", "SOM　新平台可取得（億元）", "SOM　新平台可取得（億元）"], categories=list(dd["面板"].cat.categories), ordered=True)})
tick_vals = [0.01, 0.1, 1, 10, 100]
p = (ggplot(dd, aes("x", "密度", fill="fill")) + geom_col(width=0.04) + scale_fill_identity()
     + geom_vline(data=vl.iloc[:2], mapping=aes(xintercept="x"), color=ACCENT, size=1)
     + geom_vline(data=vl.iloc[2:], mapping=aes(xintercept="x"), color="#222222", linetype="dashed", size=0.9)
     + facet_wrap("~面板", scales="free", ncol=2)
     + scale_x_continuous(breaks=[np.log10(v) for v in tick_vals], labels=[f"{v:g}" for v in tick_vals])
     + labs(title="蒙地卡羅模擬：網路小說市場與新平台可取得的規模", x="億元新臺幣／年（對數座標）", y="抽樣比例",
            caption=f"抽樣 {N:,} 次。橘線為中位數；黑色虛線是基準成本 {COSTS['基準']/1e4:,.0f} 萬元／年所需的消費額（{be * 1e4:,.0f} 萬元，抽成 30% 扣金流 2.75%）。" + chr(10) + "此為各參數獨立的情形（變體 A），其餘變體見第 9 章與附錄。")
     + theme_report((11, 4.6)) + theme(plot_caption=element_text(size=8, ha="left", linespacing=1.6, margin={"t": 10})))
p.save(P("report", "figures", "fig14_montecarlo.png"), dpi=160, verbose=False)

tb = "\n".join(f"| {r[0]} | {r[1]} | " + " | ".join(r[2:8]) + " |" for r in rows)
pb = chr(10).join(f"| {vn} | {cn}（{c:,.0f}） | {ms:,.1f} | {mo:,.0f} | {x:.0%} | {emv:,.0f} | {evpi:,.0f} |" for vn, cn, c, x, emv, evpi, ms, mo in prob)
vrt = chr(10).join(f"| {a} | {b:,.1f} | {c:,.1f} | {d:,.1f} |" for a, b, c, d in vr)
sn = "\n".join(f"| {k} | {v:.2f} |" for k, v in sens)
md = f"""# D　蒙地卡羅模擬（2026-11-30）

把市場推估的每個參數改成機率分布，抽樣 {N:,} 次。小說平台使用者占比與每月消費由調查資料推得（Beta 與自助法）；校正係數、網路小說占比、取得比例是三角分布的假設；抽成 30%（扣金流手續費 2.75%）與期間 {H} 年是假設，固定成本由薪資與編制推估；各參數視為獨立。

## 分布
| 量 | 單位 | P5 | P25 | 中位數 | P75 | P95 | 平均 |
|---|---|---|---|---|---|---|---|
{tb}

## 四種假設變體下的損益兩平機率與完全資訊的價值（{H} 年）
變體 A 是原設定（各參數獨立）；B 讓校正係數、網路小說占比、取得比例同向變動（極端值一起出現，類似三點情境）；C、D 把取得比例改成較保守的 0.5%、2%、10%。
| 變體 | 成本情境（萬／年） | SAM 中位數（億） | SOM 中位數（萬） | 損益兩平機率 | 直接進入期望淨額（萬） | EVPI（萬） |
|---|---|---|---|---|---|---|
{pb}

## 各變體的 SAM 區間（億元）
| 變體 | P5 | 中位數 | P95 |
|---|---|---|---|
{vrt}

## 敏感度（各輸入與 SAM 的等級相關）
| 輸入 | 等級相關 |
|---|---|
{sn}

## 限制
- 參數分布多為假設；各參數獨立，現實中校正係數與網路小說占比可能相關。
- 沒有成長曲線、留存與行銷成本；固定成本是三個點，不是分布。
"""
open(P("面向", "D_商業環境", "D_蒙地卡羅_20261130.md"), "w", encoding="utf-8").write(md)
print(md)
