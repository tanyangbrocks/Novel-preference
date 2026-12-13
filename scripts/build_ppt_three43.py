"""三面向簡報 v4.3：沿用 v4.2 前 4 頁（含使用者手動修改），把第 5 頁換成決策推導與建議兩頁。
前置：python scripts/d_sequential_tree.py（產生 簡報/figs/seqtree.png）。"""
import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "簡報", "三面向_v4.2.pptx")
OUT = os.path.join(ROOT, "簡報", "三面向_v4.3.pptx")
FONT = "Microsoft JhengHei"
INK, SUB, ACC = RGBColor(0x1F, 0x1C, 0x14), RGBColor(0x3F, 0x38, 0x22), RGBColor(0x7E, 0x67, 0x25)


def text(slide, x, y, w_, h_, lines, size, color=INK, bold=False, gap=6):
    tf = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w_), Inches(h_)).text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines if isinstance(lines, list) else [lines]):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.space_after = Pt(gap)
        run = para.add_run()
        run.text = line
        run.font.size, run.font.bold, run.font.name = Pt(size), bold, FONT
        run.font.color.rgb = color
        rpr = run._r.get_or_add_rPr()
        ea = rpr.makeelement(qn("a:ea"), {})
        ea.set("typeface", FONT)
        rpr.append(ea)


def box(slide, x, y, w_, h_, rgb):
    r = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w_), Inches(h_))
    r.fill.solid()
    r.fill.fore_color.rgb = RGBColor(*rgb)
    r.line.fill.background()


prs = Presentation(SRC)
# 移除舊的第 5 頁（建議）
ids = prs.slides._sldIdLst
last = ids[-1]
assert any("建議" in sh.text_frame.text for sh in prs.slides[len(ids) - 1].shapes if sh.has_text_frame)
prs.part.drop_rel(last.rId)
ids.remove(last)

# 第 5 頁：決策推導
s = prs.slides.add_slide(prs.slide_layouts[6])
text(s, 0.5, 0.3, 12.4, 0.7, "決策推導：多階段決策樹", 30, INK, True)
text(s, 0.5, 1.05, 12.4, 0.45, "蒙地卡羅估收入　→　問卷與原型結果用貝氏定理更新　→　由末端往回選期望淨額最高的行動", 18, SUB)
text(s, 0.5, 1.6, 12.4, 0.4, "3 人團隊的 3 年期望淨額（萬元）；橘色為該情境最佳，整列無橘色代表不做", 16, ACC, True, 0)
s.shapes.add_picture(os.path.join(ROOT, "簡報", "figs", "seqtree.png"), Inches(0.35), Inches(2.05), width=Inches(12.6))
text(s, 0.5, 6.8, 12.4, 0.4, "假設：問卷 10 萬元、誤差約 3 倍；原型 100 萬元（3 個月）、誤差約 1.5 倍", 14, SUB, False, 0)

# 第 6 頁：建議
s = prs.slides.add_slide(prs.slide_layouts[6])
text(s, 0.5, 0.35, 12.4, 0.8, "建議：先問卷訪談，再決定做不做原型", 30, INK, True)
cards = [("第一步", ["問卷與訪談", "約 10 萬元", "1 至 2 個月"]),
         ("通過才做原型", ["3 人、3 個月", "約 100 萬元", "愛情、推理、奇幻", "選一到兩類"]),
         ("原型過關才擴大", ["第 3 個月", "付費者約 2,000 人"])]
for i, (head, lines) in enumerate(cards):
    bx = 0.5 + i * 4.16
    box(s, bx, 1.5, 4.0, 3.5, (0xF3, 0xEE, 0xDC))
    text(s, bx + 0.2, 1.7, 3.6, 0.6, head, 24, ACC, True, 0)
    text(s, bx + 0.2, 2.55, 3.6, 2.4, lines, 22, INK, False, 14)
box(s, 0.5, 5.3, 12.32, 1.8, (0xE6, 0xDB, 0xB4))
text(s, 0.7, 5.45, 12.0, 0.5, "為什麼：最大後悔值最小", 24, INK, True, 0)
text(s, 0.7, 6.05, 12.0, 0.9, ["問卷後決定 10 萬　只做問卷 43 萬　略過問卷做原型 100 萬　直接投入 763 萬　不做 1,314 萬",
                             "後悔值：和該情境最佳選擇的差距，取 8 個情境中最大者"], 18, SUB, False, 6)
prs.save(OUT)
print("輸出", OUT, len(prs.slides), "頁")
