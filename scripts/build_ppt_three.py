"""上台用三面向簡報：讀者、商業、網路討論，讀者一頁、商業兩頁（市場與敏感度）、討論一頁。沒有封面與結尾。

每頁固定：標題寫結論、左邊圖、右欄寫想知道什麼／資料來源／限制與預設。口頭內容不放進檔案。
輸出：簡報/三面向_v1.1.pptx（已存在時加 --force 覆蓋）。
"""
import os
import sys

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "report", "figures")
OUT = os.path.join(ROOT, "簡報", "三面向_v1.1.pptx")
FONT = "Microsoft JhengHei"
INK, SUB, GOLD = RGBColor(0x1F, 0x1C, 0x14), RGBColor(0x5F, 0x56, 0x38), RGBColor(0x7E, 0x67, 0x25)

if os.path.exists(OUT) and "--force" not in sys.argv:
    sys.exit("檔案已存在，加 --force 覆蓋")

PAGES = [
    ("臺灣人有讀臺灣的類型作品，但非臺灣讀得更多", "a_taiwan_genre.png",
     "臺灣人讀不讀臺灣的類型作品？", "2022 年跨域閱聽調查，15 至 49 歲，2,000 人",
     ["含漫畫，不能直接推到小說"]),
    ("網路小說市場在數億元量級，不確定性很大", "pro_montecarlo.png",
     "網路小說市場有多大？", "戶籍人口、官方調查、文化部資料推估",
     ["網路小說占比、校正係數是假設", "只能看量級，不預測營收"]),
    ("市場估計的不確定，主要來自沒有資料的「網路小說占比」", "pro_tornado.png",
     "市場估計最怕哪個假設猜錯？", "同上一頁；一次只改一個參數，其餘固定中值",
     ["各參數的高低範圍由研究者設定", "指出下一步問卷最該查什麼"]),
    ("表態的人裡，期待臺灣平台的只有約 14%", "pro_stance.png",
     "讀者和創作者對小說平台有什麼期待？", "PTT 提到臺灣平台的 105 則，其中表態 58 則",
     ["按討論串重抽樣 95% 區間 7% 至 22%", "AI 單一判讀，尚未人工核對"]),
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
