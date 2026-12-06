"""面向 D：臺灣網路小說市場規模推估（TAM／SAM／SOM），自建指標。
公開資料找不到專項規模，所以用官方調查的比例與金額組距自行推導；每個參數標明「確切」（官方統計或調查的直接結果）、
「推估」（由資料換算，含假設）、「假設」（研究者設定，沒有資料直接支持），並做低／中／高三種情境與敏感度。
輸入：data_processed/raw_A_subset.pkl（scripts/a_indicators.py 產生）。
輸出：面向/D_商業環境/D_市場規模推估_20261130.csv、D_市場規模推估_20261130.md、report/figures/fig11_market.png
"""
import math
import os
import sys

import pandas as pd
from plotnine import (aes, coord_flip, element_text, geom_linerange, geom_point, geom_text, ggplot, labs,
                      scale_y_log10, theme)

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from fig_style import ACCENT, MAIN, theme_report  # noqa: E402


def P(*a):
    return os.path.join(ROOT, *a)


df = pd.read_pickle(P("data_processed", "raw_A_subset.pkl"))
n = len(df)
plat = [c for c in df.columns if c.startswith("E22_C1_slice")]
ebook = df[plat].notna().any(axis=1)
NOVEL = ["E22_C1_slice12", "E22_C1_slice16", "E22_C1_slice17", "E22_C1_slice39", "E22_C1_slice47",
         "E22_C1_slice52", "E22_C1_slice53", "E22_C1_slice54", "E22_C1_slice55", "E22_C1_slice56"]
net = (df[[c for c in NOVEL if c in df]].fillna(0) == 1).any(axis=1)
MID = {1: 0, 2: 50, 3: 150, 4: 250, 5: 350, 6: 450, 7: 550, 8: 650, 9: 750, 10: 850, 11: 950, 12: 1200}  # 組距中點；1001 元以上設 1,200（推估）
spend = df["E12ab_C2_slice"].map(MID)

n_ebook, n_net = int(ebook.sum()), int((ebook & net).sum())
p_ebook = n_ebook / n                       # 電子圖書讀者占全體
p_net = n_net / n                           # 用過小說相關平台者占全體
se = math.sqrt(p_net * (1 - p_net) / n)
p_net_lo, p_net_hi = p_net - 1.96 * se, p_net + 1.96 * se
m_ebook = spend[ebook].mean()               # 電子圖書讀者，每月電子閱讀消費（含 0）
m_net = spend[ebook & net].mean()           # 小說平台使用者
m_net_pay = spend[ebook & net][df["E12ab_C2_slice"][ebook & net] > 1].mean()  # 其中有付費者
POP = 15_944_087                            # 內政部戶籍統計 2025-12 底，15–64 歲
# 文化部 2024 調查（一手，2026-12-07 讀報告 PDF 核對）：紙本圖書出版端營業額 138.18 億、市場端 200.12 億（p.15）；各類出版品收入中紙本 86.79%、電子書 12.75%（p.27，業者平均占比，N=186）；
# 收入結構中電子資料庫與數位平台營運 1.39%、付費會員 0.52%（p.25，N=189）；圖書暨漫畫出版業核心業者整體營業額 458.81 億（p.16）。
# 占比是受訪業者的平均，不是依營業額加權，乘上全產業營業額只能當量級參考。
PUB_EBOOK_LO = 138.18e8 / 0.8679 * 0.1275   # 以出版端營業額為基準
PUB_EBOOK_HI = 200.12e8 / 0.8679 * 0.1275   # 以市場端營業額為基準
TOPDOWN_PUB = (PUB_EBOOK_LO + PUB_EBOOK_HI) / 2
PUB_DIGITAL_LO = 138.18e8 * (0.0139 + 0.0052)
PUB_DIGITAL_HI = 458.81e8 * (0.0139 + 0.0052)
PUB_DIGITAL = (PUB_DIGITAL_LO + PUB_DIGITAL_HI) / 2
CXC_SHARE = int((ebook & (df["E22_C1_slice12"].fillna(0) == 1)).sum()) / n_net  # CxC 使用者占小說平台使用者

NAMES = {"users_share": "使用者占比", "monthly": "每月消費", "calib": "校正係數", "novel_share": "網路小說占比"}
SC = {  # 低／中／高
    "users_share": (p_net_lo, p_net, p_net_hi),
    "monthly": (m_ebook, m_net, m_net_pay),
    "calib": (0.20, 0.28, 0.35),   # 兩端取自由上而下的電子書規模：文化部業者收入約 24 億（0.20）、Statista 約 42 億（0.35），中值為平均
    "novel_share": (0.2, 0.4, 0.6),
    "capture": (0.02, 0.05, CXC_SHARE),
}


def calc(users_share, monthly, calib, novel_share, capture):
    users = POP * users_share
    sam = users * monthly * 12 * calib * novel_share
    tam = POP * p_ebook * m_ebook * 12 * calib
    som = sam * capture
    return users, tam, sam, som


res = {}
for i, name in enumerate(("低", "中", "高")):
    res[name] = calc(*[SC[k][i] for k in ("users_share", "monthly", "calib", "novel_share", "capture")])

# 敏感度：中情境下，各參數單獨換成低或高，SAM 的變化
base = dict(zip(SC, [v[1] for v in SC.values()]))
sens = []
for k in ("users_share", "monthly", "calib", "novel_share"):
    for lab, idx in (("低", 0), ("高", 2)):
        t = dict(base); t[k] = SC[k][idx]
        sens.append((k, lab, calc(**t)[2]))

rows = [
    ["人口基數", "臺灣 15–64 歲人口", f"{POP:,}", "人", "確切", "內政部戶籍統計 2025 年 12 月底（經媒體轉述）；調查範圍是 15–69 歲，以 15–64 歲估算偏保守"],
    ["人口基數", "電子圖書讀者占全體", f"{p_ebook:.1%}（{n_ebook}／{n:,}）", "", "確切", "文策院 2025 年消費趨勢調查，網路樣本、未加權"],
    ["人口基數", "用過小說相關平台者占全體", f"{p_net:.1%}（{n_net}／{n:,}）；95% 區間 {p_net_lo:.1%}–{p_net_hi:.1%}", "", "確切（抽樣誤差）", "只含抽樣誤差，不含網路樣本的偏誤；小說相關平台含 POPO、鏡文學、CxC、起點、番茄等 10 項"],
    ["單價", "電子圖書讀者平均每月電子閱讀消費（含 0）", f"NT${m_ebook:.0f}", "元／月", "推估", "E12ab 組距中點換算；1,001 元以上設 1,200 元；含非文學"],
    ["單價", "小說平台使用者平均每月電子閱讀消費（含 0）", f"NT${m_net:.0f}", "元／月", "推估", f"同上，n={n_net}"],
    ["單價", "小說平台使用者中付費者的平均每月消費", f"NT${m_net_pay:.0f}", "元／月", "推估", "同上，只計有付費者"],
    ["校正", "調查自述金額換成實際市場金額的校正係數", "低 0.20／中 0.28／高 0.35", "", "假設（有外部數字夾出範圍）", f"兩端由兩個由上而下的電子書規模除以「調查自述的電子圖書總消費」：低值取出版業者電子書收入 NT${PUB_EBOOK_LO/1e8:.0f} 至 {PUB_EBOOK_HI/1e8:.0f} 億（取約 24 億），高值取 Statista 估計約 NT$42 億（1.319 億美元，匯率以 32 計，商業估計）；中值為兩端平均"],
    ["占比", "電子閱讀消費中屬於網路小說的比例", "低 20%／中 40%／高 60%", "", "假設", "沒有資料；小說平台使用者的消費也含非文學與其他電子書"],
    ["取得", "新平台在小說平台使用者中的取得比例", f"低 2%／中 5%／高 {CXC_SHARE:.0%}", "", "假設（高值有參照）", f"高值以 CxC 為參照：上線約 5 年，使用者占小說平台使用者的 {CXC_SHARE:.0%}（人數，不是營收）"],
]
for name in ("低", "中", "高"):
    u, t, s_, o = res[name]
    rows.append(["結果", f"{name}情境：小說平台使用者人數", f"{u/1e4:.0f} 萬", "人", "推估", ""])
    rows.append(["結果", f"{name}情境：TAM（電子圖書全體年消費，校正後）", f"NT${t/1e8:.1f} 億", "元／年", "推估", ""])
    rows.append(["結果", f"{name}情境：SAM（網路小說年消費）", f"NT${s_/1e8:.1f} 億", "元／年", "推估", ""])
    rows.append(["結果", f"{name}情境：SOM（新平台可取得）", f"NT${o/1e4:,.0f} 萬", "元／年", "推估", ""])
rows += [
    ["校驗", "出版業者電子書收入（紙本營業額 138.18／200.12 億 ÷ 紙本占 86.79% × 電子書占 12.75%）", f"NT${PUB_EBOOK_LO/1e8:.1f} 至 {PUB_EBOOK_HI/1e8:.1f} 億", "元／年", "推估（一手數字）", "占比為受訪業者平均（N=186），不是營業額加權；只涵蓋出版業者"],
    ["校驗", "出版業者電子資料庫、數位平台營運與付費會員收入（1.91% × 出版端營業額 138.18 億至核心業者營業額 458.81 億）", f"NT${PUB_DIGITAL_LO/1e8:.1f} 至 {PUB_DIGITAL_HI/1e8:.1f} 億", "元／年", "推估（一手數字）", "1.39% 與 0.52% 為文化部 2024 調查的收入結構平均（N=189），基準不同，只當量級參考"],
]
with open(P("面向", "D_商業環境", "D_市場規模推估_20261130.csv"), "w", encoding="utf-8-sig", newline="") as f:
    import csv
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["類別", "項目", "數值", "單位", "確切／推估／假設", "依據與說明"])
    w.writerows(rows)

# 圖
dd = pd.DataFrame([
    {"層": "TAM　電子圖書全體年消費", "低": res["低"][1], "中": res["中"][1], "高": res["高"][1]},
    {"層": "SAM　網路小說年消費", "低": res["低"][2], "中": res["中"][2], "高": res["高"][2]},
    {"層": "SOM　新平台可取得", "低": res["低"][3], "中": res["中"][3], "高": res["高"][3]},
])
for c in ("低", "中", "高"):
    dd[c + "億"] = dd[c] / 1e8
dd["層"] = pd.Categorical(dd["層"], categories=list(dd["層"])[::-1], ordered=True)
dd["標"] = dd.apply(lambda r: f"中 {r['中億']:.1f} 億（{r['低億']:.2f}–{r['高億']:.1f}）", axis=1)
p = (ggplot(dd, aes("層")) + geom_linerange(aes(ymin="低億", ymax="高億"), color=MAIN, size=2.2) + geom_point(aes(y="中億"), color=ACCENT, size=4)
     + geom_text(aes(y="高億", label="標"), ha="left", nudge_y=0.12, size=9)
     + coord_flip() + scale_y_log10(limits=(0.01, 3000))
     + labs(title="臺灣網路小說市場規模推估（低、中、高三種情境）", x="", y="億元新臺幣／年（對數座標）",
            caption="橘點為中情境，線段為低到高。所有金額都是推估：人數比例來自 2025 年消費趨勢調查（網路樣本、未加權），單價由金額組距中點換算，" + chr(10) + "校正係數、網路小說占比與取得比例是研究者設定的假設。")
     + theme_report((10, 4.6)) + theme(plot_caption=element_text(size=8, ha="left", linespacing=1.6, margin={"t": 10})))
p.save(P("report", "figures", "fig11_market.png"), dpi=160, verbose=False)

md = f"""# D　臺灣網路小說市場規模推估（2026-11-30）

公開資料沒有網路小說的專項規模，因此用官方調查自行推導。每個參數標「確切」「推估」「假設」，逐列見 `D_市場規模推估_20261130.csv`。

## 推導
- 小說平台使用者人數 ＝ 15–64 歲人口 × 用過小說相關平台者占比（{p_net:.1%}，95% 區間 {p_net_lo:.1%}–{p_net_hi:.1%}）。
- SAM（網路小說年消費）＝ 使用者人數 × 每月電子閱讀消費 × 12 × 校正係數 × 網路小說占比。
- TAM（電子圖書全體年消費）＝ 15–64 歲人口 × 電子圖書讀者占比（{p_ebook:.1%}）× 每月消費 × 12 × 校正係數。
- SOM ＝ SAM × 新平台取得比例。

## 結果（億元新臺幣／年）
| 情境 | 使用者（萬人） | TAM | SAM | SOM（萬元） |
|---|---|---|---|---|
""" + "\n".join(f"| {k} | {res[k][0]/1e4:.0f} | {res[k][1]/1e8:.1f} | {res[k][2]/1e8:.1f} | {res[k][3]/1e4:,.0f} |" for k in ("低", "中", "高")) + f"""

## 校驗
- 出版業者電子書收入約 NT${PUB_EBOOK_LO/1e8:.0f} 至 {PUB_EBOOK_HI/1e8:.0f} 億（文化部 2024 調查的紙本營業額換算）：低情境的校正係數正是用它與調查自述總額的比例定出，所以不是獨立檢驗；高情境（不校正）的 TAM 約為它的 {res['高'][1]/TOPDOWN_PUB:.0f} 倍，顯示未校正的調查自述金額偏高。
- 出版業者電子資料庫、數位平台營運與付費會員收入約 NT${PUB_DIGITAL_LO/1e8:.1f} 至 {PUB_DIGITAL_HI/1e8:.1f} 億：中情境 SAM（{res['中'][2]/1e8:.1f} 億）落在這個範圍內，量級一致，但這只涵蓋出版業者，基準不同，不是獨立檢驗。

## 敏感度（中情境 SAM，單獨把一個參數換成低或高，億元）
""" + "\n".join(f"- {NAMES[k]}換成{lab}值 → {v/1e8:.1f}" for k, lab, v in sens) + """

最敏感的是校正係數與網路小說占比，這兩個正是沒有資料、只能假設的參數。

## 限制
- 調查是 15–69 歲網路樣本，未加權，偏重度讀者；人口基數只用 15–64 歲。
- 每月金額是組距中點換算，1,001 元以上設 1,200 元；金額含非文學與非平台的電子書。
- 校正係數、網路小說占比、取得比例都是假設，沒有資料直接支持；結果只能用來判斷量級與敏感參數，不能當營收預測。
"""
open(P("面向", "D_商業環境", "D_市場規模推估_20261130.md"), "w", encoding="utf-8").write(md)
print(md)
