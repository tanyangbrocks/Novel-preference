"""面向 E：中文斷詞、詞頻、關鍵詞比較與主題指標（規劃書 7.2、8.2、8.6）。取代舊的 e_segment.py（只涵蓋一半語料）。
輸入：data_processed/ptt_comments.csv 與 e_coding_firstpass.csv（兩檔逐列對齊，已驗證 56,479 列）。
詞典：data_raw/jieba/dict.txt.big（繁體詞典，不進 git）＋ reference/custom_dict.txt（自訂詞）。
停用詞：reference/stop_words.txt 先移除否定與轉折詞；另有 PTT 雜訊詞；圖中另排除語料主題詞（reference/topic_words.txt）。
輸出：data_processed/e_wordfreq_relevant.csv、e_keyness.csv、e_indicators.csv、e_tfidf_threads.csv、e_bigram.csv、e_tokens_sample.csv；
      面向/E_網路討論/E_文字分析結果.md；report/figures/fig7_wordfreq.png、fig8_keyness.png、fig5_trend.png
"""
import collections
import csv
import math
import os
import re
import random
import re
import sys

import jieba
import pandas as pd
from plotnine import (aes, coord_flip, element_blank, element_text, facet_wrap, geom_col, geom_text, geom_tile, ggplot, labs, scale_fill_gradient, scale_y_continuous, theme)

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from fig_style import MAIN, theme_report  # noqa: E402


def P(*a):
    return os.path.join(ROOT, *a)


jieba.set_dictionary(P("data_raw", "jieba", "dict.txt.big"))
jieba.load_userdict(P("reference", "custom_dict.txt"))

rows = list(csv.DictReader(open(P("data_processed", "ptt_comments.csv"), encoding="utf-8-sig")))
fp = list(csv.DictReader(open(P("data_processed", "e_coding_firstpass.csv"), encoding="utf-8-sig")))
assert len(rows) == len(fp) and all(a["article_id"] == b["article_id"] and a["speaker"] == b["speaker"] and a["kind"] == b["kind"] for a, b in zip(rows, fp))

JS = re.compile(r"createElement|getElementsByTagName|google-analytics|insertBefore|ga\(|var\s|function\s*\(|window.*document|cookieDomain")
QUOTE = ("：", ":", "※", ">", "-- ", "--\n", "Sent from", "From:", "發信")


def clean(t):
    lines = [l for l in t.split("\n") if not l.lstrip().startswith(QUOTE) and not l.strip().startswith("--")]
    lines = [l for l in lines if not JS.search(l)]
    t = " ".join(lines)
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"\[圖\]|\[img\]|<[^>]+>", " ", t)
    return t.strip()


KEEP = {"不", "沒有", "沒", "但", "但是", "不是", "不能", "不會", "無", "非", "別", "未", "否", "卻", "然而", "可是", "只是", "不過", "除非", "雖然", "可能", "不要", "不用"}
stop = {l.strip() for l in open(P("reference", "stop_words.txt"), encoding="utf-8") if l.strip()}
removed = sorted(stop & KEEP)
stop -= KEEP
stop |= {"推", "噓", "→", "ptt", "PTT", "版上", "版友", "原po", "原PO", "網址", "連結", "word", "一個", "什麼", "這個", "那個", "還是", "覺得", "可以", "就是", "因為", "所以", "如果", "有人", "現在", "真的", "其實", "知道", "感覺", "看到", "出來", "起來", "已經", "目前", "之前", "之後", "我們", "他們", "她們", "你們", "大家", "自己", "只能", "方式", "有些", "不少", "很多", "一些", "一定", "需要", "能夠", "進行", "成為", "為了", "還有", "或是", "以及", "並且", "而且"}
topic_words = {l.strip() for l in open(P("reference", "topic_words.txt"), encoding="utf-8") if l.strip()}


def seg(t):
    return [w for w in jieba.lcut(t) if w.strip() and w not in stop and not re.fullmatch(r"[\W\d_a-zA-Z]", w) and not re.fullmatch(r"[\W\d_]+", w)]


toks = []
for r in rows:
    toks.append(seg(clean(r["text"])))
is_rel = [f["relevant_firstpass"] == "Y" for f in fp]
cnt_rel = collections.Counter(w for ts, k in zip(toks, is_rel) if k for w in ts if len(w) >= 2)
cnt_oth = collections.Counter(w for ts, k in zip(toks, is_rel) if not k for w in ts if len(w) >= 2)
n_rel, n_oth = sum(cnt_rel.values()), sum(cnt_oth.values())

# ---------------- 詞頻
FIGSTOP = KEEP | topic_words
freq = [(w, c) for w, c in cnt_rel.most_common() if w not in FIGSTOP]
pd.DataFrame(cnt_rel.most_common(300), columns=["詞", "次數"]).to_csv(P("data_processed", "e_wordfreq_relevant.csv"), index=False, encoding="utf-8-sig")

# ---------------- 關鍵詞比較（Dunning G²；相關留言相對於其餘留言）
thr_of = collections.defaultdict(set)
for ts, k, f in zip(toks, is_rel, fp):
    if k:
        for w in set(ts):
            thr_of[w].add(f["thread_key"])
keys = []
for w, a in cnt_rel.items():
    if a < 6 or w in FIGSTOP or len(thr_of[w]) < 3:  # 至少出現在 3 個不同討論串，避免單一討論串的人名與專有名詞
        continue
    b = cnt_oth.get(w, 0)
    e1 = (a + b) * n_rel / (n_rel + n_oth)
    e2 = (a + b) * n_oth / (n_rel + n_oth)
    g2 = 2 * (a * math.log(a / e1) + (b * math.log(b / e2) if b else 0))
    over = (a / n_rel) > (b / n_oth) if b else True
    lr = math.log2((a / n_rel) / ((b + 0.5) / n_oth))
    keys.append({"詞": w, "相關次數": a, "其餘次數": b, "G2": round(g2, 1), "log2比": round(lr, 2), "方向": "相關較多" if over else "相關較少"})
keys = sorted([k for k in keys if k["方向"] == "相關較多"], key=lambda k: -k["G2"])
pd.DataFrame(keys).to_csv(P("data_processed", "e_keyness.csv"), index=False, encoding="utf-8-sig")

# ---------------- 主題指標（規劃書 8.6）
R = [f for f, k in zip(fp, is_rel) if k]
NT = len(R)
threads = {f["thread_key"] for f in R}
ind = []
for field, label in (("topics", "主題"), ("reasons", "原因類別")):
    names = collections.Counter(t for f in R for t in f[field].split("|") if t)
    for name, n in names.most_common():
        if name == "臺灣作者作品":
            continue
        sub = [f for f in R if name in f[field].split("|")]
        neg = sum(1 for f in sub if f["stance_tw"] == "負面")
        pos = sum(1 for f in sub if f["stance_tw"] == "正面")
        mix = sum(1 for f in sub if f["stance_tw"] == "混合")
        det = neg + pos + mix
        th = len({f["thread_key"] for f in sub})
        ind.append({"類型": label, "名稱": name, "留言數": n, "提及率": round(n / NT, 3), "討論串數": th, "討論串提及率": round(th / len(threads), 3),
                    "立場可判定": det, "負面": neg, "正面": pos, "混合": mix, "負評比例": round(neg / det, 3) if det else ""})
pd.DataFrame(ind).to_csv(P("data_processed", "e_indicators.csv"), index=False, encoding="utf-8-sig")

# ---------------- 年份
yr = collections.Counter(f["thread_date"][:4] for f in R)
yth = collections.defaultdict(set)
for f in R:
    yth[f["thread_date"][:4]].add(f["thread_key"])
years = sorted(yr)

# ---------------- 斷詞抽樣（供人工檢查）
random.seed(20261130)
rel_idx = [i for i, k in enumerate(is_rel) if k and toks[i]]
samp = random.sample(rel_idx, 30)
with open(P("data_processed", "e_tokens_sample.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["列號", "原句（前80字）", "斷詞結果", "人工檢查（空白待填）"])
    for i in samp:
        w.writerow([i, clean(rows[i]["text"])[:80].replace("\n", " "), " / ".join(toks[i][:40]), ""])

# ---------------- 圖
top = freq[:20]
d6 = pd.DataFrame(top, columns=["詞", "次數"])
d6["詞"] = pd.Categorical(d6["詞"], categories=list(d6["詞"])[::-1], ordered=True)
p6 = (ggplot(d6, aes("詞", "次數")) + geom_col(fill=MAIN, width=0.7) + geom_text(aes(label="次數"), ha="left", nudge_y=1.2, size=8.5)
      + coord_flip() + scale_y_continuous(expand=(0, 0, 0.12, 0))
      + labs(title="相關留言的高頻詞（前 20）", x="", y="出現次數",
             caption=f"範圍：PTT 嚴格相關留言 {NT} 則（AI 初分），去除引述後以 jieba 斷詞，只計二字以上詞。" + chr(10) + "已排除停用詞與語料主題詞（台灣、小說、作者、作品、平台、讀者等）。")
      + theme_report((8.5, 6.6)) + theme(plot_caption=element_text(size=8, ha="left", linespacing=1.6, margin={"t": 10})))
p6.save(P("report", "figures", "fig7_wordfreq.png"), dpi=160, verbose=False)

k15 = keys[:15]
d7 = pd.DataFrame(k15)
d7["詞"] = pd.Categorical(d7["詞"], categories=list(d7["詞"])[::-1], ordered=True)
d7["標"] = d7["相關次數"].astype(str) + "／" + d7["其餘次數"].astype(str)
p7 = (ggplot(d7, aes("詞", "G2")) + geom_col(fill=MAIN, width=0.7) + geom_text(aes(label="標"), ha="left", nudge_y=3, size=8.5)
      + coord_flip() + scale_y_continuous(expand=(0, 0, 0.18, 0))
      + labs(title="相關留言相對於其餘留言的關鍵詞（前 15）", x="", y="對數概似比（G²，愈大愈偏向相關留言）",
             caption="標籤為「相關留言次數／其餘留言次數」。比較對象是五個板的其餘留言；至少出現 6 次且分布在 3 個以上討論串才納入。" + chr(10) + "相關留言來自以出版、臺灣作者與平台為題的討論串，出版、市場等詞偏高部分反映這個選取方式。")
      + theme_report((8.5, 6.4)) + theme(plot_caption=element_text(size=8, ha="left", linespacing=1.6, margin={"t": 10})))
p7.save(P("report", "figures", "fig8_keyness.png"), dpi=160, verbose=False)

d8 = pd.DataFrame({"年": years, "留言": [yr[y] for y in years], "串": [len(yth[y]) for y in years]})
d8["標"] = d8["留言"].astype(str) + "則／" + d8["串"].astype(str) + "串"
p8a = (ggplot(d8, aes("年", "留言")) + geom_col(fill=MAIN, width=0.65) + geom_text(aes(label="標"), va="bottom", nudge_y=2, size=8.5)
       + scale_y_continuous(expand=(0, 0, 0.18, 0))
       + labs(title="PTT 相關留言的年份分布與原因類別", x="", y="相關留言數")
       + theme_report((8.5, 3.2)))
# 原因類別 × 年份（留言數）
ry = collections.Counter()
for f in R:
    for t in f["reasons"].split("|"):
        if t:
            ry[(t, f["thread_date"][:4])] += 1
rnames = [n for n, _ in collections.Counter(t for f in R for t in f["reasons"].split("|") if t).most_common()]
_clean = lambda n: re.sub(r"^R\d ", "", n)
d8b = pd.DataFrame([{"原因": _clean(n), "年": y, "則": ry.get((n, y), 0)} for n in rnames for y in years])
d8b["原因"] = pd.Categorical(d8b["原因"], categories=[_clean(n) for n in rnames[::-1]], ordered=True)
d8b["標"] = d8b["則"].astype(str)
p8b = (ggplot(d8b, aes("年", "原因", fill="則")) + geom_tile(color="white", size=0.6) + geom_text(aes(label="標"), size=8, color="#222222")
       + scale_fill_gradient(low="#F4F4F4", high=MAIN) + labs(x="討論串發文年份", y="")
       + labs(caption=f"嚴格相關 {NT} 則、{len(threads)} 串（AI 初分）；原因類別可多選。" + chr(10) + "2021 年的 121 則中有 106 則來自同一討論串（志祺七七談臺灣小說沒落），年份分布受少數大串影響。")
       + theme_report((8.5, 3.8)) + theme(legend_position="none", plot_caption=element_text(size=8, ha="left", margin={"t": 8})))
(p8a / p8b).save(P("report", "figures", "fig5_trend.png"), dpi=160, verbose=False)

# ---------------- TF-IDF（以討論串為文件，全部 PTT 討論串作為文件集）與 bigram
by_thread = collections.defaultdict(collections.Counter)
for r, ts in zip(rows, toks):
    for w in ts:
        if len(w) >= 2:
            by_thread[r["thread_key"]][w] += 1
Nd = len(by_thread)
dfreq = collections.Counter(w for c in by_thread.values() for w in c)
rel_by_thread = collections.Counter(f["thread_key"] for f in R)
top_threads = [k for k, _ in rel_by_thread.most_common(6)]
tf_rows = []
for k in top_threads:
    c = by_thread[k]
    tot = sum(c.values())
    sc = [(w, (n / tot) * math.log(Nd / dfreq[w]), n) for w, n in c.items() if n >= 3 and w not in FIGSTOP]
    sc.sort(key=lambda x: -x[1])
    title = k.split("|", 1)[1] if "|" in k else k
    title = re.sub(r"^\[[^\]]*\]\s*", "", title)[:16]
    for w, v, n in sc[:6]:
        tf_rows.append({"討論串": f"{title}（{rel_by_thread[k]} 則）", "詞": w, "TFIDF": round(v, 4), "次數": n})
dtf = pd.DataFrame(tf_rows)
pd.DataFrame(tf_rows).to_csv(P("data_processed", "e_tfidf_threads.csv"), index=False, encoding="utf-8-sig")
order = []
for t in dict.fromkeys(dtf["討論串"]):
    sub_ = dtf[dtf["討論串"] == t].sort_values("TFIDF")
    order += [f"{t}|{w}" for w in sub_["詞"]]
dtf["鍵"] = dtf["討論串"] + "|" + dtf["詞"]
dtf["鍵"] = pd.Categorical(dtf["鍵"], categories=order, ordered=True)
dtf["討論串"] = pd.Categorical(dtf["討論串"], categories=list(dict.fromkeys(dtf["討論串"])), ordered=True)
p9 = (ggplot(dtf, aes("鍵", "TFIDF")) + geom_col(fill=MAIN, width=0.7) + geom_text(aes(label="詞"), ha="left", nudge_y=0.0004, size=8.5)
      + coord_flip() + facet_wrap("~討論串", scales="free", ncol=2) + scale_y_continuous(expand=(0, 0, 0.35, 0))
      + labs(title="相關留言最多的 6 個討論串的特有詞（TF-IDF）", x="", y="TF-IDF",
             caption=f"文件單位是討論串（全部 {Nd} 串），詞頻除以該串總詞數，IDF 為 ln(討論串總數／含該詞的討論串數)。每串列前 6 個詞（至少出現 3 次）。" + chr(10) + "括號為該串的嚴格相關留言數。")
      + theme_report((10, 7)) + theme(axis_text_y=element_blank(), plot_caption=element_text(size=8, ha="left", linespacing=1.6, margin={"t": 10})))
p9.save(P("report", "figures", "fig9_tfidf.png"), dpi=160, verbose=False)

# bigram 與 PMI（相關留言；相鄰二字以上詞）
uni = collections.Counter()
big = collections.Counter()
big_thr = collections.defaultdict(set)
for ts, k, f in zip(toks, is_rel, fp):
    if not k:
        continue
    seq = [w for w in ts if len(w) >= 2]
    uni.update(seq)
    big.update(zip(seq, seq[1:]))
    for pr in zip(seq, seq[1:]):
        big_thr[pr].add(f["thread_key"])
Nu = sum(uni.values())
Nb = sum(big.values())
bg = []
for (a_, b_), n in big.items():
    if n < 4 or len(big_thr[(a_, b_)]) < 3 or (a_ in topic_words and b_ in topic_words) or a_ in KEEP or b_ in KEEP or {a_, b_} & {"台灣", "臺灣"}:
        continue
    pmi = math.log2((n / Nb) / ((uni[a_] / Nu) * (uni[b_] / Nu)))
    bg.append({"詞組": a_ + " " + b_, "次數": n, "PMI": round(pmi, 2)})
bg.sort(key=lambda x: (-x["次數"], -x["PMI"]))
pd.DataFrame(bg).to_csv(P("data_processed", "e_bigram.csv"), index=False, encoding="utf-8-sig")
d10 = pd.DataFrame(bg[:15])
d10["詞組"] = pd.Categorical(d10["詞組"], categories=list(d10["詞組"])[::-1], ordered=True)
d10["標"] = d10["次數"].astype(str) + "（PMI " + d10["PMI"].astype(str) + "）"
p10 = (ggplot(d10, aes("詞組", "次數")) + geom_col(fill=MAIN, width=0.7) + geom_text(aes(label="標"), ha="left", nudge_y=0.15, size=8.5)
       + coord_flip() + scale_y_continuous(expand=(0, 0, 0.3, 0))
       + labs(title="相關留言的高頻詞組（相鄰二詞）", x="", y="出現次數",
              caption="範圍：嚴格相關留言，去除引述與停用詞後相鄰的二字以上詞，至少出現 4 次且分布在 3 個以上討論串；" + chr(10) + "排除含「台灣」（語料的選取條件）與兩詞皆為主題詞者。" + chr(10) + "PMI（點互資訊）愈大，表示兩詞比各自獨立出現時更常一起出現。")
       + theme_report((8.5, 6.4)) + theme(plot_caption=element_text(size=8, ha="left", linespacing=1.6, margin={"t": 10})))
p10.save(P("report", "figures", "fig10_bigram.png"), dpi=160, verbose=False)

# ---------------- 摘要檔
topn = "、".join(f"{w} {c}" for w, c in freq[:30])
keyn = "、".join(f"{k['詞']}（{k['相關次數']}／{k['其餘次數']}）" for k in keys[:20])
tab = "\n".join(f"| {r['類型']} | {r['名稱']} | {r['留言數']} | {r['提及率']:.1%} | {r['討論串數']} | {r['討論串提及率']:.1%} | {r['立場可判定']} | {r['負評比例'] if r['負評比例'] == '' else format(r['負評比例'], '.0%')} |" for r in ind)
md = f"""# E　文字分析結果（2026-11-30）

語料：PTT 全部 {len(rows):,} 則留言；嚴格相關（AI 初分 Y）{NT} 則、{len(threads)} 串。已去除引述行與網址。工具：jieba {jieba.__version__}，繁體詞典 dict.txt.big＋自訂詞典 reference/custom_dict.txt；停用詞先移除 {len(removed)} 個否定與轉折詞。

## 高頻詞（相關留言，已排除停用詞與主題詞，前 30）
{topn}

## 關鍵詞（相關留言相對於其餘留言，括號為相關次數／其餘次數，前 20）
{keyn}

## 主題指標（規劃書 8.6）
提及率＝提及該項的留言數／{NT}；討論串提及率＝提及該項的討論串數／{len(threads)}；負評比例＝負面留言數／立場可判定（負面、正面、混合）留言數。立場來自關鍵字規則的粗分類，多數留言未標立場，所以可判定數很小，負評比例僅供參考。

| 類型 | 名稱 | 留言數 | 提及率 | 討論串數 | 討論串提及率 | 立場可判定 | 負評比例 |
|---|---|---|---|---|---|---|---|
{tab}

## 年份
{'、'.join(f'{y} 年 {yr[y]} 則／{len(yth[y])} 串' for y in years)}

## 各串特有詞（TF-IDF，嚴格相關留言最多的 6 串，前 6 詞）
{'；'.join(r['討論串'] + '：' + '、'.join(dtf[dtf['討論串'] == r['討論串']]['詞']) for r in dtf.drop_duplicates('討論串').to_dict('records'))}

## 高頻詞組（相鄰二詞，前 15，括號為 PMI）
{'、'.join(f"{b['詞組']} {b['次數']}（{b['PMI']}）" for b in bg[:15])}

## 限制
- 全部為 AI 初分，未經研究者核對；單一大討論串占 31%。
- 斷詞抽樣 30 句存於 data_processed/e_tokens_sample.csv（不進 git），人工檢查欄待填。
- 詞頻、關鍵詞只描述用詞，不是因果或需求強度；文字雲不作為證據。
"""
open(P("面向", "E_網路討論", "E_文字分析結果.md"), "w", encoding="utf-8").write(md)
print("相關詞數", n_rel, "其餘", n_oth)
print("高頻", freq[:40])
print("關鍵", [(k["詞"], k["相關次數"], k["其餘次數"]) for k in keys[:25]])
print("年份", {y: yr[y] for y in years})
