"""簡報 v0.3：以分析圖為主（邏輯迴歸、文字分析、主題模型、情緒、模擬、敏感度、擴散曲線）。
不限 5 分鐘；結果不理想的分析（情緒詞典法、主題模型）也放，並在圖上說明。
輸出：簡報/figs/*.png、簡報/期末上台簡報_v0.3.pptx（已存在時加 --force 才覆蓋）。
"""
import contextlib
import csv
import io
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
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
plt.rcParams.update({"font.sans-serif": ["Microsoft JhengHei"], "axes.unicode_minus": False, "font.size": 17,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#888888", "text.color": INK})
W, H = 12.4, 5.2


def read(p):
    return pd.read_csv(P(*p.split("/")), encoding="utf-8-sig")


def new(w=W, h=H, **kw):
    return plt.subplots(figsize=(w, h), layout="constrained", **kw)


def save(fig, name):
    fig.savefig(os.path.join(FIG, name + ".png"), dpi=170, facecolor="white")
    plt.close(fig)


TOPIC = {l.strip() for l in open(P("reference", "topic_words.txt"), encoding="utf-8") if l.strip()} | {"台灣", "臺灣"}

# 1 邏輯迴歸森林圖
d = read("面向/A_讀者偏好與消費/A_邏輯迴歸_20261130.csv")
models = list(dict.fromkeys(d["模型"]))
fig, axes = new(ncols=2, sharex=True)
for ax, m in zip(axes, models):
    s = d[d["模型"] == m]
    s = s[~s["變數"].str.contains("截距|常數")].reset_index(drop=True)
    for i, r in s.iterrows():
        sig = r["下限"] > 1 or r["上限"] < 1
        col = ACC if sig else "#9A9A96"
        ax.plot([r["下限"], r["上限"]], [i, i], color=col, lw=3)
        ax.plot(r["勝算比"], i, "o", color=col, ms=10)
        ax.text(r["上限"] * 1.03, i, f"{r['勝算比']:.2f}", va="center", fontsize=14, color=col)
    ax.axvline(1, color=INK, ls="--", lw=1)
    ax.set_yticks(range(len(s)), [v.split("（")[0] for v in s["變數"]], fontsize=14)
    ax.invert_yaxis()
    ax.set_title("誰用過小說平台（全體 2,000 人）" if m.startswith("一") else "誰有付費（電子圖書讀者 694 人）", fontsize=16, loc="left")
    ax.set_xscale("log")
    ax.set_xticks([0.7, 1, 1.5, 2, 3], ["0.7", "1", "1.5", "2", "3"])
    ax.set_xlim(0.65, 3.4)
    ax.minorticks_off()
    ax.set_xlabel("勝算比（95% 區間）", fontsize=14)
save(fig, "01_logit")

# 2 詞頻與關鍵詞
wf = read("data_processed/e_wordfreq_relevant.csv")
wf = wf[~wf["詞"].isin(TOPIC | {"沒有", "不是", "可能", "不會", "不能", "但是", "不要", "不用", "可是", "只是", "不過", "雖然"})].head(15)
ky = read("data_processed/e_keyness.csv")
ky = ky[~ky["詞"].isin(TOPIC)].head(15)
fig, axes = new(ncols=2)
for ax, (labs, vals, title) in zip(axes, [(wf["詞"], wf["次數"], "出現次數"), (ky["詞"], ky["G2"], "相對其餘留言的突出程度（G²）")]):
    ax.barh(range(len(labs)), vals, color=[ACC if i < 3 else GRAY for i in range(len(labs))])
    ax.set_yticks(range(len(labs)), labs, fontsize=14)
    ax.invert_yaxis()
    ax.set_title(title, fontsize=16, loc="left")
    ax.tick_params(axis="x", labelsize=12)
save(fig, "02_words")

# 3 詞共現網絡（自寫力導向配置）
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
fig, ax = new()
for _, r in co.iterrows():
    a, b = pos[idx[r["詞1"]]], pos[idx[r["詞2"]]]
    ax.plot([a[0], b[0]], [a[1], b[1]], color="#BBBBB6", lw=0.5 + r["共現留言數"] / 3.5, alpha=0.7, zorder=1)
top = set(np.argsort(deg)[::-1][:6])
for i, w in enumerate(nodes):
    ax.scatter(*pos[i], s=120 + deg[i] * 70, color=ACC if i in top else "#9DB4CC", zorder=2, edgecolor="white", alpha=0.85)
    ax.text(pos[i][0], pos[i][1], w, ha="center", va="center", fontsize=14, zorder=3,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.72))
ax.set_xlim(-1.12, 1.12)
ax.set_ylim(-1.12, 1.12)
ax.axis("off")
save(fig, "03_network")

# 4 TF-IDF
tf = read("data_processed/e_tfidf_threads.csv")
threads = list(dict.fromkeys(tf["討論串"]))[:6]
fig, axes = new(nrows=2, ncols=3, h=5.4)
for ax, t in zip(axes.flat, threads):
    s = tf[tf["討論串"] == t].head(6)
    ax.barh(range(len(s)), s["TFIDF"], color=[ACC] + [GRAY] * (len(s) - 1))
    ax.set_yticks(range(len(s)), s["詞"], fontsize=13)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    name = t.split("（")[0]
    ax.set_title(name[:13] + ("…" if len(name) > 13 else ""), fontsize=13, loc="left")
save(fig, "04_tfidf")

# 5 主題模型
tp = read("data_processed/e_topics_nmf.csv")
fig, ax = new()
for i, r in tp.iterrows():
    ax.barh(i, r["留言占比"] * 100, color=BLUE if i == 0 else GRAY)
    ax.text(r["留言占比"] * 100 + 0.4, i, "、".join(r["代表詞"].split("、")[:7]), va="center", fontsize=14)
ax.set_yticks(range(len(tp)), [f"主題 {v}" for v in tp["主題"]])
ax.invert_yaxis()
ax.set_xlim(0, tp["留言占比"].max() * 100 + 38)
ax.set_xlabel("占留言的比例（%）")
save(fig, "05_topics")

# 6 情緒（詞典法）與立場
se = read("data_processed/e_sentiment_by_topic.csv")
se = se[(se["詞表"] == "NTUSD＋補充詞") & se["AI 初分立場"].isin(["正面", "負面", "混合"])].reset_index(drop=True)
fig, ax = new(h=4.8)
for i, r in se.iterrows():
    n = r["留言數"]
    pos_, neg = r["分數>0"] / n * 100, r["分數<0"] / n * 100
    ax.barh(i, pos_, color=BLUE)
    ax.barh(i, -neg, color=ACC)
    ax.text(pos_ + 1, i, f"{pos_:.0f}%", va="center")
    ax.text(-neg - 1, i, f"{neg:.0f}%", va="center", ha="right")
ax.axvline(0, color=INK, lw=1)
ax.set_yticks(range(len(se)), [f"立場{v}（{n} 則）" for v, n in zip(se["AI 初分立場"], se["留言數"])])
ax.invert_yaxis()
ax.set_xlim(-60, 90)
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
ax.set_title("詞典判為負向（橘）　｜　詞典判為正向（藍）", fontsize=16)
save(fig, "06_sentiment")

# 7 原因 × 年份熱度圖
fp = [r for r in csv.DictReader(open(P("data_processed", "e_coding_firstpass.csv"), encoding="utf-8-sig")) if r["relevant_firstpass"] == "Y"]
years = sorted({r["thread_date"][:4] for r in fp})
cnt = {}
for r in fp:
    for t in r["reasons"].split("|"):
        if t:
            cnt.setdefault(t, dict.fromkeys(years, 0))[r["thread_date"][:4]] += 1
names = sorted(cnt, key=lambda t: -sum(cnt[t].values()))
short = [n.split(" ", 1)[1] if n[:1] == "R" and " " in n else n for n in names]
mat = np.array([[cnt[t][y] for y in years] for t in names])
fig, ax = new()
ax.imshow(mat, aspect="auto", cmap=LinearSegmentedColormap.from_list("o", ["#FAFAF8", "#F2C4A3", ACC]))
for i in range(mat.shape[0]):
    for j in range(mat.shape[1]):
        ax.text(j, i, mat[i, j], ha="center", va="center", fontsize=14)
ax.set_xticks(range(len(years)), years)
ax.set_yticks(range(len(names)), short)
ax.xaxis.tick_top()
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0)
save(fig, "07_reason_year")

# 8 創作者 × 主題矩陣
cm = read("面向/B_創作者想法/B_想法矩陣.csv")
cols = list(cm.columns[2:-1])
mat = cm[cols].fillna(0).astype(int).to_numpy().T
fig, ax = new(h=5.0)
cmap = LinearSegmentedColormap.from_list("b", ["#EFEFEC", BLUE])
ax.pcolormesh(mat, cmap=cmap, vmin=0, vmax=1, edgecolors="white", linewidth=2)
labels = ["臺灣缺本土平台" if "缺乏" in c else c for c in cols]
ax.set_yticks(np.arange(len(cols)) + 0.5, [f"{l}　{mat[i].sum()}／{mat.shape[1]}" for i, l in enumerate(labels)], fontsize=14)
ax.set_xticks([])
ax.invert_yaxis()
for i, l in enumerate(labels):
    if l == "臺灣缺本土平台":
        ax.add_patch(plt.Rectangle((0, i), mat.shape[1], 1, fill=False, ec=ACC, lw=3))
        ax.get_yticklabels()[i].set_color(ACC)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0)
ax.set_xlabel(f"每一欄是一位創作者（{mat.shape[1]} 位）", fontsize=14)
save(fig, "08_creators")

# 9 蒙地卡羅
mc = quiet_import("d_monte_carlo")
sam = mc.sam / 1e8
lo, med, hi = np.percentile(sam, [5, 50, 95])
fig, ax = new()
h_, e_ = np.histogram(sam, bins=90, range=(0, 25))
ctr = (e_[:-1] + e_[1:]) / 2
ax.bar(ctr, h_ / len(sam) * 100, width=e_[1] - e_[0], color=[BLUE if lo <= c <= hi else GRAY for c in ctr])
ax.axvline(med, color=ACC, lw=3)
ax.text(med + 0.3, ax.get_ylim()[1] * 0.92, f"中位數 {med:.1f} 億", color=ACC, fontsize=18)
ax.text(hi + 0.4, ax.get_ylim()[1] * 0.45, f"90% 區間\n{lo:.1f} 至 {hi:.1f} 億", fontsize=17, color=BLUE)
ax.set_xlabel("網路小說年消費 SAM（億元）")
ax.set_ylabel("抽樣比例（%）")
save(fig, "09_montecarlo")

# 10 敏感度（龍捲風圖）
base = M.res["中"][2] / 1e8
span = {}
for key, lab, v in M.sens:
    span.setdefault(key, {})[lab] = v / 1e8
nm = {"users_share": "小說平台使用者占比", "monthly": "每月消費", "calib": "自述金額校正係數", "novel_share": "網路小說占比"}
order = sorted(span, key=lambda k_: span[k_]["高"] - span[k_]["低"], reverse=True)
fig, ax = new(h=4.8)
for i, k_ in enumerate(order):
    lo_, hi_ = span[k_]["低"], span[k_]["高"]
    ax.barh(i, lo_ - base, left=base, color=GRAY)
    ax.barh(i, hi_ - base, left=base, color=ACC)
    ax.text(lo_ - 0.2, i, f"{lo_:.1f}", ha="right", va="center")
    ax.text(hi_ + 0.2, i, f"{hi_:.1f}", ha="left", va="center")
ax.axvline(base, color=INK, lw=1.5)
ax.set_yticks(range(len(order)), [nm[k_] for k_ in order])
ax.invert_yaxis()
ax.set_xlim(0, max(span[k_]["高"] for k_ in order) + 2)
ax.set_xlabel(f"只改一個參數時的市場規模（億元；中情境 {base:.1f}）")
save(fig, "10_tornado")

# 11 損益兩平線
net = 0.30 - C.PAY_FEE
mid = M.res["中"][2]
x = np.linspace(0, 0.12, 200)
fig, ax = new()
for (name, v), col in zip(C.res.items(), [ACC, BLUE, "#8A8A86"]):
    F = v["total"]
    ax.plot(x * 100, (mid * x * net - F) / 1e4, color=col, lw=3, label=f"{name}（{F/1e4:,.0f} 萬／年）")
    be = F / net / mid * 100
    ax.plot(be, 0, "o", color=col, ms=11)
    ax.annotate(f"{be:.1f}%", (be, 0), xytext=(-8, 12), textcoords="offset points", color=col, fontsize=18, ha="right")
ax.axhline(0, color=INK, lw=1)
ax.axvline(5, color=INK, ls="--", lw=1)
ax.text(5.15, ax.get_ylim()[0] * 0.85, "假設可取得 5%", fontsize=15)
ax.set_xlabel("取得中情境市場的比例（%）")
ax.set_ylabel("年淨額（萬元）")
ax.legend(frameon=False, fontsize=15)
save(fig, "11_breakeven")

# 12 EVPI 熱度圖（情境機率）
COST = round(C.res["基準"]["total"], -4)
REV = {k_: M.res[k_][2] * 0.05 * net for k_ in ("低", "中", "高")}
pay = {k_: 3 * (REV[k_] - COST) for k_ in REV}
pls, phs = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6], [0.0, 0.1, 0.2, 0.3]
ev = np.array([[sum(p_ * pay[k_] for k_, p_ in (("低", pl), ("中", 1 - pl - ph), ("高", ph))) for pl in pls] for ph in phs]) / 1e4
fig, ax = new(h=4.8)
lim = np.abs(ev).max()
ax.imshow(ev, aspect="auto", cmap=LinearSegmentedColormap.from_list("d", [ACC, "#FAFAF8", BLUE]), vmin=-lim, vmax=lim, origin="lower")
for i in range(ev.shape[0]):
    for j in range(ev.shape[1]):
        ax.text(j, i, f"{ev[i, j]:,.0f}", ha="center", va="center", fontsize=16)
ax.set_xticks(range(len(pls)), [f"{v:.0%}" for v in pls])
ax.set_yticks(range(len(phs)), [f"{v:.0%}" for v in phs])
ax.set_xlabel("低需求情境的機率")
ax.set_ylabel("高需求情境的機率")
ax.tick_params(length=0)
save(fig, "12_ev_heat")

# 13 Bass 累積曲線
t = np.linspace(0, 3, 200)
N = G.NEED["精簡"]
cum = np.array([G.bass(v) / G.bass(3) * N for v in t])
fig, ax = new()
ax.plot(t * 12, cum, color=BLUE, lw=3)
g6 = G.bass(0.5) / G.bass(3) * N
for m_, v, text in ((6, g6, f"半年門檻 {g6:,.0f} 人"), (36, N, f"3 年打平 {N:,.0f} 人")):
    ax.plot(m_, v, "o", color=ACC, ms=12)
    ax.vlines(m_, 0, v, color=ACC, ls="--", lw=1)
    ax.annotate(text, (m_, v), xytext=(10 if m_ < 20 else -10, 8 if m_ < 20 else -4), textcoords="offset points",
                color=ACC, fontsize=18, ha="left" if m_ < 20 else "right")
    if m_ < 20:
        ax.texts[-1].set_position((-6, 34))
ax.set_xlabel("上線後月數")
ax.set_ylabel("累積付費者（人）")
ax.set_xticks(range(0, 37, 6))
ax.set_ylim(0, N * 1.12)
ax.set_xlim(0, 37)
save(fig, "13_bass")

# 15 態度
fig, ax = new(h=4.8)
labs_ = ["期待或支持", "平台已有但沒人看、不夠好", "缺平台不是主因或不看好", "談營運障礙（未表態）", "其他或無法判斷（未表態）"]
vals_ = [8, 31, 19, 22, 25]
ax.barh(range(5), vals_, color=[ACC, BLUE, BLUE, GRAY, GRAY])
for i, v in enumerate(vals_):
    ax.text(v + 0.4, i, f"{v} 則" + (f"（表態者的 {v / 58:.0%}）" if i < 3 else ""), va="center", fontsize=16)
ax.set_yticks(range(5), labs_)
ax.invert_yaxis()
ax.set_xlim(0, 44)
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
save(fig, "15_stance")

# ---------------- 簡報
deg_order = [nodes[i] for i in np.argsort(deg)[::-1][:2]]
import shutil
for src, dst in (("fig3_platforms", "14_platforms"),):
    shutil.copyfile(P("report", "figures", src + ".png"), os.path.join(FIG, dst + ".png"))
SLIDES = [
    ("用過小說平台的人，付費勝算是 1.78 倍", "01_logit", "邏輯迴歸；橘色為 95% 區間不含 1。人口特徵幾乎無法辨識誰用小說平台（McFadden R² 0.008）。文策院 2025 調查，未加權。"),
    ("創作者談出版、讀者、稿酬，沒有人談缺平台", "08_creators", "公開說法的人工勾選（研究者初判）；跨來源可能是同一人。"),
    ("相關討論圍繞中國、出版社與網文", "02_words", "PTT 嚴格相關留言 340 則；右圖與其餘 56,139 則比較。已排除臺灣、小說、平台等主題詞。"),
    (f"「{deg_order[0]}」與「{deg_order[1]}」連結的詞最多", "03_network", "同一則留言內共同出現；線愈粗次數愈多，圓愈大連結詞愈多。"),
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

OUT = P("簡報", "期末上台簡報_v0.3.pptx")
if os.path.exists(OUT) and "--force" not in sys.argv:
    print("已存在，未覆蓋")
else:
    prs.save(OUT)
    print("輸出", OUT, len(prs.slides), "張")
