"""掃描 report/*.qmd 中常見的「AI 寫作痕跡」用語與句型（清單與來源見 docs/ai-writing-patterns.md）。
只提示、不改檔；單一指標不是證據，要多個一起看。
用法：python scripts/check_ai_patterns.py [檔名關鍵字]
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PATTERNS = {
    "對比句型（不是…而是／不只…更）": r"不是[^。\n]{0,30}[，,]?而是|不只[^。\n]{0,30}[，,]?(更|也|還)|不僅[^。\n]{0,30}[，,]?(更|也|還|而且)|並非[^。\n]{0,30}[，,]?而是",
    "破折號": r"——|—",
    "總結過場詞": r"整體而言|綜上所述|總的來說|總而言之|總結來說|簡言之|換言之|也就是說|具體而言|概括而言|總體來看",
    "提醒語": r"值得注意的是|需要注意的是|不難發現|不可忽視|必須指出|值得一提",
    "空洞強調": r"至關重要|扮演.{0,4}重要的?角色|深遠的?影響|重要意義|關鍵角色|不可或缺|核心價值|全面性|深入探討|有效提升|賦能|助力|打造",
    "模糊歸因": r"有人認為|一般認為|普遍認為|許多研究|專家指出|不少人|眾多|諸多",
    "弱化詞": r"某種程度上|在一定程度上|相對而言|較為|頗為",
    "分號串接": r"；",
    "粗體": r"\*\*[^*\n]+\*\*",
    "粗體標題式條列（**X**：說明）": r"^[-\d.\s]*\*\*[^*\n]+\*\*[：:]",
    "「真正的／本質上／本身」": r"真正的|本質上|本身就",
    "三項並列（X、Y、Z）": r"[^、，。；\s]{1,8}、[^、，。；\s]{1,8}、[^、，。；\s]{1,8}(?=[，。；）」])",
}

keyword = sys.argv[1] if len(sys.argv) > 1 else ""
files = sorted(glob.glob(os.path.join(ROOT, "report", "[0-9]*.qmd")) + [os.path.join(ROOT, "report", "index.qmd")])
total = {k: 0 for k in PATTERNS}
rows = []
for f in files:
    if keyword and keyword not in os.path.basename(f):
        continue
    s = open(f, encoding="utf-8").read()
    s = re.sub(r"^---\n.*?\n---\n", "", s, count=1, flags=re.S)
    s = re.sub(r"^\|.*\|$", "", s, flags=re.M)  # 表格列不算
    chars = len(re.sub(r"\s", "", s))
    cnt = {k: len(re.findall(p, s, flags=re.M)) for k, p in PATTERNS.items()}
    for k, v in cnt.items():
        total[k] += v
    rows.append((os.path.basename(f), chars, cnt))

names = list(PATTERNS)
print("檔案".ljust(22) + "字數".rjust(7) + "  " + " ".join(f"{i+1:>3}" for i in range(len(names))))
for n, c, cnt in rows:
    print(n.ljust(22) + f"{c:>7}  " + " ".join(f"{cnt[k]:>3}" for k in names))
print("合計".ljust(22) + " " * 7 + "  " + " ".join(f"{total[k]:>3}" for k in names))
print()
for i, k in enumerate(names):
    print(f"{i+1:>2}. {k}")
