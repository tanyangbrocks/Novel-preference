"""簡報 v0.4（圖一律用 plotnine）：以分析圖為主（邏輯迴歸、文字分析、主題模型、情緒、模擬、敏感度、擴散曲線）。
不限 5 分鐘；結果不理想的分析（情緒詞典法、主題模型）也放，並在圖上說明。
輸出：簡報/figs/*.png、簡報/期末上台簡報_v0.4.pptx（已存在時加 --force 才覆蓋）。
"""
import contextlib
import csv
import io
import math
import os
import sys

import numpy as np
import pandas as pd
from plotnine import (aes, annotate, coord_flip, element_blank, element_rect, element_text, facet_wrap, geom_col, geom_hline, geom_label,
                      geom_line, geom_point, geom_rect, geom_segment, geom_text, geom_tile, geom_vline, ggplot, labs, scale_color_manual,
                      scale_fill_gradient, scale_fill_gradient2, scale_fill_identity, scale_fill_manual, scale_size_continuous,
                      scale_x_continuous, scale_x_discrete, scale_x_log10, scale_y_continuous, theme, theme_classic, theme_void)
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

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

FIG = P("簡報", "figs")
os.makedirs(FIG, exist_ok=True)
INK, GRAY, ACC, BLUE, SUB = "#1A1A1A", "#C4C4C0", "#D96C2C", "#2F5D8A", "#666666"
FONT = "Microsoft JhengHei"
W, H = 12.4, 5.2


def read(p):
    return pd.read_csv(P(*p.split("/")), encoding="utf-8-sig")


def theme_slide(w=W, h=H, **kw):
    base = theme_classic(base_size=16, base_family=FONT) + theme(
        figure_size=(w, h), text=element_text(family=FONT, color=INK), legend_title=element_text(size=13),
        legend_text=element_text(size=12), strip_background=element_blank(), strip_text=element_text(size=15, ha="left"),
        plot_background=element_rect(fill="white", color="white"))
    return base + theme(**kw) if kw else base


NOAXIS_X = dict(axis_text_x=element_blank(), axis_ticks_major_x=element_blank(), axis_line_x=element_blank())
NOFRAME = dict(axis_line=element_blank(), axis_ticks=element_blank())


def save(plot, name):
    plot.save(os.path.join(FIG, name + ".png"), dpi=170, verbose=False)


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
     + geom_text(aes(label="標"), nudge_y=0.28, size=12, show_legend=False)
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

# 3 詞共現網絡（節點位置另行計算；線寬與數字是共現留言數，圓的大小是連結詞數）
co = read("data_processed/e_cooccurrence.csv")
co = co[~co["詞1"].isin(TOPIC) & ~co["詞2"].isin(TOPIC) & (co["PMI"] > 0.8)].head(55)
big = {"中國", "市場", "出版社", "創作", "故事", "網站"}
adj = {}
for a, b in zip(co["詞1"], co["詞2"]):
    adj.setdefault(a, set()).add(b)
    adj.setdefault(b, set()).add(a)
# 只留最大的相連群，避免孤立小群占版面
seen, comps = set(), []
for w in adj:
    if w not in seen:
        stack, comp = [w], set()
        while stack:
            v = stack.pop()
            if v not in seen:
                seen.add(v)
                comp.add(v)
                stack.extend(adj[v])
        comps.append(comp)
main_ = max(comps, key=len)
co = co[co["詞1"].isin(main_)]
nodes = sorted(set(co["詞1"]) | set(co["詞2"]))
idx = {w: i for i, w in enumerate(nodes)}
rng = np.random.default_rng(7)
pos = rng.uniform(-1, 1, (len(nodes), 2))
Adj = np.zeros((len(nodes), len(nodes)))
for _, r in co.iterrows():
    Adj[idx[r["詞1"]], idx[r["詞2"]]] = Adj[idx[r["詞2"]], idx[r["詞1"]]] = r["Jaccard"]
k = 1.4 / math.sqrt(len(nodes))
for it in range(600):
    diff = pos[:, None, :] - pos[None, :, :]
    dist = np.sqrt((diff ** 2).sum(-1)) + 1e-3
    rep = (k * k / dist ** 2)[:, :, None] * diff
    att = -(dist * (Adj > 0) * (0.35 + Adj) / k * 0.35)[:, :, None] * diff
    force = (rep + att).sum(1) - pos * 0.06
    step = 0.06 * (1 - it / 600) + 0.002
    ln = np.linalg.norm(force, axis=1, keepdims=True) + 1e-9
    pos += force / ln * np.minimum(ln, step)
pos -= pos.mean(0)
pos /= np.abs(pos).max(0)
# 與排名座標混合，把擠在中間的節點拉開
rank = np.argsort(np.argsort(pos, axis=0), axis=0) / (len(nodes) - 1) * 2 - 1
pos = 0.25 * pos + 0.75 * rank
deg = (Adj > 0).sum(1)
seg = pd.DataFrame([{"x": pos[idx[a]][0], "y": pos[idx[a]][1], "xend": pos[idx[b]][0], "yend": pos[idx[b]][1], "共現留言數": n}
                    for a, b, n in zip(co["詞1"], co["詞2"], co["共現留言數"])])
nd = pd.DataFrame({"x": pos[:, 0], "y": pos[:, 1], "詞": nodes, "連結詞數": deg})
lab = seg[seg["共現留言數"] >= 8].copy()
lab["mx"], lab["my"] = lab["x"] * 0.55 + lab["xend"] * 0.45, lab["y"] * 0.55 + lab["yend"] * 0.45
lab["標"] = lab["共現留言數"].astype(str)
save(ggplot() + geom_segment(seg, aes("x", "y", xend="xend", yend="yend", size="共現留言數"), color="#C4C4C0")
     + geom_point(nd, aes("x", "y", fill="連結詞數"), size=9, shape="o", color="white")
     + geom_label(lab, aes("mx", "my", label="標"), size=9, color=ACC, fill="white", label_size=0, label_padding=0.1)
     + geom_text(nd, aes("x", "y", label="詞"), size=12, nudge_y=0.085)
     + scale_size_continuous(range=(0.4, 3.2)) + scale_fill_gradient(low="#DCE6F0", high=ACC)
     + labs(size="線：共現留言數", fill="圓：連結詞數")
     + scale_x_continuous(expand=(0.05, 0)) + scale_y_continuous(expand=(0.08, 0))
     + theme_void(base_family=FONT) + theme(figure_size=(W, H), legend_position="right", plot_background=element_rect(fill="white", color="white")),
     "03_network")

# 3b 共現熱度圖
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
save(ggplot(cells, aes("b", "a", fill="n")) + geom_tile(color="white", size=1) + geom_text(aes(label="標"), size=11)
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
save(ggplot(tf, aes("鍵", "TFIDF", fill="色")) + geom_col(width=0.75) + geom_text(aes(label="標"), ha="left", size=9, nudge_y=0.001)
     + coord_flip() + facet_wrap("~面板", scales="free", ncol=3) + scale_fill_identity()
     + scale_x_discrete(labels=lambda ks: [k.split("|")[1] for k in ks]) + scale_y_continuous(expand=(0, 0, 0.3, 0))
     + labs(x="", y="") + theme_slide(h=5.4, panel_spacing_x=0.07, **NOAXIS_X), "04_tfidf")

# 5 主題模型
tp = read("data_processed/e_topics_nmf.csv")
tp["名"] = cat("主題 " + tp["主題"].astype(str), ["主題 %d" % v for v in tp["主題"]][::-1])
tp["pct"] = tp["留言占比"] * 100
tp["字"] = [f"{v:.0f}%　" + "、".join(w.split("、")[:7]) for v, w in zip(tp["pct"], tp["代表詞"])]
tp["色"] = np.where(tp["pct"] == tp["pct"].max(), BLUE, GRAY)
save(ggplot(tp, aes("名", "pct", fill="色")) + geom_col(width=0.75) + geom_text(aes(label="字"), ha="left", nudge_y=0.4, size=12)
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
     + geom_text(aes(y="位", label="標"), size=13) + coord_flip() + scale_fill_manual(values={"詞典判為正向": BLUE, "詞典判為負向": ACC})
     + scale_y_continuous(limits=(-40, 95)) + labs(x="", y="", fill="") + theme_slide(h=4.9, legend_position="top", **NOAXIS_X), "06_sentiment")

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
save(ggplot(ry, aes("年", "原因", fill="n")) + geom_tile(color="white", size=1) + geom_text(aes(label="n"), size=12)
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
     + theme_slide(h=5.0, legend_position="top", **{**NOFRAME, "axis_text_x": element_blank()}), "08_creators")

# 9 蒙地卡羅
mc = quiet_import("d_monte_carlo")
sam = mc.sam / 1e8
lo, med, hi = np.percentile(sam, [5, 50, 95])
h_, e_ = np.histogram(sam, bins=90, range=(0, 25))
hist = pd.DataFrame({"x": (e_[:-1] + e_[1:]) / 2, "y": h_ / len(sam) * 100})
hist["色"] = np.where((hist["x"] >= lo) & (hist["x"] <= hi), BLUE, GRAY)
top_y = hist["y"].max()
save(ggplot(hist, aes("x", "y", fill="色")) + geom_col(width=e_[1] - e_[0]) + scale_fill_identity()
     + geom_vline(xintercept=med, color=ACC, size=1.5)
     + annotate("text", x=med + 0.4, y=top_y * 0.97, label=f"中位數 {med:.1f} 億", color=ACC, ha="left", size=15, family=FONT)
     + annotate("text", x=hi + 0.6, y=top_y * 0.5, label=f"90% 區間\n{lo:.1f} 至 {hi:.1f} 億", color=BLUE, ha="left", size=15, family=FONT)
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
     + geom_text(aes("位", "y", label="標"), size=13) + geom_vline(xintercept=base)
     + scale_fill_manual(values={"取低值": GRAY, "取高值": ACC})
     + scale_y_continuous(breaks=list(range(1, len(order) + 1)), labels=[nm[k_] for k_ in order][::-1])
     + scale_x_continuous(limits=(0, tor["end"].max() + 2))
     + labs(x=f"只改一個參數時的市場規模（億元；中情境 {base:.1f}）", y="", fill="") + theme_slide(h=4.9, legend_position="top"), "10_tornado")

# 11 損益兩平線
net = 0.30 - C.PAY_FEE
mid = M.res["中"][2]
x = np.linspace(0, 0.12, 200)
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
     + geom_line(size=1.6) + geom_point(marks, size=4) + geom_text(marks, aes(label="標"), nudge_x=-0.35, nudge_y=170, size=14, show_legend=False)
     + annotate("text", x=5.15, y=-1800, label="假設可取得 5%", ha="left", size=12, family=FONT)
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
save(ggplot(ev, aes("低", "高", fill="v")) + geom_tile(color="white", size=1) + geom_text(aes(label="標"), size=13)
     + scale_fill_gradient2(low=ACC, mid="#FAFAF8", high="#6E93B8", midpoint=0, limits=(-lim, lim))
     + labs(x="低需求情境的機率", y="高需求情境的機率", fill="萬元") + theme_slide(h=4.9, **NOFRAME), "12_ev_heat")

# 13 Bass 累積曲線
t = np.linspace(0, 3, 200)
N = G.NEED["精簡"]
curve = pd.DataFrame({"月": t * 12, "人": [G.bass(v) / G.bass(3) * N for v in t]})
g6 = G.bass(0.5) / G.bass(3) * N
pts = pd.DataFrame({"月": [6, 36], "人": [g6, N], "標": [f"半年門檻 {g6:,.0f} 人", f"3 年打平 {N:,.0f} 人"], "lx": [6, 34.8], "ly": [g6 + 2300, N + 600]})
save(ggplot(curve, aes("月", "人")) + geom_line(color=BLUE, size=1.6)
     + geom_segment(pts, aes(x="月", xend="月", y=0, yend="人"), color=ACC, linetype="dashed")
     + geom_point(pts, color=ACC, size=5) + geom_text(pts.iloc[:1], aes("lx", "ly", label="標"), color=ACC, size=15, ha="left")
     + geom_text(pts.iloc[1:], aes("lx", "ly", label="標"), color=ACC, size=15, ha="right")
     + scale_x_continuous(breaks=list(range(0, 37, 6)), limits=(0, 37)) + scale_y_continuous(limits=(0, N * 1.14), labels=lambda v: [f"{a:,.0f}" for a in v])
     + labs(x="上線後月數", y="累積付費者（人）") + theme_slide(), "13_bass")

# 15 態度
labs_ = ["期待或支持", "平台已有但沒人看、不夠好", "缺平台不是主因或不看好", "談營運障礙（未表態）", "其他或無法判斷（未表態）"]
vals_ = [8, 31, 19, 22, 25]
st = pd.DataFrame({"態度": cat(labs_, labs_[::-1]), "n": vals_, "色": [ACC, BLUE, BLUE, GRAY, GRAY],
                   "標": [f"{v} 則" + (f"（表態者的 {v / 58:.0%}）" if i_ < 3 else "") for i_, v in enumerate(vals_)]})
save(ggplot(st, aes("態度", "n", fill="色")) + geom_col(width=0.72) + geom_text(aes(label="標"), ha="left", nudge_y=0.5, size=13)
     + coord_flip() + scale_fill_identity() + scale_y_continuous(limits=(0, 46)) + labs(x="", y="")
     + theme_slide(h=4.9, **NOAXIS_X), "15_stance")

# ---------------- 簡報
deg_order = [nodes[k_] for k_ in np.argsort(deg)[::-1][:2]]
import shutil
for src, dst in (("fig3_platforms", "14_platforms"),):
    shutil.copyfile(P("report", "figures", src + ".png"), os.path.join(FIG, dst + ".png"))
SLIDES = [
    ("用過小說平台的人，付費勝算是 1.78 倍", "01_logit", "邏輯迴歸；橘色為 95% 區間不含 1。人口特徵幾乎無法辨識誰用小說平台（McFadden R² 0.008）。文策院 2025 調查，未加權。"),
    ("創作者談出版、讀者、稿酬，沒有人談缺平台", "08_creators", "公開說法的人工勾選（研究者初判）；跨來源可能是同一人。"),
    ("相關討論圍繞中國、出版社與網文", "02_words", "PTT 嚴格相關留言 340 則；右圖與其餘 56,139 則比較。已排除臺灣、小說、平台等主題詞。"),
    (f"「{deg_order[0]}」與「{deg_order[1]}」連結的詞最多", "03_network", "同一則留言內共同出現。線與橘色數字是共現留言數（只標 8 則以上），圓的顏色是連結詞數；節點位置只為排版。"),
    ("中國與市場、出版社與漫畫最常一起出現", "03b_cooc_heat", "嚴格相關留言 340 則；數字是兩詞出現在同一則留言的次數，取共現總數最高的 12 詞。"),
    ("不同討論串，切入點不同", "04_tfidf", "TF-IDF：各串相對其他串特有的詞。"),
    ("原因的聲量集中在 2020 到 2022 年", "07_reason_year", "AI 初分；2021 年的高峰主要來自單一討論串。"),
    ("主題模型分出八群，邊界仍模糊", "05_topics", "NMF，K=8，1,779 則留言。主題未命名，需對照原文核對；屬探索結果。"),
    ("詞典情緒分析判不出立場", "06_sentiment", "NTUSD 加補充詞。立場為負面的留言，被判正向的仍多於負向；與立場方向一致僅 19／37，不用於結論。"),
    ("表態的人裡，只有 14% 期待臺灣平台", "15_stance", "PTT 提到平台的 105 則；歸類為 AI 初分、單一判讀。"),
    ("平台功能大多具備，分潤多半查不到", "14_platforms", "官方公開頁面逐項查核；灰色為資訊不足。"),
    ("市場中位數 8.1 億元，不確定性很大", "09_montecarlo", "蒙地卡羅 5 萬次；校正係數、網路小說占比等分布為假設。"),
    ("校正係數與網路小說占比最影響市場規模", "10_tornado", "單一參數換成低值或高值，其餘維持中情境。"),
    ("精簡成本取得 2% 即打平，基準要 4.7%", "11_breakeven", "固定成本由勞動部薪資加假設編制推估；抽成 30% 扣金流 2.75%。"),
    ("低需求機率愈高，直接進入愈可能虧損", "12_ev_heat", "基準成本、3 年期望淨額（萬元）；取得比例 5% 為假設。"),
    ("要 3 年打平，半年需約 1,800 名付費者", "13_bass", "Bass 擴散模型 p=0.03、q=0.38（Mahajan 等，1995），非小說平台實證值。"),
]

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)


def text(slide, x, y, w, h, s, size, color=INK, bold=False):
    tf = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    tf.word_wrap = True
    r = tf.paragraphs[0].add_run()
    r.text = s
    f = r.font
    f.size, f.bold, f.name = Pt(size), bold, "Microsoft JhengHei"
    f.color.rgb = RGBColor.from_string(color[1:])
    rpr = r._r.get_or_add_rPr()
    ea = rpr.makeelement(qn("a:ea"), {})
    ea.set("typeface", "Microsoft JhengHei")
    rpr.append(ea)


cover = prs.slides.add_slide(prs.slide_layouts[6])
text(cover, 1.0, 2.3, 11.3, 1.2, "臺灣原創網路小說平台，該不該做？", 44, INK, True)
text(cover, 1.0, 3.8, 11.3, 0.8, "小說偏好分析與原創小說平台決策", 24, SUB)
text(cover, 1.0, 5.6, 11.3, 0.6, "譚揚勳　臺師大企管 117", 20, SUB)
for title, fig_name, note in SLIDES:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    text(s, 0.55, 0.3, 12.3, 0.9, title, 32, INK, True)
    path = os.path.join(FIG, fig_name + ".png")
    from PIL import Image
    iw, ih = Image.open(path).size
    wmax, hmax = 12.4, 5.35
    scale = min(wmax / iw, hmax / ih)
    s.shapes.add_picture(path, Inches((13.333 - iw * scale) / 2), Inches(1.35), Inches(iw * scale), Inches(ih * scale))
    text(s, 0.55, 6.85, 12.3, 0.5, note, 13, SUB)

s = prs.slides.add_slide(prs.slide_layouts[6])
text(s, 0.55, 0.3, 12.3, 0.9, "建議：先驗證，再做 3 人的窄題材原型", 32, INK, True)
for i, (head, body) in enumerate((("1　輕量驗證（1 至 2 個月）", "找出創作者轉換條件；讀者付費意願的區間下限高於 14%"),
                                  ("2　窄題材原型（6 個月）", "公開分潤、先補貼作者；半年付費者約 1,800 人"),
                                  ("3　擴大", "用實際付費人數重算，3 年內可打平才投入"))):
    text(s, 0.8, 1.9 + i * 1.45, 11.8, 0.6, head, 28, ACC, True)
    text(s, 0.8, 2.55 + i * 1.45, 11.8, 0.6, body, 22, INK)
text(s, 0.55, 6.85, 12.3, 0.5, "門檻由損益兩平倒推；願意者一成實際付費與 3 年打平為假設。", 13, SUB)

OUT = P("簡報", "期末上台簡報_v0.4.pptx")
if os.path.exists(OUT) and "--force" not in sys.argv:
    print("已存在，未覆蓋")
else:
    prs.save(OUT)
    print("輸出", OUT, len(prs.slides), "張")
