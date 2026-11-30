"""核對報告（report/*.qmd）裡的關鍵數字是否與資料檔一致，並找出已知的過時數字。
用法：python scripts/check_report_numbers.py
結果：錯誤＝報告缺少應有的數字或出現已知過時的數字；請修報告或更新本檔的期望值。
"""
import csv
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def P(*a):
    return os.path.join(ROOT, *a)


fp = list(csv.DictReader(open(P("data_processed", "e_coding_firstpass.csv"), encoding="utf-8-sig")))
R = [r for r in fp if r["relevant_firstpass"] == "Y"]
threads = {r["thread_key"] for r in R}
speakers = {r["speaker"] for r in R}
import collections
big = collections.Counter(r["thread_key"] for r in R).most_common(1)[0][1]
matrix = list(csv.reader(open(P("面向", "B_創作者想法", "B_想法矩陣.csv"), encoding="utf-8-sig")))[1:]

expect = {
    "02-data-methods.qmd": [f"{len(fp):,} 則留言", f"至多 {len(matrix)} 位"],
    "07-discussion.qmd": [f"{len(R)} 則、{len(threads)} 串", f"{len(speakers)} 位", f"{big / len(R):.0%}"],
    "index.qmd": [f"{len(R)} 則留言（{len(threads)} 個討論串）", f"至多 {len(matrix)} 位"],
    "04-creators.qmd": [f"共 {len(matrix)}"],
}
stale = ["294 則", "23 串", "23 個討論串", "222 串", "20,910", "170 則", "36 串", "約 350 則", "至多 25", "前 25 筆", "共 25）", "／25", "0／25", "答不出", "本章結論", "這一章要回答"]

errors = 0
for f, items in expect.items():
    s = open(P("report", f), encoding="utf-8").read()
    for it in items:
        if it not in s:
            errors += 1
            print(f"錯誤 {f} 缺少應有的數字或字串：{it}")
for f in sorted(glob.glob(P("report", "[0-9]*.qmd")) + [P("report", "index.qmd")]):
    s = open(f, encoding="utf-8").read()
    for it in stale:
        if it in s:
            errors += 1
            print(f"錯誤 {os.path.basename(f)} 含過時或已淘汰的字串：{it}")
print(f"期望值：嚴格相關 {len(R)} 則、{len(threads)} 串、{len(speakers)} 位、最大串 {big} 則（{big / len(R):.0%}）；創作者矩陣 {len(matrix)} 列；PTT 全部 {len(fp):,} 則")
print(f"檢查完成：錯誤 {errors}")
