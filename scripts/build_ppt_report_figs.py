"""參考用簡報：每頁一張報告原圖（report/figures），順序與圖號同報告，不另外重畫。
圖題取自各章 .qmd 的圖說。輸出：簡報/期末上台簡報_v0.7.pptx（已存在時加 --force 才覆蓋）。
"""
import glob
import os
import re
import sys

from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "report")
OUT = os.path.join(ROOT, "簡報", "期末上台簡報_v0.7.pptx")

figs = []
for path in sorted(glob.glob(os.path.join(REPORT, "[01]*.qmd"))) + [os.path.join(REPORT, "appendix.qmd")]:
    figs += re.findall(r"!\[([^\]]+)\]\((figures/[^)]+)\)", open(path, encoding="utf-8").read())

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
for n, (caption, rel) in enumerate(figs, 1):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    tf = s.shapes.add_textbox(Inches(0.55), Inches(0.25), Inches(12.2), Inches(0.8)).text_frame
    run = tf.paragraphs[0].add_run()
    run.text = f"圖 {n}　{caption}"
    run.font.size, run.font.bold, run.font.name = Pt(28), True, "Microsoft JhengHei"
    img = os.path.join(REPORT, rel)
    w, h = Image.open(img).size
    k = min(12.5 / w, 6.2 / h)
    s.shapes.add_picture(img, Inches((13.333 - w * k) / 2), Inches(1.15), Inches(w * k), Inches(h * k))

if os.path.exists(OUT) and "--force" not in sys.argv:
    print("已存在，未覆蓋")
else:
    prs.save(OUT)
    print("輸出", OUT, len(prs.slides), "張", [os.path.basename(r) for _, r in figs])

