"""面向 E：jieba 斷詞試跑（規劃書 7.2、11.1）。
輸入 data_processed/e_coding_firstpass.csv 與 ptt_comments.csv（嚴格相關的留言）；去除引述行後斷詞。
停用詞：reference/stop_words.txt，先移除否定與轉折詞（不、沒有、沒、但、但是、不是…）再加入語料雜訊詞。
輸出 data_processed/e_tokens_sample.csv（30 句抽樣）與 面向/E_網路討論/E_斷詞試跑結果.md。
"""
import csv, os, re, random, collections
import jieba
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = {(r["article_id"], r["kind"], r["text"][:30]): r for r in csv.DictReader(open(os.path.join(ROOT, "data_processed", "ptt_comments.csv"), encoding="utf-8-sig"))}
fp = [r for r in csv.DictReader(open(os.path.join(ROOT, "data_processed", "e_coding_firstpass.csv"), encoding="utf-8-sig")) if r["relevant_firstpass"] == "Y"]
full = list(csv.DictReader(open(os.path.join(ROOT, "data_processed", "ptt_comments.csv"), encoding="utf-8-sig")))
# 以 article_id＋speaker 對回原文（firstpass 沒存 text）
idx = {}
for r in full: idx.setdefault((r["article_id"], r["speaker"], r["kind"]), []).append(r["text"])
texts = []
for r in fp:
    for t in idx.get((r["article_id"], r["speaker"], r["kind"]), [])[:1]:
        lines = [l for l in t.split("\n") if not l.lstrip().startswith((":", "※", "> "))]
        c = re.sub(r"https?://\S+", " ", " ".join(lines)).strip()
        if c: texts.append(c)
DICT = ["原創星球", "鏡文學", "POPO", "CxC", "角角者", "網路小說", "網文", "網小", "輕小說", "台輕", "台版", "起點", "小說頻道", "租書店", "出租店",
        "不是", "不會", "不能", "不要", "不過", "不用", "但是", "只是", "斗內", "打賞", "付費", "斷更", "完結", "日更", "異世界", "修仙", "言情", "出版社", "版稅", "稿費", "盜版", "文字獄", "十八禁", "磁吸"]
for w in DICT: jieba.add_word(w, 100000); jieba.suggest_freq(w, True)
stop = {l.strip() for l in open(os.path.join(ROOT, "reference", "stop_words.txt"), encoding="utf-8") if l.strip()}
KEEP = {"不", "沒有", "沒", "但", "但是", "不是", "不能", "不會", "無", "非", "別", "未", "否", "卻", "然而", "可是", "只是", "不過", "除非", "雖然", "可能", "不要", "不用", "不可"}
removed = sorted(stop & KEEP); stop -= KEEP
stop |= {"推", "噓", "→", "ptt", "版上", "版友", "原po", "原PO", "網址", "連結"}
def seg(t): return [w for w in jieba.lcut(t) if w.strip() and w not in stop and not re.fullmatch(r"[\W\d_a-zA-Z]{1}", w)]
toks = [seg(t) for t in texts]
cnt = collections.Counter(w for ts in toks for w in ts if len(w) >= 2)
random.seed(20261130)
samp = random.sample(range(len(texts)), min(30, len(texts)))
with open(os.path.join(ROOT, "data_processed", "e_tokens_sample.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["index", "原句（前80字）", "斷詞結果", "人工檢查（空白待填）"])
    for i in samp: w.writerow([i, texts[i][:80].replace("\n", " "), " / ".join(toks[i][:40]), ""])
neg = collections.Counter(w for ts in toks for w in ts if w in KEEP)
md = f"""# E　斷詞試跑結果（2026-11-30）

- 語料：嚴格相關留言 {len(texts)} 則（AI 初分 Y，已去除引述行與網址）。工具：jieba {jieba.__version__}，預設詞典＋自訂詞 {len(DICT)} 個（平台名、網文用語、金流與出版詞）。
- 停用詞：`reference/stop_words.txt` 先移除 {len(removed)} 個否定與轉折詞（{'、'.join(removed)}）再用，另加 PTT 雜訊詞。保留的否定／轉折詞出現次數：{', '.join(f'{k} {v}' for k, v in neg.most_common(8))}。
- 前 30 個詞頻（二字以上）：{'、'.join(f'{w} {c}' for w, c in cnt.most_common(30))}
- 抽樣 30 句存於 `data_processed/e_tokens_sample.csv`（不進 git），**「人工檢查」欄待研究者填**；本次只做可行性與詞頻，沒有做人工準確率判定。
- 已知限制：jieba 預設詞典偏簡體與大陸用語，繁體臺灣用語（例如「臺版」「斷尾書」）靠自訂詞補；尚未下載繁體詞典（dict.txt.big，需使用者同意下載）；詞頻含引述以外的重複轉貼。
"""
open(os.path.join(ROOT, "面向", "E_網路討論", "E_斷詞試跑結果.md"), "w", encoding="utf-8").write(md)
print(len(texts), cnt.most_common(30), neg)
