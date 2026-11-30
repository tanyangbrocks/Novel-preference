"""檢查 docs/manual-todo.md（待人工處理總清單）。
1. 每一列格式：編號、連結或說明、原因、要做什麼、優先度（高／中／低）、狀態（待處理／已完成（日期）／放棄（理由））。
2. 印出「待處理」數量（依優先度）。
3. 保底提醒：掃 sources/collection_log.csv，若某列的「沒回答什麼」「結果」「下一步」提到 403、404、被擋、維護、待人工、
   無法讀取、無法解析、PDF、未展開、被收合、待重找，而且「下一步」沒有寫 manual-todo，就警告：請確認清單已有對應項目，
   並在該列「下一步」補上「〔已列入 docs/manual-todo.md〕」。這是關鍵字啟發式，會有漏報與誤報。
用法：python scripts/check_manual_todo.py　　格式錯誤時結束碼為 1；提醒只警告。
"""
import csv
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
text = open(os.path.join(ROOT, "docs", "manual-todo.md"), encoding="utf-8").read()
errors, warns = [], []
pending = {"高": 0, "中": 0, "低": 0}
rows = 0
for line in text.splitlines():
    m = re.match(r"^\|\s*([A-Z]\d+)\s*\|", line)
    if not m:
        continue
    rows += 1
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    rid = cells[0]
    if len(cells) != 6:
        errors.append(f"{rid}：欄位數 {len(cells)}，應為 6（編號、連結、原因、要做什麼、優先度、狀態）")
        continue
    link, why, todo, pri, status = cells[1:]
    if not link or not why or not todo:
        errors.append(f"{rid}：連結、原因、要做什麼不可空白")
    if pri not in ("高", "中", "低"):
        errors.append(f"{rid}：優先度必須是 高／中／低，現為「{pri}」")
    if not re.fullmatch(r"待處理|已完成（.+）|放棄（.+）", status):
        errors.append(f"{rid}：狀態格式不符，現為「{status}」")
    if status == "待處理" and pri in pending:
        pending[pri] += 1

log = list(csv.DictReader(open(os.path.join(ROOT, "sources", "collection_log.csv"), encoding="utf-8-sig")))
KW = re.compile(r"403|404|被擋|維護|待人工|無法讀取|無法解析|PDF|未展開|被收合|待重找")
for i, r in enumerate(log, 2):
    blob = " ".join([r.get("結果", ""), r.get("沒回答什麼", ""), r.get("下一步", "")])
    if KW.search(blob) and "manual-todo" not in r.get("下一步", ""):
        warns.append(f"蒐集日誌第 {i} 列（{r.get('日期')} {r.get('面向')}）提到被擋或待人工，但「下一步」沒寫 manual-todo：{r.get('沒回答什麼','')[:40]}")

for w in warns:
    print("警告", w)
for e in errors:
    print("錯誤", e)
print(f"待人工清單：共 {rows} 項；待處理 高 {pending['高']}、中 {pending['中']}、低 {pending['低']}")
print(f"檢查完成：錯誤 {len(errors)}，警告 {len(warns)}")
sys.exit(1 if errors else 0)
