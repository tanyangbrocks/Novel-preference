"""面向 D：多階段決策樹（事前後驗分析）。比較不做、直接投入、只做問卷、只做原型、問卷後再決定五種策略，
由倒推法挑出期望淨額最高者。先驗分布是蒙地卡羅的四種變體（抽樣方式與 d_monte_carlo.py 相同、同一亂數種子）；
問卷與原型的結果假設為「真實年收入 × 對數常態誤差」。費用、誤差與成本是假設。
輸入：data_processed/raw_A_subset.pkl
輸出：面向/D_商業環境/D_多階段決策樹_20261213.csv、.md、report/figures/pro_seqtree.png
"""
import csv
import os
import sys

import numpy as np
import pandas as pd
from plotnine import (aes, element_blank, element_text, facet_wrap, geom_text, geom_tile, ggplot, labs,
                      scale_color_manual, scale_fill_manual, theme)

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from fig_style import ACCENT, theme_report  # noqa: E402

df = pd.read_pickle(os.path.join(ROOT, "data_processed", "raw_A_subset.pkl"))
plat = [c for c in df.columns if c.startswith("E22_C1_slice")]
ebook = df[plat].notna().any(axis=1)
NOVEL = [f"E22_C1_slice{i}" for i in (12, 16, 17, 39, 47, 52, 53, 54, 55, 56)]
net = (df[[c for c in NOVEL if c in df]].fillna(0) == 1).any(axis=1)
MID = {1: 0, 2: 50, 3: 150, 4: 250, 5: 350, 6: 450, 7: 550, 8: 650, 9: 750, 10: 850, 11: 950, 12: 1200}
N, POP, NETR, H = 50_000, 15_944_087, 0.30 - 0.0275, 3
COST = {"精簡3人": 406e4, "基準7人": 945e4, "擴大15人": 2093e4}

rng = np.random.default_rng(20261130)
us = rng.beta(int((ebook & net).sum()) + 0.5, len(df) - int((ebook & net).sum()) + 0.5, N)
mask = (ebook & net).values
raw = df["E12ab_C2_slice"][mask].values.astype(int)
base = np.array([MID[v] for v in raw], float)
idx = rng.integers(0, len(raw), size=(N, len(raw)))
topdraw = rng.uniform(1001, 1500, size=(N, len(raw)))
monthly = np.where((raw == 12)[idx], topdraw, base[idx]).mean(axis=1)


def tri(u, a, c, b):
    f = (c - a) / (b - a)
    return np.where(u < f, a + np.sqrt(u * (b - a) * (c - a)), b - np.sqrt((1 - u) * (b - a) * (b - c)))


REV = {}
for name, mode, cap in (("A", "獨立", (.02, .05, .19)), ("B", "同向", (.02, .05, .19)),
                        ("C", "獨立", (.005, .02, .10)), ("D", "同向", (.005, .02, .10))):
    if mode == "同向":
        u1 = u2 = u3 = rng.uniform(0, 1, N)
    else:
        u1, u2, u3 = rng.uniform(0, 1, N), rng.uniform(0, 1, N), rng.uniform(0, 1, N)
    REV[name] = POP * us * monthly * 12 * tri(u1, .17, .21, .24) * tri(u2, .2, .4, .6) * tri(u3, *cap) * NETR


def prior(r, k=240):
    z = np.log(r)
    edges = np.linspace(z.min(), z.max() + 1e-9, k + 1)
    b = np.digitize(z, edges) - 1
    n = np.bincount(b, minlength=k)
    keep = n > 0
    p = n[keep] / n.sum()
    zc = (np.bincount(b, z, k)[keep]) / n[keep]
    rc = (np.bincount(b, r, k)[keep]) / n[keep]
    return p, zc, rc


def like(zc, s, k=161):
    y = np.linspace(zc.min() - 3.5 * s, zc.max() + 3.5 * s, k)
    L = np.exp(-0.5 * ((y[None, :] - zc[:, None]) / s) ** 2)
    return L / L.sum(axis=1, keepdims=True)


def solve(r, F, s1, s2, c1, c2):
    """回傳各策略的期望淨額（萬元）與最佳序貫策略下各行動的機率。"""
    p, zc, rc = prior(r)
    pay = H * (rc - F)
    direct = float(p @ pay)

    def one(s, cost):
        joint = p[:, None] * like(zc, s)
        return float(np.maximum(0, pay @ joint).sum()) - cost

    L1, L2 = like(zc, s1), like(zc, s2)
    J1 = p[:, None] * L1                              # z × y1
    m1 = J1.sum(axis=0)                               # P(y1)
    stop_go = pay @ J1                                # 未正規化：直接投的期望值
    proto = np.zeros_like(m1)
    for j in range(J1.shape[1]):
        proto[j] = np.maximum(0, (J1[:, j] * pay) @ L2).sum() - c2 * m1[j]
    opts = np.vstack([np.zeros_like(m1), stop_go, proto])
    best = opts.argmax(axis=0)
    seq = float(opts.max(axis=0).sum()) - c1
    share = [float(m1[best == i].sum()) for i in range(3)]
    return dict(不做=0.0, 直接投入=direct / 1e4, 只做問卷=one(s1, c1) / 1e4, 只做原型=one(s2, c2) / 1e4,
                問卷後再決定是否做原型=seq / 1e4, 問卷後分流=share)


S1, S2, C1, C2 = np.log(3), np.log(1.5), 10e4, 100e4   # 假設：問卷誤差 3 倍、原型 1.5 倍；10 萬、100 萬

P, Q = 0.03, 0.38                                   # Bass 擴散參數，與第 9 章相同


def adopt(t):
    return (1 - np.exp(-(P + Q) * t)) / (1 + Q / P * np.exp(-(P + Q) * t))


# 第 3 年末付費者達到滿載，之前依 Bass 曲線累積；RAMP＝3 年收入相當於滿載的幾年
RAMP = sum(np.mean([adopt(y + (m + .5) / 12) for m in range(12)]) for y in range(3)) / adopt(3)
TIMING = {"收入第 1 年即到位": 1.0, "付費者逐年累積": RAMP / H}
VNAME = {"A": "取得樂觀（參數獨立）", "B": "取得樂觀（參數同向）", "C": "取得保守（參數獨立）", "D": "取得保守（參數同向）"}
STRAT = {"直接投入": "直接投入", "只做問卷": "問卷後\n直接決定", "只做原型": "略過問卷\n做原型", "問卷後再決定是否做原型": "問卷後決定\n是否做原型"}
LEAN = COST["精簡3人"]


def thresholds(r, F, factor):
    """問卷後的行動分界：回傳各行動對應的問卷推估年收入（滿載、萬元）範圍。"""
    p, zc, rc = prior(r * factor)
    pay = H * (rc - F)
    s1, s2 = S1, S2
    y = np.linspace(zc.min() - 3.5 * s1, zc.max() + 3.5 * s1, 161)
    J1 = p[:, None] * like(zc, s1)
    L2 = like(zc, s2)
    act = []
    for j in range(J1.shape[1]):
        m = J1[:, j].sum()
        v = [0.0, pay @ J1[:, j], np.maximum(0, (J1[:, j] * pay) @ L2).sum() - C2 * m]
        act.append(int(np.argmax(v)))
    act = np.array(act)
    rev = np.exp(y) / factor / 1e4
    proto = rev[act == 2].min() if (act == 2).any() else None
    go = rev[act == 1].min() if (act == 1).any() else None
    return proto, go


rows, cells, th = [], [], []
for tname, factor in TIMING.items():
    for v, r in REV.items():
        for sn, F in COST.items():
            o = solve(r * factor, F, S1, S2, C1, C2)
            sh = o.pop("問卷後分流")
            o.pop("不做")
            best = max(o, key=o.get) if max(o.values()) > 0 else "不做"
            rows.append([tname, VNAME[v], sn, *[round(o[k]) for k in STRAT], best, f"{sh[0]:.0%}", f"{sh[1]:.0%}", f"{sh[2]:.0%}"])
            if sn == "精簡3人":
                for k, lab in STRAT.items():
                    mark = "最佳" if k == best else ("虧損" if o[k] < 0 else "其他")
                    cells.append({"時間": tname, "情境": VNAME[v], "策略": lab, "值": o[k], "標": f"{o[k]:,.0f}", "類": mark})
                th.append([tname, VNAME[v], *thresholds(r, F, factor)])

robust = []
for tname, factor in TIMING.items():
    for v, r in REV.items():
        count = {}
        for m1 in (1.5, 2, 3, 5):
            for m2 in (1.2, 1.5, 2, 3):
                if m2 >= m1:
                    continue
                for c2 in (50e4, 100e4, 200e4, 400e4):
                    for c1 in (5e4, 10e4, 30e4):
                        o = solve(r * factor, LEAN, np.log(m1), np.log(m2), c1, c2)
                        o.pop("問卷後分流")
                        o.pop("不做")
                        best = max(o, key=o.get) if max(o.values()) > 0 else "不做"
                        count[best] = count.get(best, 0) + 1
        total = sum(count.values())
        robust.append([tname, VNAME[v], total] + [count.get(k, 0) / total for k in (*STRAT, "不做")])
scale = [[VNAME[v], sn, 1 + (COST[sn] - LEAN) / r.mean()] for v, r in REV.items() for sn in ("基準7人", "擴大15人")]

# 最大後悔值最小化（不需要情境機率）：後悔值＝該情境最佳策略的期望淨額 − 本策略的期望淨額
keys = (*STRAT, "不做")
table = [dict(zip(STRAT, r[3:7]), 不做=0) for r in rows if r[2] == "精簡3人"]
regret = {k: max(max(t.values()) - t[k] for t in table) for k in keys}

# 原型價值：問卷後可做原型，比「問卷後直接決定」多出的期望淨額（精簡團隊）
extra = []
for tname, factor in TIMING.items():
    for v, r in REV.items():
        for cost in (100e4, 200e4):
            o = solve(r * factor, LEAN, S1, S2, C1, cost)
            extra.append([tname, VNAME[v], cost / 1e4, o["問卷後再決定是否做原型"] - o["只做問卷"]])

d = pd.DataFrame(cells)
d["策略"] = pd.Categorical(d["策略"], categories=list(STRAT.values()), ordered=True)
d["情境"] = pd.Categorical(d["情境"], categories=list(VNAME.values())[::-1], ordered=True)
d["時間"] = pd.Categorical(d["時間"], categories=list(TIMING), ordered=True)
fig = (ggplot(d, aes("策略", "情境")) + geom_tile(aes(fill="類"), color="white", size=1.5)
       + geom_text(aes(label="標", color="類"), size=11)
       + facet_wrap("~時間", ncol=2)
       + scale_fill_manual(values={"最佳": ACCENT, "其他": "#E6E9EE", "虧損": "#B9BEC7"})
       + scale_color_manual(values={"最佳": "white", "其他": "#222222", "虧損": "#222222"})
       + labs(x="", y="", title="3 人團隊各策略的 3 年期望淨額（萬元）",
              caption="橘色為該情境中期望淨額最高者；深灰為虧損。整列沒有橘色代表最佳選擇是不做（0 萬元）。" + chr(10)
              + "問卷 10 萬元、誤差約 3 倍，原型 100 萬元（3 人 3 個月）、誤差約 1.5 倍，皆為假設。")
       + theme_report((11, 4.8)) + theme(legend_position="none", panel_grid=element_blank(), axis_ticks=element_blank(),
                                         plot_caption=element_text(size=9, ha="left", linespacing=1.6)))
fig.save(os.path.join(ROOT, "report", "figures", "pro_seqtree.png"), dpi=170, verbose=False)

slide = (ggplot(d, aes("策略", "情境")) + geom_tile(aes(fill="類"), color="white", size=2)
         + geom_text(aes(label="標", color="類"), size=16) + facet_wrap("~時間", ncol=2)
         + scale_fill_manual(values={"最佳": "#d96c2c", "其他": "#F3EEDC", "虧損": "#c4bfb2"})
         + scale_color_manual(values={"最佳": "white", "其他": "#1f1c14", "虧損": "#1f1c14"})
         + labs(x="", y="") + theme_report((12.8, 4.7))
         + theme(legend_position="none", panel_grid=element_blank(), axis_ticks=element_blank(), axis_line=element_blank(),
                 axis_text=element_text(size=13), strip_text=element_text(size=15)))
slide.save(os.path.join(ROOT, "簡報", "figs", "seqtree.png"), dpi=170, verbose=False)

out = os.path.join(ROOT, "面向", "D_商業環境", "D_多階段決策樹_20261213")
with open(out + ".csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["收入時間", "市場情境", "團隊", *STRAT, "最佳策略", "問卷後停止", "問卷後直接投入", "問卷後做原型"])
    w.writerows(rows)


def money(x):
    return "不出現" if x is None else f"{x:,.0f}"


md = ["# D　多階段決策樹（2026-12-13）", "", f"3 年收入相當於滿載 {RAMP:.2f} 年（逐年累積時）。金額為 3 年期望淨額，單位萬元。", "",
      "| 收入時間 | 市場情境 | 團隊 | " + " | ".join(STRAT) + " | 最佳 |", "|" + "---|" * (len(STRAT) + 4)]
md += ["| " + " | ".join(str(x) for x in r[:8]) + " |" for r in rows]
md += ["", "## 問卷後的行動分界（精簡團隊，問卷推估的滿載年收入，萬元）", "", "| 收入時間 | 市場情境 | 做原型的下限 | 直接投入的下限 |", "|---|---|---|---|"]
md += [f"| {a} | {b} | {money(c)} | {money(e)} |" for a, b, c, e in th]
md += ["", "## 改變費用與誤差後的最佳策略占比（精簡團隊，每格 " + str(robust[0][2]) + " 組）", "",
       "| 收入時間 | 市場情境 | " + " | ".join(STRAT) + " | 不做 |", "|" + "---|" * (len(STRAT) + 3)]
md += ["| " + " | ".join([a, b] + [f"{x:.0%}" for x in r]) + " |" for a, b, _, *r in robust]
md += ["", "## 大團隊追平精簡團隊所需的收入倍數（直接投入）", "", "| 市場情境 | 團隊 | 倍數 |", "|---|---|---|"]
md += [f"| {a} | {b} | {c:.2f} |" for a, b, c in scale]
md += ["", "## 各策略的最大後悔值（精簡團隊，8 個情境，萬元）", "", "| 策略 | 最大後悔值 |", "|---|---|"]
md += [f"| {k} | {v:,.0f} |" for k, v in regret.items()]
md += ["", "## 可做原型比只做問卷多出的期望淨額（精簡團隊，萬元）", "", "| 收入時間 | 市場情境 | 原型費用 | 多出 |", "|---|---|---|---|"]
md += [f"| {a} | {b} | {c:,.0f} | {e:,.0f} |" for a, b, c, e in extra]
open(out + ".md", "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
