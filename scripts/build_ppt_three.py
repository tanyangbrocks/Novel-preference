"""上台用三面向簡報：讀者、商業、網路討論，各一頁一張圖。沒有封面與結尾。

每頁固定：標題寫結論、左邊圖、右欄寫想知道什麼／資料來源／限制與預設。口頭內容不放進檔案。
討論頁的圖另畫單欄版（只放原因類別），數字由第一輪編碼資料計算，與 make_figures.py 同源。
輸出：簡報/三面向_v1.0.pptx（已存在時加 --force 覆蓋）。
"""
import collections
import os
import sys

import pandas as pd
from PIL import Image
from plotnine import (aes, coord_flip, element_blank, geom_col, geom_text, ggplot, labs, scale_fill_identity,
                      scale_x_discrete, scale_y_continuous, theme, theme_minimal)
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "report", "figures")
OUT = os.path.join(ROOT, "簡報", "三面向_v1.0.pptx")
FONT = "Microsoft JhengHei"
INK, SUB, GOLD = RGBColor(0x1F, 0x1C, 0x14), RGBColor(0x5F, 0x56, 0x38), RGBColor(0x7E, 0x67, 0x25)

if os.path.exists(OUT) and "--force" not in sys.argv:
    sys.exit("檔案已存在，加 --force 覆蓋")

fp = pd.read_csv(os.path.join(ROOT, "data_processed", "e_coding_firstpass.csv"))
fp = fp[fp["relevant_firstpass"] == "Y"]
count = collections.Counter(t for r in fp["reasons"].dropna() for t in r.split("|") if t)
count = collections.Counter({k.split(" ", 1)[-1]: v for k, v in count.items()})
d = pd.DataFrame(count.most_common(), columns=["原因", "則數"])
d["色"] = ["#d96c2c" if "作品品質" in a else "#7E6725" for a in d["原因"]]
p = (ggplot(d, aes("原因", "則數", fill="色")) + geom_col(width=0.7) + scale_fill_identity()
     + geom_text(aes(label="則數"), nudge_y=4, size=12)
     + scale_x_discrete(limits=list(d["原因"])[::-1]) + scale_y_continuous(limits=(0, d["則數"].max() * 1.12))
     + coord_flip() + labs(x="", y="提到該原因的留言數（可多選）")
     + theme_minimal(base_family=FONT, base_size=14)
     + theme(figure_size=(9, 5.2), panel_grid_minor=element_blank(), panel_grid_major_y=element_blank()))
p.save(os.path.join(FIG, "ppt_reasons.png"), dpi=200, verbose=False)
print(len(fp), dict(count))

PAGES = [
    ("臺灣人有讀臺灣的類型作品，但非臺灣讀得更多", "a_taiwan_genre.png",
     "臺灣人讀不讀臺灣的類型作品？", "2022 年跨域閱聽調查，15 至 49 歲，2,000 人",
     ["含漫畫，不能直接推到小說"]),
    ("網路小說市場在數億元量級，不確定性很大", "pro_montecarlo.png",
     "網路小說的市場有多大？", "戶籍人口、官方調查、文化部資料推估",
     ["網路小說占比、校正係數是假設", "只能看量級，不預測營收"]),
    ("網路上多把原因歸給產業與通路，少怪作品", "ppt_reasons.png",
     "大家認為問題出在哪？", "PTT 相關留言 340 則",
     ["AI 初分，尚未人工核對", "單一討論串占 31%"]),
]


def text(slide, x, y, w, h, lines, size, color=INK, bold=False, gap=6):
    tf = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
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


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
for title, fig, question, source, limits in PAGES:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    text(s, 0.5, 0.35, 12.4, 0.8, title, 30, INK, True)
    path = os.path.join(FIG, fig)
    w, h = Image.open(path).size
    k = min(9.0 / w, 5.8 / h)
    s.shapes.add_picture(path, Inches(0.4 + (9.0 - w * k) / 2), Inches(1.4 + (5.8 - h * k) / 2), Inches(w * k), Inches(h * k))
    x = 9.75
    text(s, x, 1.65, 3.2, 0.4, "想知道什麼", 16, GOLD, True)
    text(s, x, 2.1, 3.2, 1.1, question, 20)
    text(s, x, 3.45, 3.2, 0.4, "資料來源", 16, GOLD, True)
    text(s, x, 3.9, 3.2, 1.0, source, 16, SUB)
    text(s, x, 5.15, 3.2, 0.4, "限制與預設", 16, GOLD, True)
    text(s, x, 5.6, 3.2, 1.4, limits, 16, SUB)
prs.save(OUT)
print("輸出", OUT)
