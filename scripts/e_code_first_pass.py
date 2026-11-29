"""面向 E：編碼手冊 v0.1 的第一輪「AI 初分」（關鍵字規則＋標題層級相關性判斷）。
重要：這不是人工編碼結果，只是供研究者核對的初分（規劃書 8.1：AI 可協助初分，最終判定須由研究者確認）。
輸入 data_processed/ptt_comments.csv；輸出 data_processed/e_coding_firstpass.csv 與 面向/E_網路討論/E_編碼初分結果.md
"""
import csv, os, re, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(os.path.join(ROOT, "data_processed", "ptt_comments.csv"), encoding="utf-8-sig")))

# 標題層級：談臺灣作者／臺灣平台／臺灣小說現況的核心討論串（人工讀標題與留言前 170 字判斷）
CORE = ["志祺七七", "台灣小說界的沒落", "台輕作家：30本書", "各位台灣小說家都看哪些", "台灣原創星球參賽作", "台輕小說家：日常作品在海外",
        "為什麼台灣的網文小說沒有發展", "有關台灣小說有十八禁", "關於網文在起點簽約", "國際IP高人氣", "台輕作家：JUMP",
        "為什麼中國網文作家不在台灣平台", "如果現在有個台灣平台招手", "KadoKado百萬小說創作大賞", "台灣平台由盤商轉型", "推薦大陸平台的台灣作家",
        "推薦大家一個看小說的網站", "小說頻道「異俠」", "Penana故事平台介紹", "kadokado百萬小說創作大賞 大灣"]
TOPICS = {
    "平台認知": r"(POPO|popo|Popo|原創星球|鏡文學|CxC|CXC|Penana|角角者|小說頻道|起點|巴哈|幻劍書盟|po18|PO18)",
    "內容供給": r"(題材|品質|多樣|完結|斷更|日更|文筆|好看|水準|爽文|質跟量|數量)",
    "作品發現": r"(推薦|曝光|搜尋|排行|沒人看|沒人回應|宣傳|推廣)",
    "使用體驗": r"(介面|APP|app|手機|閱讀器|翻頁)",
    "付費條件": r"(付費|訂閱|金流|打賞|斗內|試閱|點數|刷卡|月費|價格|盜版|免費)",
    "作者服務與誘因": r"(稿費|版稅|賺錢|收入|薪資|合約|編輯|養不起|訂閱比例|月票)",
    "產業連結": r"(出版社|出版商|改編|授權|影視|IP|版權|翻譯|海外|租書|出租店|漫畫|電視台)",
    "整體評價": r"(沒落|衰敗|死光|起不來|做不起來|涼了|搞砸|恨鐵不成鋼|不可能)",
}
TW = re.compile(r"(台灣|臺灣|台文|國產|本土)")
TWTOPIC = re.compile(r"(小說|作者|作家|網文|網小|輕小|平台|出版|寫手|讀者)")
# 「臺灣作者作品」下的原因類別（由已讀留言歸納，v0.1，可再修）
REASONS = {
    "R1 出版社／產業鏈": r"(出版社|出版商|出版業|產業鏈|小說頻道|盜版|租書|出租店)",
    "R2 市場小／讀者少": r"(市場小|讀者少|2000萬|2300|人口|基數|訂閱比例|養不起|讀者沒那麼多)",
    "R3 中國磁吸／質量規模": r"(中國|大陸|對岸|起點|磁吸|量變|質跟量|人多)",
    "R4 付費金流與收益": r"(付費|金流|打賞|斗內|版稅|稿費|賺錢|收入|薪資|訂閱)",
    "R5 作品品質與題材": r"(題材|品質|多樣|水準|文筆|爽文|日常)",
    "R6 平台經營與曝光": r"(平台|曝光|宣傳|推廣|搜尋|經營)",
    "R7 審查與法規": r"(審查|文字獄|十八禁|18禁|18禁|強擋|辱華)",
    "R8 政策與文化風氣": r"(政策|文化|風氣|讀書|文創|工業化|儒家)",
}
NEG = re.compile(r"(沒落|擺爛|糞|衰|死光|起不來|做不起來|不可能|沒人|搞砸|爛|慘|關站|涼了|不行|沒什麼)")
POS = re.compile(r"(有魅力|優秀|有特色|贏面|可以做起來|還是可以|值得|好看|懷念|頂尖)")


def code(r):
    t = r["text"]
    on = any(c in r["thread_title"] for c in CORE)
    out = {"on_topic_thread": "Y" if on else "N"}
    tp = [k for k, p in TOPICS.items() if re.search(p, t)]
    twrel = bool(TW.search(t) and TWTOPIC.search(t))
    if twrel:
        tp.append("臺灣作者作品")
    out["topics"] = "|".join(tp)
    out["about_tw_works"] = "Y" if twrel else "N"
    out["reasons"] = "|".join(k for k, p in REASONS.items() if re.search(p, t)) if twrel else ""
    neg, pos = bool(NEG.search(t)), bool(POS.search(t))
    out["stance_tw"] = "混合" if neg and pos else "負面" if neg else "正面" if pos else "未標"
    out["relevant_firstpass"] = "Y" if on and twrel else ("待核" if on or twrel else "N")
    out["coder"] = "AI初分v0.1（待研究者核對）"
    return out

fields = ["thread_key", "board", "article_id", "thread_date", "thread_title", "kind", "speaker", "mentions_tw",
          "on_topic_thread", "about_tw_works", "relevant_firstpass", "topics", "reasons", "stance_tw", "coder"]
res = []
for r in rows:
    c = code(r); res.append({**{k: r[k] for k in fields if k in r}, **c})
with open(os.path.join(ROOT, "data_processed", "e_coding_firstpass.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n"); w.writeheader(); w.writerows(res)

Y = [r for r in res if r["relevant_firstpass"] == "Y"]
thr = collections.Counter(r["thread_title"] for r in Y)
spk = {r["speaker"] for r in Y}
top = thr.most_common(1)[0]
rc = collections.Counter(x for r in Y for x in r["reasons"].split("|") if x)
st = collections.Counter(r["stance_tw"] for r in Y)
byt = collections.Counter(r["thread_key"] for r in res if r["on_topic_thread"] == "Y")
ex = [r for r in Y if r["thread_title"] != top[0]]
md = f"""# E　編碼初分結果（AI 初分 v0.1，2026-11-30）

**這不是人工編碼。** 用關鍵字規則＋標題層級判斷產生，供研究者核對；規劃書 8.1 規定最終判定須由研究者確認。程式 `scripts/e_code_first_pass.py`，輸出 `data_processed/e_coding_firstpass.csv`（不進 git）。

## 相關性（比原本 mentions_tw 嚴格）
- 原 mentions_tw（只比對關鍵字）：{sum(1 for r in rows if r["mentions_tw"]=="1")} 則、{len({r["thread_key"] for r in rows if r["mentions_tw"]=="1"})} 個討論串。其中大量是臺灣文學館吉祥物抄襲事件、日輕臺版翻譯與價格、臺灣漫畫家等，**與「臺灣作者或臺灣平台的網路小說」無關**。
- 嚴格判定（核心討論串 {len(CORE)} 類標題 ＋ 該則留言同時提到臺灣與小說作者／平台類詞）：**{len(Y)} 則留言、{len(thr)} 個討論串、{len(spk)} 位不同發言者（假名）**。
- 最大討論串占比：{top[0]} 占 {top[1]} 則（{top[1]/len(Y):.0%}）。排除最大串後剩 {len(ex)} 則、{len(thr)-1} 個討論串。
- **對照原暫訂目標（20 個討論串、300 則留言）：嚴格判定下討論串 {len(thr)} 個（{"達" if len(thr)>=20 else "未達"}）、留言 {len(Y)} 則（{"達" if len(Y)>=300 else "未達"}）；兩者都是 AI 初分，須人工核對後才能算數。**

## 立場（AI 初分，粗略）
{', '.join(f'{k} {v}' for k, v in st.items())}

## 「臺灣作者作品」原因類別出現次數（可多選，AI 初分）
""" + "\n".join(f"- {k}：{v}" for k, v in rc.most_common()) + """

## 限制
- 關鍵字規則會誤判反話、引述（PTT 回文常整段引述前文，同一句會被重複計）；立場只有粗分類。
- 引述區塊未去除：被引述的原文也算成回文者的話，需要研究者核對。
- 只有 PTT 三個板；原因類別 R1–R8 由已讀的約 110 則歸納，尚未做飽和檢查。
"""
open(os.path.join(ROOT, "面向", "E_網路討論", "E_編碼初分結果.md"), "w", encoding="utf-8").write(md)
print(len(Y), len(thr), len(spk), top, len(ex)); print(rc); print(st)
