"""面向 D／整合：決策分析（損益兩平、決策樹與完全資訊的價值 EVPI、關卡門檻）。
利用 scripts/d_market_estimate.py 的 SAM 三情境，加上平台抽成與成本假設，回答「要不要先驗證再投入」。
抽成 30%：KadoKado 作者得實收銷售額 70%、Penana Pena 幣收入作者與平台 70：30（官方頁面），所以平台約得 30%（推估）。
成本、驗證費用、機率權重、期間都是研究者假設，沒有資料支持；結果只用來看門檻與敏感度，不是預測。
輸出：面向/D_商業環境/D_決策分析_20261130.csv、D_決策分析_20261130.md、report/figures/fig13_breakeven.png
"""
import contextlib
import csv
import io
import os
import sys

import pandas as pd
from plotnine import (aes, element_text, geom_hline, geom_line, geom_text, ggplot, labs, scale_color_manual, scale_x_continuous,
                      scale_y_continuous, theme)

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
import d_market_estimate as M  # noqa: E402  重新計算市場規模推估（SAM 三情境）
import d_cost_bottom_up as C  # noqa: E402  固定成本由下而上推估（F16）
sys.stdout = _real
from fig_style import ACCENT, GRAY, MAIN, theme_report  # noqa: E402


def P(*a):
    return os.path.join(ROOT, *a)


TAU = 0.30                       # 平台抽成（推估）
NET = TAU - C.PAY_FEE            # 平台淨得：抽成扣金流手續費
COSTS = {k: round(v["total"], -4) for k, v in C.res.items()}   # 每年固定成本（由下而上推估）
CAP = 0.05                       # 取得比例：中情境的 5%，三種需求情境共用
H = 3                            # 評估期間（年）
V = 100e4                        # 驗證費用（假設）：問卷、訪談與 3 個月試作
PROB = {"低": 0.3, "中": 0.5, "高": 0.2}   # 情境機率（假設）
SAM = {k: M.res[k][2] for k in ("低", "中", "高")}
REV = {k: SAM[k] * CAP * NET for k in SAM}               # 平台年收入
PAYER_REV = M.m_net_pay * 12 * M.SC["calib"][1] * M.SC["novel_share"][1] * NET   # 中情境：每位付費者每年帶給平台的收入

rows = []
# 一、損益兩平
for cn, c in COSTS.items():
    som_be = c / NET
    rows.append(["損益兩平", f"固定成本 {c/1e4:,.0f} 萬／年（{cn}）", f"所需消費額（SOM）{som_be/1e4:,.0f} 萬／年；所需付費者約 {c/PAYER_REV:,.0f} 人（中情境單價）", "假設＋推估"])
    for k in ("低", "中", "高"):
        rows.append(["損益兩平", f"{cn}成本，{k}需求情境", f"需取得 SAM 的 {som_be/SAM[k]:.1%}；取得 5% 時年淨額 {(REV[k]-c)/1e4:,.0f} 萬", "假設＋推估"])


# 二、決策樹
def ev(c, pr, h=H):
    return {k: h * (REV[k] - c) for k in REV}


tree = []
for cn, c in COSTS.items():
    pay = ev(c, PROB)
    emv_b = sum(PROB[k] * pay[k] for k in PROB)
    emv_perfect = sum(PROB[k] * max(0, pay[k]) for k in PROB)     # 完全資訊：只在不虧時進入
    evpi = emv_perfect - max(0, emv_b)
    emv_c = emv_perfect - V
    tree.append((cn, c, emv_b, emv_c, evpi, pay))
    rows.append(["決策樹", f"{cn}成本（{c/1e4:,.0f} 萬／年，{H} 年）", f"直接進入 EMV {emv_b/1e4:,.0f} 萬；先驗證（完全資訊）{emv_c/1e4:,.0f} 萬；EVPI {evpi/1e4:,.0f} 萬；驗證費用 {V/1e4:,.0f} 萬", "假設"])

# 三、敏感度：基準成本下，低情境機率與高情境機率對 EVPI 與直接進入 EMV 的影響
c = COSTS["基準"]
pay = ev(c, PROB)
sens = []
for pl in (0.2, 0.3, 0.4, 0.5):
    for ph in (0.0, 0.1, 0.2):
        pm = 1 - pl - ph
        if pm < 0:
            continue
        pr = {"低": pl, "中": pm, "高": ph}
        emv_b = sum(pr[k] * pay[k] for k in pr)
        emv_p = sum(pr[k] * max(0, pay[k]) for k in pr)
        sens.append((pl, ph, emv_b, emv_p - max(0, emv_b)))
for pl, ph, e, v_ in sens:
    rows.append(["敏感度（基準成本）", f"P(低)={pl:.0%}、P(高)={ph:.0%}", f"直接進入 EMV {e/1e4:,.0f} 萬；EVPI {v_/1e4:,.0f} 萬", "假設"])

# 取得比例的敏感度（基準成本；兩組機率）
capsens = []
for cap in (0.01, 0.02, 0.03, 0.05):
    pay_c = {k: H * (SAM[k] * cap * NET - COSTS["基準"]) for k in SAM}
    for label, pr in (("P(低,中,高)=30%、50%、20%", PROB), ("P(高)=0（30%、70%、0%）", {"低": 0.3, "中": 0.7, "高": 0.0})):
        emv_b = sum(pr[k] * pay_c[k] for k in pr)
        emv_p = sum(pr[k] * max(0, pay_c[k]) for k in pr)
        capsens.append((cap, label, emv_b, emv_p - max(0, emv_b)))
        rows.append(["敏感度（取得比例）", f"取得 {cap:.0%}，{label}", f"直接進入 EMV {emv_b/1e4:,.0f} 萬；EVPI {(emv_p - max(0, emv_b))/1e4:,.0f} 萬", "假設"])

with open(P("面向", "D_商業環境", "D_決策分析_20261130.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["類別", "項目", "結果", "性質"])
    w.writerows(rows)

# 圖：損益兩平
xs = [i / 200 for i in range(0, 41)]   # 取得比例 0–20%
data = []
for k in ("低", "中", "高"):
    for x in xs:
        data.append({"取得比例": x * 100, "年淨額": (SAM[k] * x * NET - COSTS["基準"]) / 1e4, "需求情境": f"{k}需求（SAM {SAM[k]/1e8:.1f} 億）"})
dd = pd.DataFrame(data)
dd["需求情境"] = pd.Categorical(dd["需求情境"], categories=list(dict.fromkeys(dd["需求情境"])), ordered=True)
be_mid = COSTS["基準"] / NET / SAM["中"] * 100
p = (ggplot(dd, aes("取得比例", "年淨額", color="需求情境")) + geom_line(size=1.1)
     + geom_hline(yintercept=0, color="#555555", linetype="dashed")
     + scale_color_manual(values=[GRAY, MAIN, ACCENT]) + scale_x_continuous(limits=(0, 20), breaks=range(0, 21, 5))
     + scale_y_continuous(limits=(-1100, 1200))
     + labs(title="損益兩平：新平台需要取得多少網路小說消費", x="取得 SAM 的比例（%）", y="平台年淨額（萬元新臺幣）",
            caption=f"平台收入＝SAM × 取得比例 ×（抽成 30%－金流 2.75%）；固定成本以基準 {COSTS['基準']/1e4:,.0f} 萬元／年計。中需求情境約需取得 SAM 的 {be_mid:.1f}% 才損益兩平。" + chr(10) + "抽成來自 KadoKado 與 Penana 的作者分成；成本由薪資與編制推估，取得比例是假設，需求情境來自第 6 章推估。")
     + theme_report((9.5, 5)) + theme(legend_position="bottom", plot_caption=element_text(size=8, ha="left", linespacing=1.6, margin={"t": 10})))
p.save(P("report", "figures", "fig13_breakeven.png"), dpi=160, verbose=False)

tb = "\n".join(f"| {cn} | {c/1e4:,.0f} | {c/NET/1e4:,.0f} | {c/NET/SAM['低']:.1%} | {c/NET/SAM['中']:.1%} | {c/NET/SAM['高']:.1%} | {c/PAYER_REV:,.0f} |" for cn, c in COSTS.items())
tr = "\n".join(f"| {cn} | {c/1e4:,.0f} | {emv_b/1e4:,.0f} | {emv_c/1e4:,.0f} | {evpi/1e4:,.0f} |" for cn, c, emv_b, emv_c, evpi, _ in tree)
sn = "\n".join(f"| {pl:.0%} | {ph:.0%} | {e/1e4:,.0f} | {v_/1e4:,.0f} |" for pl, ph, e, v_ in sens)
cs = chr(10).join(f"| {cap:.0%} | {lab} | {e/1e4:,.0f} | {v_/1e4:,.0f} |" for cap, lab, e, v_ in capsens)
md = f"""# D　決策分析（2026-11-30）

利用市場規模推估的 SAM 三情境（低 {SAM['低']/1e8:.1f}、中 {SAM['中']/1e8:.1f}、高 {SAM['高']/1e8:.1f} 億元），加上平台抽成 {TAU:.0%}（推估）與下列假設，檢視損益兩平與「先驗證再投入」的價值。固定成本由薪資與編制推估（見 D_成本由下而上_20261201.md），另扣金流手續費 2.75%；驗證費用、情境機率、期間 {H} 年與取得比例 {CAP:.0%} 是研究者假設。

## 損益兩平
| 成本情境 | 固定成本（萬／年） | 所需消費額 SOM（萬／年） | 需取得低 SAM 的比例 | 需取得中 SAM 的比例 | 需取得高 SAM 的比例 | 所需付費者（人，中情境單價 {PAYER_REV:,.0f} 元／年） |
|---|---|---|---|---|---|---|
{tb}

## 決策樹與完全資訊的價值（{H} 年、驗證費用 {V/1e4:,.0f} 萬、P(低)=30%、P(中)=50%、P(高)=20%）
| 成本情境 | 固定成本（萬／年） | 直接進入 EMV（萬） | 先驗證 EMV（萬） | EVPI（萬） |
|---|---|---|---|---|
{tr}

EVPI 是完全資訊的價值：若能事先知道需求落在哪個情境，只在不虧時進入，期望值比直接進入多出的部分。它是驗證費用的上限，實際的驗證只能得到部分資訊，價值會低於 EVPI。

## 敏感度（基準成本）
| P(低) | P(高) | 直接進入 EMV（萬） | EVPI（萬） |
|---|---|---|---|
{sn}

## 敏感度（取得比例，基準成本）
| 取得 SAM 的比例 | 機率設定 | 直接進入 EMV（萬） | EVPI（萬） |
|---|---|---|---|
{cs}

## 限制
- 編制、驗證費用、機率權重都沒有資料，只是用來看門檻與敏感度。
- 三種需求情境共用 5% 的取得比例，沒有考慮成長曲線、留存與行銷成本。
- 高需求情境的收入很高，會拉高直接進入的 EMV；機率權重若偏向高情境，結論會改變，所以列出敏感度。
"""
open(P("面向", "D_商業環境", "D_決策分析_20261130.md"), "w", encoding="utf-8").write(md)
print(md)
