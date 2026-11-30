"""檢查 docs/data-map.md 與實際檔案是否一致。
1. 本文件用反引號列出的路徑是否存在（找不到就報錯）。
2. 寫成 `檔名.csv`（N 列） 的筆數是否等於 CSV 實際資料列數（不一致報錯）。
3. 列出面向資料夾、scripts、docs、report/figures 裡尚未被本文件提到的檔案（只警告）。
用法：python scripts/check_data_map.py　　發現錯誤時結束碼為 1。
      python scripts/check_data_map.py --fix　自動把「`檔名.csv`（N 列」的 N 改成實際列數並存檔，列出每一處修改；
      只修這一種機械式數字，其他錯誤（路徑不存在、未登錄的檔案）仍只報錯，不會動內容。
data_raw、data_processed 只在本機；檔案不存在時，對這兩個資料夾只警告不報錯。
"""
import csv
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
text = open(os.path.join(ROOT, "docs", "data-map.md"), encoding="utf-8").read()
SKIP_DIRS = {".git", "_output", ".quarto", "__pycache__", "report_files"}
LOCAL_ONLY = ("data_raw", "data_processed")


def all_files():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.endswith("_files")]
        for f in files:
            yield os.path.relpath(os.path.join(base, f), ROOT).replace("\\", "/")


FILES = list(all_files())
BYNAME = {}
for f in FILES:
    BYNAME.setdefault(os.path.basename(f), []).append(f)


def resolve(token):
    t = token.replace("\\", "/").strip()
    if t in FILES or os.path.exists(os.path.join(ROOT, t)):
        return t
    if "/" not in t and t in BYNAME:
        return BYNAME[t][0]
    return None


FIX = "--fix" in sys.argv
errors, warns, fixes = [], [], []
EXT = (".md", ".csv", ".py", ".ps1", ".png", ".docx", ".qmd", ".yml", ".txt", ".pkl", ".xlsx", ".pdf")
for tok in sorted(set(re.findall(r"`([^`\n]+)`", text))):
    if any(c in tok for c in " *（）{}<>|") or "…" in tok or "–" in tok:
        continue
    if not (tok.endswith(EXT) or tok.endswith("/")):
        continue
    if resolve(tok) is None and not tok.endswith("/"):
        (warns if tok.startswith(LOCAL_ONLY) else errors).append(f"路徑不存在：{tok}")

for m in re.finditer(r"`([^`\n]+\.csv)`（([\d,]+) 列", text):
    path, n = m.group(1), int(m.group(2).replace(",", ""))
    r = resolve(path)
    if r is None:
        continue
    with open(os.path.join(ROOT, r), encoding="utf-8-sig", newline="") as f:
        actual = sum(1 for _ in csv.reader(f)) - 1
    if actual != n:
        if FIX:
            old_s, new_s = m.group(0), m.group(0).replace(m.group(2), f"{actual:,}" if "," in m.group(2) or actual >= 1000 else str(actual), 1)
            fixes.append((old_s, new_s, path, n, actual))
        else:
            errors.append(f"筆數不符：{path} 文件寫 {n}，實際 {actual}")

if FIX and fixes:
    for old_s, new_s, path, n, actual in fixes:
        text = text.replace(old_s, new_s)
        print(f"已修正：{path}  {n} → {actual}")
    open(os.path.join(ROOT, "docs", "data-map.md"), "w", encoding="utf-8").write(text)
elif FIX:
    print("沒有需要修正的筆數")

mentioned = set(re.findall(r"[\w\-．.（）\u4e00-\u9fff]+\.(?:md|csv|py|ps1|png|docx|qmd|txt|yml|typ|scss|html)", text))
for f in FILES:
    top = f.split("/")[0]
    if top in ("面向", "scripts", "docs", "report") or f.startswith("report/figures/"):
        if f.startswith("docs/history") or f.endswith("data-map.md"):
            continue
        base = os.path.basename(f)
        if base.startswith("."):
            continue
        if base not in mentioned and not (base.startswith("fig") and "fig1–fig5" in text) and not (top == "report" and base.endswith(".qmd") and "report/*.qmd" in text):
            warns.append(f"文件未提到：{f}")

for w in warns:
    print("警告", w)
for e in errors:
    print("錯誤", e)
print(f"檢查完成：錯誤 {len(errors)}，警告 {len(warns)}")
sys.exit(1 if errors else 0)
