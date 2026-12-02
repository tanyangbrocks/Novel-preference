"""面向 E／F20：主題模型（NMF）、情緒分析（詞典法）、詞共現網絡、熵的新詞發現。
全部只用 numpy／pandas／jieba，不依賴 scikit-learn 與 networkx。
輸入：data_processed/ptt_comments.csv、e_coding_firstpass.csv（兩檔逐列對齊）。
輸出：data_processed/e_topics_nmf.csv、e_sentiment_by_topic.csv、e_cooccurrence.csv、e_newwords.csv；
      面向/E_網路討論/E_主題與情緒補充_20261201.md
性質：探索性。主題命名、情緒詞表補充與新詞要人工核對，結果不直接進報告。
"""
import collections
import csv
import math
import os
import re
import sys

import jieba
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def P(*a):
    return os.path.join(ROOT, *a)


jieba.set_dictionary(P("data_raw", "jieba", "dict.txt.big"))
jieba.load_userdict(P("reference", "custom_dict.txt"))

rows = list(csv.DictReader(open(P("data_processed", "ptt_comments.csv"), encoding="utf-8-sig")))
fp = list(csv.DictReader(open(P("data_processed", "e_coding_firstpass.csv"), encoding="utf-8-sig")))
assert len(rows) == len(fp)

JS = re.compile(r"createElement|getElementsByTagName|google-analytics|insertBefore|ga\(|var\s|function\s*\(|window.*document|cookieDomain")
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
stop -= KEEP
stop |= {"推", "噓", "→", "ptt", "PTT", "版上", "版友", "原po", "原PO", "網址", "連結", "word", "一個", "什麼", "這個", "那個", "還是", "覺得", "可以", "就是", "因為", "所以", "如果", "有人", "現在", "真的", "其實", "知道", "感覺", "看到", "出來", "起來", "已經", "目前", "之前", "之後", "我們", "他們", "她們", "你們", "大家", "自己", "只能", "方式", "有些", "不少", "很多", "一些", "一定", "需要", "能夠", "進行", "成為", "為了", "還有", "或是", "以及", "並且", "而且"}
topic_words = {l.strip() for l in open(P("reference", "topic_words.txt"), encoding="utf-8") if l.strip()}


def seg(t):
    return [w for w in jieba.lcut(t) if w.strip() and w not in stop and not re.fullmatch(r"[\W\d_a-zA-Z]", w) and not re.fullmatch(r"[\W\d_]+", w)]


texts = [clean(r["text"]) for r in rows]
toks = [seg(t) for t in texts]
is_rel = np.array([f["relevant_firstpass"] == "Y" for f in fp])
on_topic = np.array([f["on_topic_thread"] == "Y" for f in fp])
print("留言", len(rows), "嚴格相關", int(is_rel.sum()), "主題討論串內", int(on_topic.sum()))

out = []

# ============ 一、NMF 主題模型 ============
# 文件＝主題討論串內、斷詞後至少 6 個二字以上詞的留言；特徵＝文件頻率 ≥ 8 的詞，排除主題詞。
FIG = KEEP | topic_words
docs_idx = [i for i in range(len(rows)) if on_topic[i] and sum(1 for w in toks[i] if len(w) >= 2) >= 6]
df = collections.Counter(w for i in docs_idx for w in set(toks[i]) if len(w) >= 2 and w not in FIG)
vocab = [w for w, c in df.items() if c >= 8]
vi = {w: j for j, w in enumerate(vocab)}
N, V = len(docs_idx), len(vocab)
print("NMF 文件", N, "詞", V)
X = np.zeros((N, V), dtype=np.float32)
for r, i in enumerate(docs_idx):
    for w in toks[i]:
        if w in vi:
            X[r, vi[w]] += 1
idf = np.log((1 + N) / (1 + (X > 0).sum(0))) + 1
X = X * idf
X /= (np.linalg.norm(X, axis=1, keepdims=True) + 1e-9)


def nmf(X, k, iters=250, seed=0):
    rng = np.random.default_rng(seed)
    W = rng.random((X.shape[0], k), dtype=np.float32) + 0.01
    H = rng.random((k, X.shape[1]), dtype=np.float32) + 0.01
    for _ in range(iters):
        H *= (W.T @ X) / (W.T @ W @ H + 1e-9)
        W *= (X @ H.T) / (W @ H @ H.T + 1e-9)
    err = float(np.linalg.norm(X - W @ H))
    return W, H, err


best = {}
for k in (4, 6, 8, 10):
    W, H, err = nmf(X, k)
    best[k] = (W, H, err)
    print("k", k, "重建誤差", round(err, 2))
K = 8
W, H, _ = best[K]
assign = W.argmax(1)
topic_rows = []
for t in range(K):
    top = [vocab[j] for j in H[t].argsort()[::-1][:12]]
    share = float((assign == t).mean())
    n_rel_t = int(sum(1 for r, i in enumerate(docs_idx) if assign[r] == t and is_rel[i]))
    ex = [texts[docs_idx[r]][:50].replace("\n", " ") for r in np.where(assign == t)[0][:3]]
    topic_rows.append({"主題": t + 1, "代表詞": "、".join(top), "留言占比": round(share, 3), "其中嚴格相關": n_rel_t, "範例": " ／ ".join(ex)})
pd.DataFrame(topic_rows).to_csv(P("data_processed", "e_topics_nmf.csv"), index=False, encoding="utf-8-sig")

# ============ 二、情緒分析（詞典法） ============
def read_lex(p):
    return {l.strip() for l in open(p, encoding="utf-8") if l.strip() and l.strip() != "word"}


POS = read_lex(P("reference", "ntu-pos-mac.txt"))
NEG = read_lex(P("reference", "ntu-neg-mac.txt"))
# 補充詞（研究者依讀過的討論挑選，未逐一驗證）
POS_X = {"好看", "喜歡", "精彩", "推薦", "有趣", "期待", "支持", "進步", "成長", "賺錢", "穩定", "專業", "完善"}
NEG_X = {"爛", "難看", "無聊", "貴", "斷更", "棄坑", "盜版", "盜文", "抄襲", "失望", "倒閉", "沒落", "衰退", "賠錢", "低稿酬", "壓榨", "騙", "詐騙", "痛苦", "悲觀", "困難", "不賺錢", "沒人看"}
NEGATE = {"不", "沒", "沒有", "無", "非", "別", "未", "不是", "不會", "不能", "不要", "不用"}


def score(ts, extra=True):
    pos = POS | (POS_X if extra else set())
    neg = NEG | (NEG_X if extra else set())
    s = 0
    for j, w in enumerate(ts):
        v = (w in pos) - (w in neg)
        if v and j > 0 and ts[j - 1] in NEGATE:
            v = -v
        s += v
    return s


sc_base = np.array([score(ts, False) for ts in toks])
sc_ext = np.array([score(ts, True) for ts in toks])
print("情緒：有任何命中（基礎）", int((sc_base != 0).sum()), "（補充後）", int((sc_ext != 0).sum()))

# 與 AI 初分立場比較（立場是「對臺灣平台／作品的態度」，與情緒極性不是同一個構念，預期只有部分一致）
cmp_rows = []
lab = [f["stance_tw"] for f in fp]
for name, sc in (("NTUSD 基礎", sc_base), ("NTUSD＋補充詞", sc_ext)):
    for st in ("正面", "負面", "混合", "中性", "未標"):
        idx = [i for i in range(len(rows)) if is_rel[i] and lab[i] == st]
        if not idx:
            continue
        s = sc[idx]
        cmp_rows.append({"詞表": name, "AI 初分立場": st, "留言數": len(idx), "有命中比例": round(float((s != 0).mean()), 3),
                         "平均分數": round(float(s.mean()), 3), "分數>0": int((s > 0).sum()), "分數<0": int((s < 0).sum())})
pd.DataFrame(cmp_rows).to_csv(P("data_processed", "e_sentiment_by_topic.csv"), index=False, encoding="utf-8-sig")
# 一致率：只看 AI 標正面或負面、且詞典有命中的
agree = {}
for name, sc in (("NTUSD 基礎", sc_base), ("NTUSD＋補充詞", sc_ext)):
    idx = [i for i in range(len(rows)) if is_rel[i] and lab[i] in ("正面", "負面") and sc[i] != 0]
    ok = sum(1 for i in idx if (sc[i] > 0) == (lab[i] == "正面"))
    agree[name] = (ok, len(idx))

# 各 NMF 主題的平均情緒
nm_rows = []
for t in range(K):
    ids = [docs_idx[r] for r in np.where(assign == t)[0]]
    s = sc_ext[ids]
    nm_rows.append((t + 1, len(ids), float((s < 0).mean()), float((s > 0).mean())))

# ============ 三、詞共現網絡（嚴格相關留言內，同一則留言共同出現） ============
rel_docs = [sorted({w for w in toks[i] if len(w) >= 2 and w not in FIG}) for i in range(len(rows)) if is_rel[i]]
dfw = collections.Counter(w for d in rel_docs for w in d)
cand = {w for w, c in dfw.items() if c >= 6}
pair = collections.Counter()
for d in rel_docs:
    d = [w for w in d if w in cand]
    for a in range(len(d)):
        for b in range(a + 1, len(d)):
            pair[(d[a], d[b])] += 1
NR = len(rel_docs)
co = []
for (a, b), c in pair.items():
    if c < 4:
        continue
    pmi = math.log2(c * NR / (dfw[a] * dfw[b]))
    co.append({"詞1": a, "詞2": b, "共現留言數": c, "PMI": round(pmi, 2), "Jaccard": round(c / (dfw[a] + dfw[b] - c), 3)})
co = sorted(co, key=lambda r: (-r["共現留言數"], -r["PMI"]))
pd.DataFrame(co).to_csv(P("data_processed", "e_cooccurrence.csv"), index=False, encoding="utf-8-sig")

# 詞的連結度（與多少個其他高頻詞共現）
deg = collections.Counter()
for r in co:
    deg[r["詞1"]] += 1
    deg[r["詞2"]] += 1

# ============ 四、熵的新詞發現（字元 n-gram：凝固度＋左右鄰字熵） ============
# 語料：嚴格相關留言與主題討論串留言；jieba 詞典沒有的 2–4 字組。
corp = [texts[i] for i in range(len(rows)) if on_topic[i] or is_rel[i]]
cn = re.compile(r"[一-鿿]+")
chunks = [m for t in corp for m in cn.findall(t)]
uni = collections.Counter()
ng = {2: collections.Counter(), 3: collections.Counter(), 4: collections.Counter()}
left = collections.defaultdict(collections.Counter)
right = collections.defaultdict(collections.Counter)
for s in chunks:
    for ch in s:
        uni[ch] += 1
    for n in (2, 3, 4):
        for j in range(len(s) - n + 1):
            g = s[j:j + n]
            ng[n][g] += 1
            left[g][s[j - 1] if j > 0 else "^"] += 1
            right[g][s[j + n] if j + n < len(s) else "$"] += 1
TOT = sum(uni.values())


def ent(c):
    tot = sum(c.values())
    return -sum(v / tot * math.log2(v / tot) for v in c.values())


known = set(jieba.dt.FREQ.keys())
nw = []
for n in (2, 3, 4):
    for g, c in ng[n].items():
        if c < 8 or g in known:
            continue
        # 凝固度：取所有二分切法中，聯合機率相對於獨立乘積最小的 PMI
        p = c / TOT
        pm = min(math.log2(p / ((ng[a][g[:a]] if a in ng else uni[g[:a]]) / TOT * (ng[n - a][g[a:]] if (n - a) in ng else uni[g[a:]]) / TOT))
                 if ((ng[a][g[:a]] if a in ng else uni[g[:a]]) and (ng[n - a][g[a:]] if (n - a) in ng else uni[g[a:]])) else 0 for a in range(1, n))
        e = min(ent(left[g]), ent(right[g]))
        if pm >= 6 and e >= 1.0:
            nw.append({"詞組": g, "字數": n, "次數": c, "凝固度PMI": round(pm, 2), "左右熵最小值": round(e, 2)})
nw = sorted(nw, key=lambda r: -(r["次數"]))
# 去掉被更長候選完全包含且次數相近的片段
keep = []
for r in nw:
    if any(r["詞組"] != o["詞組"] and r["詞組"] in o["詞組"] and o["次數"] >= 0.8 * r["次數"] for o in nw):
        continue
    keep.append(r)
pd.DataFrame(keep).to_csv(P("data_processed", "e_newwords.csv"), index=False, encoding="utf-8-sig")
print("新詞候選", len(keep))

# ============ 輸出 md ============
tt = "\n".join(f"| {r['主題']} | {r['代表詞']} | {r['留言占比']:.1%} | {r['其中嚴格相關']} | {r['範例']} |" for r in topic_rows)
nm = "\n".join(f"| {t} | {n} | {neg:.1%} | {pos:.1%} |" for t, n, neg, pos in nm_rows)
cp = "\n".join(f"| {r['方向']}" if False else f"| {r['詞表']} | {r['AI 初分立場']} | {r['留言數']} | {r['有命中比例']:.0%} | {r['平均分數']} | {r['分數>0']} | {r['分數<0']} |" for r in cmp_rows)
cc = "\n".join(f"| {r['詞1']}－{r['詞2']} | {r['共現留言數']} | {r['PMI']} | {r['Jaccard']} |" for r in co[:25])
dg = "、".join(f"{w}（{d}）" for w, d in deg.most_common(15))
nwt = "\n".join(f"| {r['詞組']} | {r['次數']} | {r['凝固度PMI']} | {r['左右熵最小值']} |" for r in keep[:40])
md = f"""# E　主題模型、情緒、共現與新詞（探索，2026-12-01）

F20 的第一輪結果。全部是探索性，主題命名、補充詞表與新詞要你核對；沒有放進報告。

## 一、NMF 主題模型（K={K}）
文件為主題討論串內、斷詞後至少 6 個二字以上詞的留言，共 {N:,} 則；特徵為文件頻率 ≥ 8 的 {V:,} 個詞（排除臺灣、小說、作者等主題詞），TF-IDF 後以 numpy 做 NMF（250 次更新）。K 試過 4、6、8、10，重建誤差：{"、".join(f"K={k} {v[2]:.1f}" for k, v in best.items())}。誤差隨 K 下降是必然的，不能單用來選 K，K=8 是為了讓每個主題還能讀得出意思。

| 主題 | 代表詞（前 12） | 占比 | 其中嚴格相關 | 範例（前 50 字） |
|---|---|---|---|---|
{tt}

**主題命名待你核對。** 我沒有替每個主題下標題，因為代表詞需要對照原留言才能確定是哪一種討論。

各主題的情緒（NTUSD＋補充詞，含否定翻轉）：

| 主題 | 留言數 | 負向比例 | 正向比例 |
|---|---|---|---|
{nm}

## 二、情緒分析（詞典法）
詞表：NTUSD 正 {len(POS):,}、負 {len(NEG):,} 詞（課程資料），另補 {len(POS_X)} 個正向詞與 {len(NEG_X)} 個負向詞（斷更、棄坑、盜文、沒落、賠錢等，依讀過的討論挑，未逐一驗證）；前一詞是否定詞就翻轉。全部 {len(rows):,} 則留言中，基礎詞表有命中 {int((sc_base != 0).sum()):,} 則，補充後 {int((sc_ext != 0).sum()):,} 則。

與 AI 初分立場（對臺灣平台／作品的態度）比較，只看嚴格相關留言：

| 詞表 | AI 初分立場 | 留言數 | 有命中比例 | 平均分數 | 分數>0 | 分數<0 |
|---|---|---|---|---|---|---|
{cp}

AI 標為正面或負面、且詞典有命中的留言中，極性方向相同的比例：基礎 {agree['NTUSD 基礎'][0]}／{agree['NTUSD 基礎'][1]}，補充後 {agree['NTUSD＋補充詞'][0]}／{agree['NTUSD＋補充詞'][1]}。立場與情緒極性不是同一件事（批評臺灣平台的人可以用正面語氣，期待的人也可能用負面詞），所以一致率低是預期的，這個數字不能拿來驗證 AI 初分。

## 三、詞共現網絡
範圍：嚴格相關留言 {NR} 則，同一則留言內同時出現（排除主題詞，詞需出現在至少 6 則）。共現次數最多的詞組：

| 詞組 | 共現留言數 | PMI | Jaccard |
|---|---|---|---|
{cc}

連結詞數最多的詞（括號內為與其共現的詞數）：{dg}。完整表在 data_processed/e_cooccurrence.csv。

## 四、新詞發現（凝固度與左右熵）
範圍：主題討論串與嚴格相關留言內的中文字串，2 至 4 字、出現 ≥ 8 次、jieba 詞典沒有、凝固度 PMI ≥ 6、左右鄰字熵最小值 ≥ 1.0，並去掉被次數相近的更長詞組包含的片段。共 {len(keep)} 組，前 40 組：

| 詞組 | 次數 | 凝固度 PMI | 左右熵最小值 |
|---|---|---|---|
{nwt}

清單裡有「因為」「認為」「裡面」「觀眾」這類一般常用詞，代表目前使用的 jieba 繁體詞典沒收這些詞（所以斷詞時會被切開），不是真正的新詞。要你判斷哪些該補進自訂詞典（人名、作品名、平台名、網路用語如墨書、咖波、噩盡島、小粉紅），哪些只是常見片段或詞典缺漏。

## 限制
- 主題數 K 與 NMF 初始值都會影響結果，沒有做穩定性檢查。
- 情緒詞表是通用詞表加我補的詞，對小說圈用語涵蓋不足，且 PTT 反諷多。
- 新詞門檻（8 次、PMI 6、熵 1.0）是我設的，沒有調校。
"""
open(P("面向", "E_網路討論", "E_主題與情緒補充_20261201.md"), "w", encoding="utf-8").write(md)
print(md[:6000])
