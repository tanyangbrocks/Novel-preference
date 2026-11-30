"""由 docs/manual-todo.md（唯一的待人工處理總清單）產生給使用者看的 Word 檢核清單。
只列「待處理」的項目，依優先度分組；每次更新總清單後重跑即可，不要手改 Word。
用法：python scripts/make_manual_checklist.py 2.2    （版本號會放在檔名與標題，輸出到 人工核對資料/人工核對清單_第<版本>版.docx）
"""
import datetime
import os
import re
import sys

import docx
from docx.oxml.ns import qn
from docx.shared import Pt

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ver = sys.argv[1] if len(sys.argv) > 1 else "2.2"
text = open(os.path.join(ROOT, "docs", "manual-todo.md"), encoding="utf-8").read()

rows = []
for line in text.splitlines():
    m = re.match(r"^\|\s*([A-Z]\d+)\s*\|", line)
    if not m:
        continue
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) == 6 and cells[5] == "待處理":
        rows.append(cells)

d = docx.Document()
st = d.styles["Normal"]
st.font.name = "Microsoft JhengHei"
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft JhengHei")
d.add_heading(f"人工核對清單（第 {ver} 版）", 0)
d.add_paragraph(f"{datetime.date.today().isoformat()}。內容由專案的 docs/manual-todo.md 自動產生，只列待處理項目；已完成與放棄的不列。舊版保留不刪。")
for pri in ("高", "中", "低"):
    sub = [r for r in rows if r[4] == pri]
    d.add_heading(f"優先度：{pri}（{len(sub)} 項）", 1)
    if not sub:
        d.add_paragraph("無。")
        continue
    t = d.add_table(rows=1, cols=4)
    t.style = "Table Grid"
    for i, h in enumerate(("編號", "項目或連結", "為什麼需要你", "你要做什麼")):
        t.rows[0].cells[i].text = h
    for r in sub:
        c = t.add_row().cells
        c[0].text, c[1].text, c[2].text, c[3].text = r[0], r[1].replace("**", ""), r[2].replace("**", ""), r[3].replace("**", "")
out = os.path.join(ROOT, "人工核對資料", f"人工核對清單_第{ver}版.docx")
d.save(out)
print("已輸出", out, "待處理", len(rows))
