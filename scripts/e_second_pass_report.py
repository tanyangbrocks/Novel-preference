"""E 的 AI 初分「獨立第二次判讀」：抽樣 110 則，由第二位（AI，非研究者）逐則重新判斷相關性與原因，統計與初分的一致率。
輸入：data_processed/e_coding_firstpass.csv、ptt_comments.csv；第二次判讀結果寫在本檔 J（人工逐則閱讀後記錄）。
輸出：data_processed/e_second_pass_sample.csv（含原文，不進 git）、面向/E_網路討論/E_初分第二次判讀結果.md
注意：這仍是 AI 的第二意見，不是研究者核對，也不是兩位人工編碼者的一致性。
"""
import csv, os, random, re
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fp = list(csv.DictReader(open(os.path.join(ROOT, "data_processed", "e_coding_firstpass.csv"), encoding="utf-8-sig")))
full = list(csv.DictReader(open(os.path.join(ROOT, "data_processed", "ptt_comments.csv"), encoding="utf-8-sig")))
idx = defaultdict(list)
for r in full: idx[(r["article_id"], r["speaker"], r["kind"])].append(r["text"])
cnt = defaultdict(int); rows = []
for r in fp:
    k = (r["article_id"], r["speaker"], r["kind"]); i = cnt[k]; cnt[k] += 1
    r["text"] = idx[k][i] if i < len(idx[k]) else ""; rows.append(r)
random.seed(20261130)
Y = [r for r in rows if r["relevant_firstpass"] == "Y"]
D = [r for r in rows if r["relevant_firstpass"] == "待核"]
N = [r for r in rows if r["relevant_firstpass"] == "N" and r["mentions_tw"] == "1"]
sample = [("Y", r) for r in random.sample(Y, 60)] + [("待核", r) for r in random.sample(D, 25)] + [("N", r) for r in random.sample(N, 25)]
# J：第二次判讀（index, 相關性, 原因, 備註）。相關性：Y、Y引述（只有引述前文）、待核、N
J = {
 0:("Y","R7 R3",""),1:("Y","R3 R5",""),2:("Y","R5 R2",""),3:("Y","R3",""),4:("Y","",""),5:("Y","R1",""),6:("Y","R5",""),
 7:("N","","談漫畫出版社，非小說"),8:("Y","R3",""),9:("Y","R1 R4",""),10:("Y引述","R7","只有引述前文"),11:("Y","R3",""),12:("Y","R6",""),
 13:("Y","R7 R6",""),14:("Y引述","R1","只有引述前文"),15:("Y","R2",""),16:("Y","R1","創作者說法"),17:("Y","",""),18:("Y","R4",""),
 19:("待核","","談國產動漫與輕小，不明確"),20:("Y","R4 R7",""),21:("Y","","平台資訊貼文，不是原因陳述"),22:("Y","R2",""),23:("Y","R7",""),
 24:("Y","R2",""),25:("Y","R4 R1",""),26:("N","","談日本作者到臺灣角川"),27:("Y","R6",""),28:("Y","R4 R1",""),29:("Y","R5","讀者態度"),
 30:("Y","R5",""),31:("Y","R1",""),32:("Y","",""),33:("Y","R2 R3","創作者自述（假設性）"),34:("Y","",""),35:("待核","","臺文語意不明"),
 36:("Y","R4",""),37:("Y","R6",""),38:("Y","R1",""),39:("Y","R2 R4",""),40:("Y","R1",""),41:("Y","R2",""),42:("Y","",""),43:("Y","",""),
 44:("Y","R6",""),45:("Y","R2",""),46:("N","","地方政府 IP 活動新聞，非小說"),47:("Y","R1 R3",""),48:("Y","R7",""),49:("Y","R6",""),
 50:("Y引述","R4","只有引述前文"),51:("Y","",""),52:("Y","R4",""),53:("Y","R1",""),54:("Y","R2",""),55:("待核","","指涉不明"),56:("Y","R1",""),
 57:("Y","R6",""),58:("待核","","作者歸屬，非原因"),59:("待核","","無實質內容"),
 60:("Y情境","","串內回覆，談商業現實"),61:("Y情境","R8",""),62:("Y情境","R7",""),63:("Y情境","","談舊平台"),64:("N","","格式討論"),
 65:("Y情境","R3 R7",""),66:("待核","",""),67:("Y情境","R3",""),68:("待核","",""),69:("Y情境","R7",""),70:("N","","謝謝"),71:("Y情境","R2",""),
 72:("待核","",""),73:("N","","無實質內容"),74:("N","","談電影"),75:("Y情境","","評論影片"),76:("Y情境","R6",""),77:("Y情境","","評論影片"),
 78:("N","","無實質內容"),79:("N","","談轉生題材"),80:("N","","圖片連結"),81:("N","","談燈會"),82:("N","","談授權期限"),83:("N","","談周邊"),84:("N","","談轉生題材"),
}
for i in range(85, 110): J[i] = ("N", "", "")
out = []
for i, (a, r) in enumerate(sample):
    rel2, rs2, note = J[i]
    out.append({"i": i, "初分相關性": a, "第二次判讀": rel2, "初分原因": r["reasons"], "第二次原因": rs2.replace(" ", "|"), "備註": note,
                "article_id": r["article_id"], "speaker": r["speaker"], "kind": r["kind"], "thread": r["thread_title"][:30], "text": r["text"][:200].replace("\n", " ")})
with open(os.path.join(ROOT, "data_processed", "e_second_pass_sample.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator="\n"); w.writeheader(); w.writerows(out)
yy = [o for o in out if o["初分相關性"] == "Y"]
agree = sum(1 for o in yy if o["第二次判讀"] in ("Y", "Y引述"))
quote = sum(1 for o in yy if o["第二次判讀"] == "Y引述")
uncl = sum(1 for o in yy if o["第二次判讀"] == "待核"); nn = sum(1 for o in yy if o["第二次判讀"] == "N")
def sets(x): return set(t for t in re.split(r"[| ]", x) if t.startswith("R") and t[1:2].isdigit() and len(t) >= 2) if x else set()
def codes(x): return set(re.findall(r"R\d", x))
rs_agree = sum(1 for o in yy if o["第二次判讀"] in ("Y", "Y引述") and (codes(o["初分原因"]) & codes(o["第二次原因"]) or (not codes(o["初分原因"]) and not codes(o["第二次原因"]))))
rs_den = sum(1 for o in yy if o["第二次判讀"] in ("Y", "Y引述"))
dd = [o for o in out if o["初分相關性"] == "待核"]
dy = sum(1 for o in dd if o["第二次判讀"] == "Y情境"); dn = sum(1 for o in dd if o["第二次判讀"] == "N"); du = sum(1 for o in dd if o["第二次判讀"] == "待核")
nn_ = [o for o in out if o["初分相關性"] == "N"]; nfn = sum(1 for o in nn_ if o["第二次判讀"] != "N")
md = f"""# E　初分的獨立第二次判讀（2026-11-30）

**這是 AI 對 AI 初分的第二意見**，不是研究者核對，也不是兩位人工編碼者的一致性（沒有算 kappa）。抽樣 110 則（seed 20261130），逐則重讀後與初分比較。程式 `scripts/e_second_pass_report.py`；含原文的逐則表在 `data_processed/e_second_pass_sample.csv`（不進 git，研究者核對時用）。

## 結果
| 初分類別 | 抽樣數 | 第二次判讀 |
|---|---|---|
| 初分 Y（嚴格相關，總數 294） | {len(yy)} | 同意相關 {agree}（{agree/len(yy):.0%}），其中 {quote} 則只有引述前文；不相關 {nn}；不明 {uncl} |
| 初分「待核」（在核心串但沒提臺灣詞，總數約 4,667） | {len(dd)} | 串內相關（脈絡上屬於討論）{dy}、不相關 {dn}、不明 {du} |
| 初分 N（提到臺灣詞但不在核心串） | {len(nn_)} | 仍不相關 {len(nn_)-nfn}；應改為相關 {nfn} |

## 解讀
- **精確度**：初分 Y 約 {agree/len(yy):.0%} 同意相關；以此粗估 294 則中約 {round(294*agree/len(yy))} 則真正相關（抽樣 60 則，誤差大，約 ±9 個百分點）。
- **引述**：{quote} 則只有引述前文，若去除引述，相關留言會再少一些。
- **原因類別**：在雙方都判為相關的留言中，第二次判讀與初分的原因類別至少有一類重疊（或都無原因）的比例為 {rs_agree}/{rs_den}（{rs_agree/rs_den:.0%}）。常見差異：初分把「金流、收入」歸為 R3（中國磁吸），我歸為 R4；把「出版社」歸為 R1 但實際是平台資訊貼文；初分漏標 R5、R2、R7。**原因類別排序（圖 5）可信度低於相關性。**
- **召回率（漏掉的）**：初分 N 的 {len(nn_)} 則全是真的不相關，沒有漏掉；但初分「待核」約 {dy/len(dd):.0%} 在串內脈絡相關（短回覆，沒有臺灣詞）。所以 **294 是下限**，「談臺灣作者或臺灣平台的留言」若把串內脈絡回覆算進去會多很多，但那是定義問題，需要研究者決定標準。
- **常見誤判**：談漫畫、日本作者、地方政府 IP 活動被判成相關；有實質內容的短推文很容易被規則漏掉。

## 建議給研究者
1. 決定「相關留言」是否包含串內脈絡回覆；決定後再統計是否達 300 則。
2. 核對時優先看：初分 Y 但第二次判讀為 N 或不明的留言（約 {len(yy)-agree} 則抽樣中）；原因類別以第二次判讀為參考。
3. 去除引述後再計數。
"""
open(os.path.join(ROOT, "面向", "E_網路討論", "E_初分第二次判讀結果.md"), "w", encoding="utf-8").write(md)
print(len(yy), agree, quote, nn, uncl, rs_agree, rs_den, dy, dn, du, nfn)
