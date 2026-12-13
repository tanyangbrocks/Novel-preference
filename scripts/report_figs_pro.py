"""報告用分析圖（plotnine）：邏輯迴歸、讀者比例與區間、創作者矩陣、關鍵詞散布、詞共現、主題模型、詞典情緒、
原因×年份、態度方格、蒙地卡羅、敏感度、損益兩平、期望淨額、擴散曲線。輸出 report/figures/pro_*.png。
圖題由各章 .qmd 提供，圖內不放標題。
"""
import contextlib
import csv
import io
import math
import os
import sys

import numpy as np
import pandas as pd
from plotnine import (aes, annotate, coord_flip, element_blank, element_rect, element_text, facet_wrap, geom_col, geom_hline, geom_label, coord_fixed,
                      geom_line, geom_point, geom_rect, geom_segment, geom_text, geom_tile, geom_vline, ggplot, labs, scale_color_manual,
                      scale_fill_gradient, scale_fill_gradient2, scale_fill_identity, scale_fill_manual, scale_size_continuous,
                      scale_x_continuous, scale_x_discrete, scale_x_log10, scale_y_continuous, theme, theme_classic, theme_void)

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


def P(*a):
    return os.path.join(ROOT, *a)


def quiet_import(name):
    real = sys.stdout

    class Q(io.TextIOBase):
        def reconfigure(self, **k):
            pass

        def write(self, t):
            return len(t)

    sys.stdout = Q()
    try:
        return __import__(name)
    finally:
        sys.stdout = real


M = quiet_import("d_market_estimate")
C = quiet_import("d_cost_bottom_up")
G = quiet_import("d_gates")

FIG = P("report", "figures")
os.makedirs(FIG, exist_ok=True)
INK, GRAY, ACC, BLUE, SUB = "#1A1A1A", "#C4C4C0", "#D96C2C", "#2F5D8A", "#666666"
FONT = "Microsoft JhengHei"
W, H = 9.6, 5.0


def read(p):
    return pd.read_csv(P(*p.split("/")), encoding="utf-8-sig")


def theme_slide(w=W, h=H, **kw):
    base = theme_classic(base_size=12, base_family=FONT) + theme(
        figure_size=(w, h), text=element_text(family=FONT, color=INK), legend_title=element_text(size=10.5),
        legend_text=element_text(size=7.4), strip_background=element_blank(), strip_text=element_text(size=11.5, ha="left"),
        plot_background=element_rect(fill="white", color="white"))
    return base + theme(**kw) if kw else base


NOAXIS_X = dict(axis_text_x=element_blank(), axis_ticks_major_x=element_blank(), axis_line_x=element_blank())
NOFRAME = dict(axis_line=element_blank(), axis_ticks=element_blank())


def save(plot, name):
    plot.save(os.path.join(FIG, "pro_" + name.split("_", 1)[1] + ".png"), dpi=190, verbose=False)


def cat(values, order):
    return pd.Categorical(values, categories=list(order), ordered=True)


TOPIC = {l.strip() for l in open(P("reference", "topic_words.txt"), encoding="utf-8") if l.strip()} | {"台灣", "臺灣"}

# 1 邏輯迴歸森林圖
d = read("面向/A_讀者偏好與消費/A_邏輯迴歸_20261130.csv")
d = d[~d["變數"].str.contains("截距|常數")].copy()
d["模型名"] = np.where(d["模型"].str.startswith("一"), "誰用過小說平台（全體 2,000 人）", "誰有付費（電子圖書讀者 694 人）")
d["模型名"] = cat(d["模型名"], ["誰用過小說平台（全體 2,000 人）", "誰有付費（電子圖書讀者 694 人）"])
d["變"] = [v.split("（")[0] for v in d["變數"]]
d["變"] = cat(d["變"], list(dict.fromkeys(d["變"]))[::-1])
d["顯著"] = np.where((d["下限"] > 1) | (d["上限"] < 1), "區間不含 1", "區間含 1")
d["標"] = d["勝算比"].map("{:.2f}".format)
save(ggplot(d, aes("勝算比", "變", color="顯著")) + geom_vline(xintercept=1, linetype="dashed")
     + geom_segment(aes(x="下限", xend="上限", y="變", yend="變"), size=1.8) + geom_point(size=4)
     + geom_text(aes(label="標"), nudge_y=0.28, size=8.9, show_legend=False)
     + facet_wrap("~模型名", ncol=2) + scale_x_log10(breaks=[0.7, 1, 1.5, 2, 3], labels=["0.7", "1", "1.5", "2", "3"])
     + scale_color_manual(values={"區間不含 1": ACC, "區間含 1": "#9A9A96"})
     + labs(x="勝算比（95% 區間）", y="", color="") + theme_slide(legend_position="top"), "01_logit")

# 2 詞頻與關鍵詞
NEG_W = {"沒有", "不是", "可能", "不會", "不能", "但是", "不要", "不用", "可是", "只是", "不過", "雖然"}
wf = read("data_processed/e_wordfreq_relevant.csv")
wf = wf[~wf["詞"].isin(TOPIC | NEG_W)].head(15)
ky = read("data_processed/e_keyness.csv")
ky = ky[~ky["詞"].isin(TOPIC)].head(15)
both = pd.concat([pd.DataFrame({"詞": wf["詞"], "值": wf["次數"], "面板": "出現次數"}),
                  pd.DataFrame({"詞": ky["詞"], "值": ky["G2"], "面板": "相對其餘留言的突出程度（G²）"})])
both["鍵"] = both["面板"] + "|" + both["詞"]
both["鍵"] = cat(both["鍵"], list(both["鍵"])[::-1])
both["面板"] = cat(both["面板"], ["出現次數", "相對其餘留言的突出程度（G²）"])
both["色"] = [ACC if k < 3 else GRAY for k in list(range(len(wf))) + list(range(len(ky)))]
save(ggplot(both, aes("鍵", "值", fill="色")) + geom_col(width=0.75) + coord_flip() + facet_wrap("~面板", scales="free", ncol=2)
     + scale_fill_identity() + scale_x_discrete(labels=lambda ks: [k.split("|")[1] for k in ks]) + labs(x="", y="")
     + theme_slide(panel_spacing_x=0.09), "02_words")

# 3 詞共現熱度圖
co_all = read("data_processed/e_cooccurrence.csv")
co_all = co_all[~co_all["詞1"].isin(TOPIC) & ~co_all["詞2"].isin(TOPIC)]
tot = {}
for a, b, n in zip(co_all["詞1"], co_all["詞2"], co_all["共現留言數"]):
    tot[a] = tot.get(a, 0) + n
    tot[b] = tot.get(b, 0) + n
words = [w for w, _ in sorted(tot.items(), key=lambda kv: -kv[1])[:12]]
look = {(a, b): n for a, b, n in zip(co_all["詞1"], co_all["詞2"], co_all["共現留言數"])}
cells = pd.DataFrame([{"a": a, "b": b, "n": look.get((a, b), look.get((b, a), 0))}
                      for i_, a in enumerate(words) for j_, b in enumerate(words) if j_ < i_])
cells["a"] = cat(cells["a"], words[::-1])
cells["b"] = cat(cells["b"], words)
cells["標"] = np.where(cells["n"] > 0, cells["n"].astype(str), "")
save(ggplot(cells, aes("b", "a", fill="n")) + geom_tile(color="white", size=1) + geom_text(aes(label="標"), size=8.1)
     + scale_fill_gradient(low="#FAFAF8", high=ACC) + labs(x="", y="", fill="共現留言數")
     + theme_slide(**NOFRAME), "03b_cooc_heat")

# 4 TF-IDF
tf = read("data_processed/e_tfidf_threads.csv")
threads = list(dict.fromkeys(tf["討論串"]))[:6]
tf = tf[tf["討論串"].isin(threads)].groupby("討論串", sort=False).head(6).copy()
short = {t: t.split("（")[0][:13] + ("…" if len(t.split("（")[0]) > 13 else "") for t in threads}
tf["面板"] = cat(tf["討論串"].map(short), [short[t] for t in threads])
tf["鍵"] = tf["討論串"] + "|" + tf["詞"]
tf["色"] = np.where(tf.groupby("討論串").cumcount() == 0, ACC, GRAY)
tf["鍵"] = cat(tf["鍵"], list(tf["鍵"])[::-1])
tf["標"] = tf["TFIDF"].map("{:.3f}".format)
save(ggplot(tf, aes("鍵", "TFIDF", fill="色")) + geom_col(width=0.75) + geom_text(aes(label="標"), ha="left", size=6.7, nudge_y=0.001)
     + coord_flip() + facet_wrap("~面板", scales="free", ncol=3) + scale_fill_identity()
     + scale_x_discrete(labels=lambda ks: [k.split("|")[1] for k in ks]) + scale_y_continuous(expand=(0, 0, 0.3, 0))
     + labs(x="", y="") + theme_slide(h=5.13, panel_spacing_x=0.07, **NOAXIS_X), "04_tfidf")

# 5 主題模型
tp = read("data_processed/e_topics_nmf.csv")
tp["名"] = cat("主題 " + tp["主題"].astype(str), ["主題 %d" % v for v in tp["主題"]][::-1])
tp["pct"] = tp["留言占比"] * 100
tp["字"] = [f"{v:.0f}%　" + "、".join(w.split("、")[:7]) for v, w in zip(tp["pct"], tp["代表詞"])]
tp["色"] = np.where(tp["pct"] == tp["pct"].max(), BLUE, GRAY)
save(ggplot(tp, aes("名", "pct", fill="色")) + geom_col(width=0.75) + geom_text(aes(label="字"), ha="left", nudge_y=0.4, size=8.9)
     + coord_flip() + scale_fill_identity() + scale_y_continuous(limits=(0, tp["pct"].max() + 42))
     + labs(x="", y="占留言的比例（%）") + theme_slide(), "05_topics")

# 6 情緒（詞典法）與立場
se = read("data_processed/e_sentiment_by_topic.csv")
se = se[(se["詞表"] == "NTUSD＋補充詞") & se["AI 初分立場"].isin(["正面", "負面", "混合"])].reset_index(drop=True)
se["列"] = [f"立場{v}（{n} 則）" for v, n in zip(se["AI 初分立場"], se["留言數"])]
long = pd.concat([pd.DataFrame({"列": se["列"], "值": se["分數>0"] / se["留言數"] * 100, "判定": "詞典判為正向"}),
                  pd.DataFrame({"列": se["列"], "值": -se["分數<0"] / se["留言數"] * 100, "判定": "詞典判為負向"})])
long["列"] = cat(long["列"], list(se["列"])[::-1])
long["標"] = long["值"].abs().map("{:.0f}%".format)
long["位"] = long["值"] + np.sign(long["值"]) * 5
save(ggplot(long, aes("列", "值", fill="判定")) + geom_col(width=0.7) + geom_hline(yintercept=0)
     + geom_text(aes(y="位", label="標"), size=9.6) + coord_flip() + scale_fill_manual(values={"詞典判為正向": BLUE, "詞典判為負向": ACC})
     + scale_y_continuous(limits=(-40, 95)) + labs(x="", y="", fill="") + theme_slide(h=4.66, legend_position="top", **NOAXIS_X), "06_sentiment")

# 7 原因 × 年份熱度圖
fp = [r for r in csv.DictReader(open(P("data_processed", "e_coding_firstpass.csv"), encoding="utf-8-sig")) if r["relevant_firstpass"] == "Y"]
years = sorted({r["thread_date"][:4] for r in fp})
cnt = {}
for r in fp:
    for t in r["reasons"].split("|"):
        if t:
            cnt.setdefault(t, dict.fromkeys(years, 0))[r["thread_date"][:4]] += 1
names = sorted(cnt, key=lambda t: -sum(cnt[t].values()))
short_r = {n: n.split(" ", 1)[1] if n[:1] == "R" and " " in n else n for n in names}
ry = pd.DataFrame([{"原因": short_r[n], "年": y, "n": cnt[n][y]} for n in names for y in years])
ry["原因"] = cat(ry["原因"], [short_r[n] for n in names][::-1])
save(ggplot(ry, aes("年", "原因", fill="n")) + geom_tile(color="white", size=1) + geom_text(aes(label="n"), size=8.9)
     + scale_fill_gradient(low="#FAFAF8", high=ACC) + labs(x="", y="", fill="留言數") + theme_slide(**NOFRAME), "07_reason_year")

# 8 創作者 × 主題矩陣
cm = read("面向/B_創作者想法/B_想法矩陣.csv")
cols = list(cm.columns[2:-1])
mat = cm[cols].fillna(0).astype(int).to_numpy()
nw = len(cm)
row_names = [f"{'臺灣缺本土平台' if '缺乏' in c else c}　{mat[:, i].sum()}／{nw}" for i, c in enumerate(cols)]
cr = pd.DataFrame([{"作者": a, "主題": row_names[i], "談到": "有" if mat[a, i] else "無"} for a in range(nw) for i in range(len(cols))])
cr["主題"] = cat(cr["主題"], row_names[::-1])
save(ggplot(cr, aes("作者", "主題", fill="談到")) + geom_tile(color="white", size=1.2)
     + annotate("rect", xmin=-0.5, xmax=nw - 0.5, ymin=0.5, ymax=1.5, fill="none", color=ACC, size=1.5)
     + scale_fill_manual(values={"有": BLUE, "無": "#EFEFEC"}) + labs(x=f"每一欄是一位創作者（{nw} 位）", y="", fill="有沒有談到")
     + theme_slide(h=4.75, legend_position="top", **{**NOFRAME, "axis_text_x": element_blank()}), "08_creators")

# 9 蒙地卡羅
mc = quiet_import("d_monte_carlo")
sam = mc.sam / 1e8
lo, med, hi = np.percentile(sam, [5, 50, 95])
h_, e_ = np.histogram(sam, bins=40, range=(0.5, 7.5))
hist = pd.DataFrame({"x": (e_[:-1] + e_[1:]) / 2, "y": h_ / len(sam) * 100})
hist["色"] = np.where((hist["x"] >= lo) & (hist["x"] <= hi), BLUE, GRAY)
top_y = hist["y"].max()
_c = quiet_import("d_cost_bottom_up")
need = _c.res["精簡"]["total"] / ((0.30 - _c.PAY_FEE) * 0.05) / 1e8
save(ggplot(hist, aes("x", "y", fill="色")) + geom_col(width=e_[1] - e_[0]) + scale_fill_identity()
     + geom_vline(xintercept=need, linetype="dashed", size=1)
     + annotate("text", x=need - 0.9, y=top_y * 0.97, label=f"打平需要 {need:.1f} 億", ha="right", size=10, family=FONT)
     + geom_vline(xintercept=med, color=ACC, size=1.5)
     + annotate("text", x=med + 0.4, y=top_y * 0.97, label=f"中位數 {med:.1f} 億", color=ACC, ha="left", size=11.1, family=FONT)
     + annotate("text", x=hi + 0.6, y=top_y * 0.5, label=f"90% 區間\n{lo:.1f} 至 {hi:.1f} 億", color=BLUE, ha="left", size=11.1, family=FONT)
     + labs(x="網路小說年消費 SAM（億元）", y="抽樣比例（%）") + theme_slide(), "09_montecarlo")

# 10 敏感度（龍捲風圖）
base = M.res["中"][2] / 1e8
span = {}
for key, level, v in M.sens:
    span.setdefault(key, {})[level] = v / 1e8
nm = {"users_share": "小說平台使用者占比", "monthly": "每月消費", "calib": "自述金額校正係數", "novel_share": "網路小說占比"}
order = sorted(span, key=lambda k_: span[k_]["高"] - span[k_]["低"], reverse=True)
tor = pd.DataFrame([{"y": len(order) - i, "參數": nm[k_], "end": span[k_][lv], "取值": f"取{lv}值"} for i, k_ in enumerate(order) for lv in ("低", "高")])
tor["xmin"] = np.minimum(tor["end"], base)
tor["xmax"] = np.maximum(tor["end"], base)
tor["ymin"], tor["ymax"] = tor["y"] - 0.35, tor["y"] + 0.35
tor["位"] = tor["end"] + np.where(tor["end"] < base, -0.55, 0.55)
tor["標"] = tor["end"].map("{:.1f}".format)
save(ggplot(tor) + geom_rect(aes(xmin="xmin", xmax="xmax", ymin="ymin", ymax="ymax", fill="取值"))
     + geom_text(aes("位", "y", label="標"), size=9.6) + geom_vline(xintercept=base)
     + scale_fill_manual(values={"取低值": GRAY, "取高值": ACC})
     + scale_y_continuous(breaks=list(range(1, len(order) + 1)), labels=[nm[k_] for k_ in order][::-1])
     + scale_x_continuous(limits=(0, tor["end"].max() + 2))
     + labs(x=f"只改一個參數時的市場規模（億元；中情境 {base:.1f}）", y="", fill="") + theme_slide(h=4.66, legend_position="top"), "10_tornado")

# 11 損益兩平線
net = 0.30 - C.PAY_FEE
mid = M.res["中"][2]
x = np.linspace(0, 0.26, 200)
lines, marks = [], []
for name, v in C.res.items():
    F = v["total"]
    lab_ = f"{name}（{F/1e4:,.0f} 萬／年）"
    lines += [{"x": q * 100, "y": (mid * q * net - F) / 1e4, "成本": lab_} for q in x]
    be = F / net / mid * 100
    marks.append({"x": be, "y": 0, "成本": lab_, "標": f"{be:.1f}%"})
lines, marks = pd.DataFrame(lines), pd.DataFrame(marks)
legend_order = list(dict.fromkeys(lines["成本"]))
lines["成本"], marks["成本"] = cat(lines["成本"], legend_order), cat(marks["成本"], legend_order)
save(ggplot(lines, aes("x", "y", color="成本")) + geom_hline(yintercept=0) + geom_vline(xintercept=5, linetype="dashed")
     + geom_line(size=1.6) + geom_point(marks, size=4) + geom_text(marks, aes(label="標"), nudge_x=-0.35, nudge_y=170, size=10.4, show_legend=False)
     + annotate("text", x=5.2, y=-3300, label="假設可取得 5%", ha="left", size=8.9, family=FONT)
     + scale_color_manual(values=[ACC, BLUE, "#8A8A86"]) + labs(x="取得中情境市場的比例（%）", y="年淨額（萬元）", color="")
     + theme_slide(legend_position="top"), "11_breakeven")

# 12 期望淨額熱度圖（情境機率）
COST = round(C.res["基準"]["total"], -4)
REV = {k_: M.res[k_][2] * 0.05 * net for k_ in ("低", "中", "高")}
pay = {k_: 3 * (REV[k_] - COST) for k_ in REV}
pls, phs = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6], [0.0, 0.1, 0.2, 0.3]
ev = pd.DataFrame([{"低": f"{pl:.0%}", "高": f"{ph:.0%}", "v": (pl * pay["低"] + (1 - pl - ph) * pay["中"] + ph * pay["高"]) / 1e4} for ph in phs for pl in pls])
ev["低"] = cat(ev["低"], [f"{v:.0%}" for v in pls])
ev["高"] = cat(ev["高"], [f"{v:.0%}" for v in phs])
ev["標"] = ev["v"].map("{:,.0f}".format)
lim = ev["v"].abs().max()
save(ggplot(ev, aes("低", "高", fill="v")) + geom_tile(color="white", size=1) + geom_text(aes(label="標"), size=9.6)
     + scale_fill_gradient2(low=ACC, mid="#FAFAF8", high="#6E93B8", midpoint=0, limits=(-lim, lim))
     + labs(x="低需求情境的機率", y="高需求情境的機率", fill="萬元") + theme_slide(h=4.66, **NOFRAME), "12_ev_heat")

# 13 Bass 累積曲線
t = np.linspace(0, 3, 200)
N = G.NEED["精簡"]
curve = pd.DataFrame({"月": t * 12, "人": [G.bass(v) / G.bass(3) * N for v in t]})
g6 = G.bass(0.25) / G.bass(3) * N
pts = pd.DataFrame({"月": [3, 36], "人": [g6, N], "標": [f"第 3 個月門檻 {g6:,.0f} 人", f"3 年打平 {N:,.0f} 人"], "lx": [3, 34.8], "ly": [g6 + 7500, N + 600]})
save(ggplot(curve, aes("月", "人")) + geom_line(color=BLUE, size=1.6)
     + geom_segment(pts, aes(x="月", xend="月", y=0, yend="人"), color=ACC, linetype="dashed")
     + geom_point(pts, color=ACC, size=5) + geom_text(pts.iloc[:1], aes("lx", "ly", label="標"), color=ACC, size=11.5, ha="left")
     + geom_text(pts.iloc[1:], aes("lx", "ly", label="標"), color=ACC, size=11.1, ha="right")
     + scale_x_continuous(breaks=list(range(0, 37, 6)), limits=(0, 37)) + scale_y_continuous(limits=(0, N * 1.14), labels=lambda v: [f"{a:,.0f}" for a in v])
     + labs(x="上線後月數", y="累積付費者（人）") + theme_slide(), "13_bass")

# 15 態度
labs_ = ["期待或支持", "平台已有但沒人看、不夠好", "缺平台不是主因或不看好", "談營運障礙（未表態）", "其他或無法判斷（未表態）"]
vals_ = [8, 31, 19, 22, 25]
st = pd.DataFrame({"態度": cat(labs_, labs_[::-1]), "n": vals_, "色": [ACC, BLUE, BLUE, GRAY, GRAY],
                   "標": [f"{v} 則" + (f"（表態者的 {v / 58:.0%}）" if i_ < 3 else "") for i_, v in enumerate(vals_)]})
save(ggplot(st, aes("態度", "n", fill="色")) + geom_col(width=0.72) + geom_text(aes(label="標"), ha="left", nudge_y=0.5, size=9.6)
     + coord_flip() + scale_fill_identity() + scale_y_continuous(limits=(0, 46)) + labs(x="", y="")
     + theme_slide(h=4.66, **NOAXIS_X), "15_stance")


# 讀者比例與 95% 區間（取代原本四個長條子圖）
def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h) * 100, (c + h) * 100


groups = [("全體受訪者（2,000 人，2025）", [("閱讀文學圖書", 923, 2000), ("讀電子圖書", 694, 2000), ("用過小說相關平台", 146, 2000)]),
          ("文學圖書讀者（923 人）", [("讀過臺灣創作者作品", 639, 923), ("用數位電子閱讀", 500, 923)]),
          ("電子圖書讀者（694 人）", [("每月有付費", 418, 694), ("用過任一小說相關平台", 146, 694), ("用過鏡文學", 87, 694), ("用過 POPO 原創", 58, 694), ("用過 CxC", 28, 694)]),
          ("小說與網路小說讀者的題材（894 人，2022）", [(g, round(v * 8.94), 894) for g, v in (("浪漫愛情", 37), ("推理懸疑", 36), ("奇幻冒險", 32), ("校園青春成長", 23), ("心靈治癒勵志", 21), ("武俠動作", 20))])]
rd = []
for g, items in groups:
    for name, k, n in items:
        lo_, hi_ = wilson(k, n)
        rd.append({"群": g, "項": g + "|" + name, "p": k / n * 100, "lo": lo_, "hi": hi_})
rd = pd.DataFrame(rd)
rd["群"] = cat(rd["群"], [g for g, _ in groups])
rd["項"] = cat(rd["項"], list(rd["項"])[::-1])
rd["標"] = rd["p"].map("{:.1f}%".format)
rd.loc[rd["群"] == groups[3][0], "標"] = rd.loc[rd["群"] == groups[3][0], "p"].map("{:.0f}%".format)
save(ggplot(rd, aes("項", "p")) + geom_segment(aes(x="項", xend="項", y=0, yend="p"), color="#D8D8D4", size=0.8)
     + geom_segment(aes(x="項", xend="項", y="lo", yend="hi"), color=BLUE, size=2.4, alpha=0.55) + geom_point(color=BLUE, size=2.8)
     + geom_text(aes(y="hi", label="標"), ha="left", nudge_y=1.5, size=8.5) + coord_flip()
     + facet_wrap("~群", ncol=1, scales="free_y") + scale_x_discrete(labels=lambda ks: [k.split("|")[1] for k in ks])
     + scale_y_continuous(limits=(0, 82)) + labs(x="", y="比例（%）；粗線為 95% 區間")
     + theme_slide(h=7.6, panel_spacing_y=0.025), "x_readers")

# 關鍵詞散布：偏向程度 × 顯著程度 × 次數
kw = read("data_processed/e_keyness.csv")
kw = kw[~kw["詞"].isin(TOPIC)].head(40).copy()
# 只標 G² 最高的詞與偏向程度特別高的詞，避免重疊
show = set(kw.sort_values("G2", ascending=False)["詞"].head(9)) | set(kw[kw["log2比"] >= 4]["詞"]) | {"中國"}
kw["標"] = np.where(kw["詞"].isin(show), kw["詞"], "")
kw["ly"] = kw["G2"] + 8
for w, dy in (("出版", -16), ("愛情", -15), ("三木", 6), ("參賽", -15)):
    kw.loc[kw["詞"] == w, "ly"] = kw.loc[kw["詞"] == w, "G2"] + dy
save(ggplot(kw, aes("log2比", "G2")) + geom_point(aes(size="相關次數"), color=BLUE, alpha=0.45)
     + geom_text(aes(y="ly", label="標"), size=9)
     + scale_size_continuous(range=(1.5, 11)) + scale_y_continuous(limits=(0, 232))
     + labs(x="偏向相關留言的程度（log2 倍數）", y="G²（愈高愈突出）", size="相關留言\n出現次數")
     + theme_slide(h=5.4), "x_keyness")

# 態度方格：一格一則留言
cats = [("期待或支持", 8, ACC), ("平台已有但沒人看、不夠好", 31, BLUE), ("缺平台不是主因或不看好", 19, "#7F9FC0"),
        ("談營運障礙（未表態）", 22, "#C4C4C0"), ("其他或無法判斷（未表態）", 25, "#E6E6E2")]
cells_, k = [], 0
for name, n, _ in cats:
    lab_ = f"{name}　{n} 則"
    for _i in range(n):
        cells_.append({"x": k // 7, "y": 6 - k % 7, "類": lab_})
        k += 1
wf_ = pd.DataFrame(cells_)
order_ = [f"{name}　{n} 則" for name, n, _ in cats]
wf_["類"] = cat(wf_["類"], order_)
save(ggplot(wf_, aes("x", "y", fill="類")) + geom_tile(color="white", size=1.6)
     + scale_fill_manual(values=[c for _, _, c in cats]) + coord_fixed() + labs(x="", y="", fill="一格＝一則留言")
     + theme_slide(h=3.6, axis_line=element_blank(), axis_ticks=element_blank(), axis_text=element_blank(), legend_position="right"), "x_stance")
