"""面向 D／整合：由損益兩平倒推各階段關卡門檻（發現導向規劃的反向推算），取代自行設定的比例。
輸入：固定成本（d_cost_bottom_up）、每位付費者貢獻與使用者人數（d_market_estimate）。
Bass 累積採用比例 F(t)=(1-e^{-(p+q)t})/(1+(q/p)e^{-(p+q)t})；p=0.03、q=0.38 為常引用的平均值
（英文維基 Bass diffusion model 條目，引註 Mahajan、Muller、Bass 1995；原文未讀）。
輸出：面向/D_商業環境/D_關卡門檻倒推_20261203.md
"""
import contextlib
import io
import math
import os
import sys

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
import d_cost_bottom_up as C  # noqa: E402
sys.stdout = _real
sys.stdout.reconfigure(encoding="utf-8")

NET = 0.30 - C.PAY_FEE
PAYER = M.m_net_pay * 12 * M.SC["calib"][1] * M.SC["novel_share"][1] * NET   # 每位付費者每年帶給平台的收入
USERS = M.res["中"][0]                                                       # 中情境小說平台使用者人數
F = {k: round(v["total"], -4) for k, v in C.res.items()}
NEED = {k: v / PAYER for k, v in F.items()}                                  # 損益兩平付費者


def bass(t, p=0.03, q=0.38):
    e = math.exp(-(p + q) * t)
    return (1 - e) / (1 + q / p * e)


def share_at_half(T, p=0.03, q=0.38):
    """要在 T 年達到損益兩平人數，半年時應達到其中的比例。"""
    return bass(0.5, p, q) / bass(T, p, q)


need_ratio = {k: NEED[k] / USERS for k in NEED}
gate = {(k, T): NEED[k] * share_at_half(T) for k in ("精簡", "基準") for T in (2, 3)}
pq = [(p, q) for p in (0.01, 0.03) for q in (0.3, 0.38, 0.5)]
rng = {T: (min(share_at_half(T, p, q) for p, q in pq), max(share_at_half(T, p, q) for p, q in pq)) for T in (2, 3)}
conv = [(c, need_ratio["精簡"] / c) for c in (0.05, 0.10, 0.20)]
moe = {n: 1.96 * math.sqrt(0.25 / n) for n in (12, 100, 200, 400)}

t1 = "\n".join(f"| {k} | {F[k]/1e4:,.0f} | {NEED[k]:,.0f} | {need_ratio[k]:.1%} |" for k in F)
t2 = "\n".join(f"| {T} 年 | {share_at_half(T):.1%}（{rng[T][0]:.1%} 至 {rng[T][1]:.1%}） | {gate[('精簡', T)]:,.0f} | {gate[('基準', T)]:,.0f} |" for T in (2, 3))
t3 = "\n".join(f"| {c:.0%} | {w:.0%} |" for c, w in conv)
t4 = "、".join(f"n={n} 為 ±{v:.0%}" for n, v in moe.items())

md = f"""# D　關卡門檻倒推（2026-12-03，草稿，門檻已寫進報告第 9 章與附錄）

2026-12-13 起報告的原型期間改 3 個月、門檻看第 3 個月，見 D_多階段決策樹_20261213.md。

做法：先定「要打平必須成立什麼」，再倒推每一關的門檻（McGrath 與 MacMillan 1995 的反向損益表），在里程碑檢驗假設後才投入下一步。

## 一、打平需要多少付費者
每位付費者每年帶給平台 {PAYER:,.0f} 元；中情境小說平台使用者約 {USERS/1e4:,.0f} 萬人。

| 規模 | 固定成本（萬／年） | 損益兩平付費者（人） | 占小說平台使用者 |
|---|---|---|---|
{t1}

## 二、半年時應達到的付費者
假設付費者累積依 Bass 擴散，目標是 T 年達到損益兩平人數，則半年時應達到其中的 F(0.5)／F(T)。括號為 p 0.01–0.03、q 0.3–0.5 的範圍。

| 打平目標年限 | 半年應達比例 | 精簡規模（人） | 基準規模（人） |
|---|---|---|---|
{t2}

原本寫的「一到兩成」落在目標 2 至 3 年的結果附近。

## 三、讀者付費意願門檻
問卷的「願意付費」不等於實際付費，意圖資料可能高估或低估實際購買（Armstrong、Morwitz、Kumar 2000，引 Morrison 1979 與 Manski 1990），需以實際銷售校正。精簡規模需要小說平台使用者的 {need_ratio['精簡']:.1%} 成為付費者。若表示願意的人中實際付費的比例為 c，問卷需要的願意比例是 {need_ratio['精簡']:.1%}／c。c 沒有資料，是假設：

| 願意者中實際付費比例 c | 問卷需要的願意比例 |
|---|---|
{t3}

這個倒推假設新平台能接觸到全部 {USERS/1e4:,.0f} 萬人；實際接觸得到的人愈少，需要的比例愈高。

## 四、創作者門檻與樣本數
- 比例的抽樣誤差（95% 信心水準、最保守）：{t4}。
- 訪談 12 人時誤差約 ±{moe[12]:.0%}，「過半願意轉換」無法用訪談判定。訪談的用途改為找出轉換條件；同質群體約 12 次訪談可達資訊飽和（Guest、Bunce、Johnson 2006），後續重做研究的結果在 7 至 18 次之間。
- 是否有足夠創作者，改在原型階段用實際行為判定（邀請數、上架數、持續更新數）。需要幾位作者沒有可倒推的資料，仍是假設。
- 讀者問卷 100 份的誤差約 ±{moe[100]:.0%}。

## 採用的門檻（2026-12-03 使用者選 3 年打平，已寫進報告）
1. 輕量驗證：訪談 12 位左右，產出轉換條件清單，不設比例門檻；讀者問卷 100 份以上，願意付費比例的 95% 區間下限高於倒推值（c=10% 時為 {conv[1][1]:.0%}）。
2. 原型：以精簡規模、3 年打平為目標，半年付費者約 {gate[('精簡', 3)]:,.0f} 人（未採用的 2 年打平為 {gate[('精簡', 2)]:,.0f} 人）。
3. 擴大：實際付費人數與成本重新代入上表，打平年限仍在目標內才擴大。

## 文獻與查證程度（2026-12-07 已讀可取得的全文）
| 文獻 | 用途 | 查證程度 |
|---|---|---|
| McGrath, R. G., & MacMillan, I. C. (1995). Discovery-driven planning. Harvard Business Review, 73(4), July–August. | 倒推法、里程碑檢驗 | 已讀複印版全文：先定必要利潤（建議至少 10%）再算需要的收入；里程碑檢驗假設。本研究把必要利潤設為零 |
| Guest, G., Bunce, A., & Johnson, L. (2006). How many interviews are enough? Field Methods, 18(1), 59–82. | 訪談人數 | 已讀全文：同質、目標狹窄的樣本在 12 次內飽和、6 次出現主要主題；異質樣本引述文獻建議 12 至 20 次 |
| Armstrong, J. S., Morwitz, V. G., & Kumar, V. (2000). Sales forecasts for existing consumer products and services. MPRA Paper 81689. | 意願與實際購買的落差 | 已讀工作論文：意圖資料常高估或低估實際購買，應以銷售資料校正 |
| Mahajan, V., Muller, E., & Bass, F. M. (1995). Diffusion of new products. Marketing Science, 14(3). | p、q 平均值 | 轉引自維基條目，原文未讀 |
| 文化部統計處（2025）。2024 年臺灣文化內容產業調查報告：圖書、雜誌、漫畫、原創圖像產業。 | 校正係數低端與業者收入校驗 | 已讀：電子書占 12.75%（前一年 10.26%）、紙本營業額 138.18 與 200.12 億、收入結構等 |

已移除未取得原文的 Cooper（1990）、Bansal 等（2005）、Morwitz（2014）。

## 限制
- Bass 的參數來自一般新產品（多為耐久財），小說平台付費沒有實證參數。
- 轉換比例 c、打平年限、能接觸的人數仍是研究者設定；倒推法讓它們的影響看得見，沒有消除假設。
"""
md += r"""
## 附錄草稿（已放入報告附錄，以報告為準）

關卡門檻由損益兩平倒推（McGrath 與 MacMillan，1995）。損益兩平付費者 $N^* = F / v$。付費者累積採用比例假設依 Bass 擴散模型：

$$
A(t) = \frac{1 - e^{-(p+q)t}}{1 + (q/p)\,e^{-(p+q)t}}
$$

若目標是 $T$ 年達到 $N^*$，半年時的門檻是 $N^* \times A(0.5)/A(T)$，$p = 0.03$、$q = 0.38$（常被引用的平均值，轉引自 Mahajan 等，1995）。讀者付費意願門檻是 $N^* / (U c)$，$U$ 是可接觸的小說平台使用者，$c$ 是表示願意者中實際付費的比例（假設）。訪談人數依資訊飽和（Guest 等，2006；異質樣本宜 12 至 20 次），問卷誤差為 $\pm 1.96\sqrt{p(1-p)/n}$。
"""
open(os.path.join(ROOT, "面向", "D_商業環境", "D_關卡門檻倒推_20261203.md"), "w", encoding="utf-8").write(md)
print(md)
