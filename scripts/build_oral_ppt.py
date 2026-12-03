"""期末上台簡報（5 分鐘，8 張）。圖為 PowerPoint 原生圖表，可直接在 PowerPoint 修改。
數字來自報告第 3、4、6、7、9 章；改報告數字時要同步改本檔。
輸出：簡報/期末上台簡報_v0.2.pptx（若檔案已被手動修改，請改版號再輸出，避免覆蓋）。
"""
import os
import sys

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "簡報", "期末上台簡報_v0.2.pptx")
FONT = "Microsoft JhengHei"
INK = RGBColor(0x1A, 0x1A, 0x1A)
SUB = RGBColor(0x66, 0x66, 0x66)
GRAY = RGBColor(0xC4, 0xC4, 0xC0)
ACC = RGBColor(0xD9, 0x6C, 0x2C)
PALE = RGBColor(0xF4, 0xF4, 0xF2)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)


def style(run, size, color=INK, bold=False):
    f = run.font
    f.size, f.bold, f.name = Pt(size), bold, FONT
    f.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = rpr.makeelement(qn("a:ea"), {})
        rpr.append(ea)
    ea.set("typeface", FONT)


def text(slide, x, y, w, h, lines, size=24, color=INK, bold=False, align=PP_ALIGN.LEFT):
    tf = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines if isinstance(lines, list) else [lines]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(10)
        r = p.add_run()
        r.text = line
        style(r, size, color, bold)


def slide(title, source=None, notes=""):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    text(s, 0.7, 0.45, 12, 1.0, title, 34, INK, True)
    if source:
        text(s, 0.7, 6.8, 12, 0.5, source, 12, SUB)
    s.notes_slide.notes_text_frame.text = notes
    return s


def chart(s, kind, cats, values, x, y, w, h, highlight, fmt="General", labels=None, size=18):
    data = CategoryChartData()
    data.categories = cats
    data.add_series("值", values)
    c = s.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), data).chart
    c.has_legend = False
    c.has_title = False
    c.font.size, c.font.name = Pt(size), FONT
    va, ca = c.value_axis, c.category_axis
    va.visible = False
    va.has_major_gridlines = False
    va.minimum_scale = 0
    va.maximum_scale = max(values) * 1.22
    ca.format.line.color.rgb = GRAY
    if kind == XL_CHART_TYPE.BAR_CLUSTERED:
        ca.reverse_order = True
    plot = c.plots[0]
    plot.gap_width = 45
    plot.vary_by_categories = False
    ser = plot.series[0]
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = GRAY
    for i in highlight:
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = ACC
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format, dl.number_format_is_linked = fmt, False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size, dl.font.name = Pt(size), FONT
    if labels:
        for i, t in enumerate(labels):
            tf = ser.points[i].data_label.text_frame
            tf.text = t
            style(tf.paragraphs[0].runs[0], size, INK, i in highlight)
            ser.points[i].data_label.position = XL_LABEL_POSITION.OUTSIDE_END
    # 圖表內的中文字型（python-pptx 只設西文字型）
    for tag in ("a:defRPr", "a:rPr"):
        for rpr in c._chartSpace.iter(qn(tag)):
            ea = rpr.find(qn("a:ea"))
            if ea is None:
                ea = rpr.makeelement(qn("a:ea"), {})
                latin = rpr.find(qn("a:latin"))
                if latin is not None:
                    latin.addnext(ea)
                else:
                    rpr.append(ea)
            ea.set("typeface", FONT)


# 1 封面
s = prs.slides.add_slide(prs.slide_layouts[6])
text(s, 1.0, 2.2, 11.3, 1.2, "臺灣原創網路小說平台，該不該做？", 44, INK, True)
text(s, 1.0, 3.7, 11.3, 0.8, "小說偏好分析與原創小說平台決策", 24, SUB)
text(s, 1.0, 5.6, 11.3, 0.6, "譚揚勳　臺師大企管 117", 20, SUB)
s.notes_slide.notes_text_frame.text = "（約 15 秒）我想做一個臺灣人自己的原創網路小說平台。這份報告回答一個問題：該不該做，怎麼做。"

# 2 問題
s = slide("都說臺灣小說沒落，是真的嗎？", notes="（約 35 秒）動手前上網查，到處是「臺灣小說沒落」「讀者都跑去對岸」。照這些說法，做平台似乎不划算。可是這些話根據什麼，並不清楚。所以我用官方調查、創作者公開說法、平台頁面、商業資料和網路討論五種公開資料回頭查。")
for i, (head, body) in enumerate([("讀者", "用不用小說平台、付不付費"), ("創作者", "在不在意臺灣沒有自己的平台"), ("市場", "新平台能不能損益兩平")]):
    x = 0.7 + i * 4.1
    box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(2.3), Inches(3.8), Inches(2.7))
    box.fill.solid()
    box.fill.fore_color.rgb = PALE
    box.line.fill.background()
    text(s, x + 0.25, 2.65, 3.3, 0.8, head, 32, ACC, True)
    text(s, x + 0.25, 3.65, 3.3, 1.2, body, 22)

# 3 讀者
s = slide("用過小說平台的人只占 7.3%，但較常付費", "資料：文策院 2025 年臺灣文化內容消費趨勢調查，網路樣本、未加權。付費勝算比由邏輯迴歸估計。",
          "（約 45 秒）官方調查沒有網路小說這一類，所以我用「用過小說相關平台」當代理。兩千位受訪者中，讀電子圖書的有 694 人，用過小說平台的只有 146 人，7.3%。人數不多，但控制性別、年齡、收入後，這群人有付費的勝算是其他電子圖書讀者的 1.78 倍。新平台要爭取的是他們。")
chart(s, XL_CHART_TYPE.BAR_CLUSTERED, ["全體受訪者", "電子圖書讀者", "用過小說平台"], (2000, 694, 146), 0.7, 1.8, 8.3, 4.7, [2],
      labels=["2,000 人", "694 人", "146 人"])
text(s, 9.5, 2.9, 3.3, 1.2, "1.78 倍", 54, ACC, True)
text(s, 9.5, 4.2, 3.3, 1.5, ["付費勝算", "（相較未用過者）"], 20, SUB)

# 4 創作者
s = slide("29 位創作者，沒有一位談缺本土平台", "資料：創作者公開發表的說法，至多 29 位，每位可談多個主題；自願發言，有自選偏誤。",
          "（約 45 秒）我原本以為創作者會抱怨臺灣沒有好平台。蒐集 29 位的公開說法，他們談出版機會、讀者少、稿酬、盜文，明確說臺灣缺本土平台的是零位。這不代表他們不在意，而是我沒有看到支持這個前提的證據。")
chart(s, XL_CHART_TYPE.BAR_CLUSTERED, ["出版與簽約機會", "讀者規模與流量", "稿酬與收益", "跨平台經營", "盜文", "臺灣缺本土平台"], (14, 12, 12, 12, 7, 0), 0.7, 1.7, 8.8, 4.9, [5],
      labels=["14", "12", "12", "12", "7", "0"])
text(s, 9.9, 2.8, 3.0, 1.4, "0 / 29", 60, ACC, True)

# 5 網路討論
s = slide("網路上表態的人，只有 14% 期待臺灣平台", "資料：PTT 嚴格相關留言中提到平台的 105 則，其中表態 58 則；歸類為 AI 初分、單一判讀。",
          "（約 40 秒）PTT 上提到臺灣平台並表態的 58 則裡，期待或支持的只有 8 則。比較多的是：平台早就有了，只是沒人看；或者缺平台根本不是主因。所以問題在人、曝光和品質，再做一個功能相同的平台解決不了。")
chart(s, XL_CHART_TYPE.BAR_CLUSTERED, ["期待或支持", "平台已有但沒人看、不夠好", "缺平台不是主因或不看好"], (8, 31, 19), 0.7, 1.9, 11.8, 4.4, [0],
      labels=["8 則（14%）", "31 則（53%）", "19 則（33%）"])

# 6 市場
s = slide("市場約 7.4 億元，但高低情境相差約 40 倍", "推估：人口 × 小說平台使用者占比 × 每月消費 × 12 × 校正係數 × 網路小說占比；後兩項為假設。",
          "（約 45 秒）網路小說市場沒有任何官方數字，我從人口一層層往下推。中情境一年約 7.4 億元，但低情境不到 1 億、高情境 37 億。差距主要來自兩個沒有資料的假設。所以這個數字只能判斷量級，也告訴我們下一步該去驗證什麼。")
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, ["低情境", "中情境", "高情境"], (0.9, 7.4, 36.9), 1.6, 1.7, 10.1, 4.9, [1],
      labels=["0.9 億元", "7.4 億元", "36.9 億元"], size=22)

# 7 損益兩平
s = slide("成本愈大，需要拿下的市場愈多", "中需求情境（市場 7.4 億元）。固定成本：勞動部薪資加假設編制與雲端、行銷費用；抽成 30% 扣金流 2.75%。假設新平台能取得 5%。",
          "（約 50 秒）損益兩平要拿下多少市場？成本用勞動部薪資推估。3 人的精簡團隊一年約 406 萬，拿下 2% 就打平。7 人的基準團隊 945 萬，要 4.7%，幾乎貼著我假設能拿到的 5%。15 人要 10.3%，很難。低需求情境下，連基準成本都要拿下四成。")
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, ["精簡 3 人\n406 萬／年", "基準 7 人\n945 萬／年", "擴大 15 人\n2,093 萬／年"], (2.0, 4.7, 10.3), 0.7, 1.8, 9.4, 4.8, [0],
      labels=["2.0%", "4.7%", "10.3%"], size=20)
text(s, 10.4, 2.6, 2.6, 0.9, "5%", 54, ACC, True)
text(s, 10.4, 3.7, 2.6, 1.8, "假設新平台能取得的市場比例", 20, SUB)

# 8 建議
s = slide("先驗證，再做 3 人的窄題材原型", "門檻由損益兩平倒推；願意者一成實際付費與 3 年打平為假設。",
          "（約 45 秒）我的建議是有條件、分階段進入。門檻不是隨意訂的：精簡團隊要打平約需 1.6 萬名付費者，我由這個數字倒推。先訪談創作者、對讀者做問卷；通過才做 3 人原型，半年要有約 1,800 名付費者，才追得上 3 年打平；之後用實際數字決定要不要擴大。")
steps = [("1　輕量驗證", "1 至 2 個月", ["訪談找創作者轉換條件", "讀者付費意願須高於 14%"]),
         ("2　窄題材原型", "6 個月內，3 人", ["愛情、推理、奇幻擇一二", "半年付費者約 1,800 人"]),
         ("3　擴大", "前兩階段通過", ["以實際數字重算", "3 年內可打平才擴大"])]
for i, (head, when, items) in enumerate(steps):
    x = 0.7 + i * 4.1
    box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.9), Inches(3.8), Inches(3.5))
    box.fill.solid()
    box.fill.fore_color.rgb = PALE
    box.line.fill.background()
    text(s, x + 0.2, 2.1, 3.4, 0.7, head, 28, ACC if i == 0 else INK, True)
    text(s, x + 0.2, 2.95, 3.4, 0.5, when, 18, SUB)
    text(s, x + 0.2, 3.75, 3.5, 1.5, items, 19)
text(s, 0.7, 5.8, 12, 0.7, "停止條件：找不到轉換條件、付費意願不足、需求落在低情境，任一成立即停", 20, INK, True)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
if os.path.exists(OUT) and "--force" not in sys.argv:
    print("已存在，未覆蓋：", OUT)
else:
    prs.save(OUT)
    print("輸出", OUT)
