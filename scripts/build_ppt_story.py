"""有主線的上台簡報（v0.8）：主線 11 張，每張一個結論、一張報告原圖、一句承接；之後附備用圖。
圖全部取自 report/figures（與報告圖號一致），講稿放在備忘稿，並輸出 簡報/講稿大綱.md。
數字出自報告第 3、4、5、6、7、9 章；改報告數字時要同步改本檔。
輸出：簡報/期末上台簡報_v0.8.pptx（已存在時加 --force 才覆蓋）、簡報/講稿大綱.md。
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
OUT = os.path.join(ROOT, "簡報", "期末上台簡報_v0.8.pptx")
NOTE = os.path.join(ROOT, "簡報", "講稿大綱.md")
FONT = "Microsoft JhengHei"
INK, SUB, ACC = RGBColor(0x1A, 0x1A, 0x1A), RGBColor(0x66, 0x66, 0x66), RGBColor(0xD9, 0x6C, 0x2C)

# (標題＝這張圖的結論, 圖檔, 圖號與章, 講稿, 銜接到下一張)
MAIN = [
    ("都說臺灣小說沒落，所以不該做？", None, "",
     "我想做臺灣人自己的原創網路小說平台，但身邊都說臺灣小說沒落、讀者跑去對岸、臺灣缺好平台。這份報告想查：這些說法有多少根據。我用官方調查、創作者的公開說法、平台頁面、商業資料和網路討論五種公開資料來回答。",
     "先看讀者：真的沒人讀嗎？"),
    ("用過小說平台的人只占 7.3%", "pro_readers.png", "圖 1・第 3 章",
     "官方調查沒有網路小說這一類，我用「用過小說相關平台」當代理。兩千位受訪者裡，讀電子圖書的占 34.7%，用過小說平台的只有 7.3%。使用基礎確實不大。",
     "人數少，但這群人是什麼樣的人？"),
    ("用過小說平台的人，付費勝算是 1.78 倍", "pro_logit.png", "圖 2・第 3 章",
     "邏輯迴歸顯示，性別、年齡、收入幾乎辨識不出誰用小說平台，但控制這些之後，用過小說平台的人付費的勝算是其他電子圖書讀者的 1.78 倍。人少，但肯付費，是早期該爭取的對象。",
     "讀者看完了，寫的人怎麼看？"),
    ("29 位創作者，沒有一位談缺本土平台", "pro_creators.png", "圖 3・第 4 章",
     "我原本以為創作者會抱怨臺灣沒有好平台。蒐集 29 位的公開說法，他們談出版機會、讀者少、稿酬、盜文，明確說臺灣缺本土平台的是零位。",
     "創作者沒說，那網路上的人怎麼說？"),
    ("討論把原因歸給產業與通路，少怪作者", "fig6_discussion.png", "圖 10・第 7 章",
     "PTT 相關留言 340 則，原因談得最多的是平台經營與曝光、中國平台的磁吸，其次是出版社與產業鏈、付費金流，作品品質只有 34 則。大家說的沒落，主要是結構問題。",
     "那他們期待有新的臺灣平台嗎？"),
    ("表態的人裡，只有 14% 期待臺灣平台", "pro_stance.png", "圖 16・第 7 章",
     "提到臺灣平台的 105 則留言，表態的有 58 則，期待或支持的只有 8 則，也就是 14%。多數人說平台早就有了，只是沒人看。",
     "既然平台已經有了，它們缺功能嗎？"),
    ("功能大多具備，分潤多半查不到", "fig3_platforms.png", "圖 4・第 5 章",
     "我逐項查 14 個平台的官方頁面。KadoKado、鏡文學、CxC 的基本功能大致具備，POPO 因官網維護查不到。差別在分潤：臺灣平台中只有 KadoKado 明列作者分成。所以功能不是進入的理由，透明度才可能是。",
     "前提不成立，那新平台還有機會嗎？先看市場有多大。"),
    ("市場約 8 億元，但不確定性很大", "pro_montecarlo.png", "圖 8・第 6 章",
     "網路小說沒有專項市場數字，我從人口一層層推。蒙地卡羅抽樣五萬次，中位數 8.1 億元，90% 區間是 4.0 到 14.7 億元。區間大，是因為校正係數和網路小說占比沒有資料。",
     "市場有這麼大，新平台要拿下多少才不虧？"),
    ("成本愈大，要拿下的市場愈多", "pro_breakeven.png", "圖 17・第 9 章",
     "固定成本用勞動部薪資加假設的編制推估。三人的精簡團隊一年約 406 萬，拿下市場的 2.0% 就打平；七人的基準團隊 945 萬，要 4.7%；十五人要 10.3%。我假設能拿到 5%，所以基準規模幾乎貼線。",
     "所以從小規模開始，那過關的標準是什麼？"),
    ("3 年打平，半年約需 1,800 名付費者", "pro_bass.png", "圖 19・第 9 章",
     "精簡規模要打平需要約 16,320 名付費者。依擴散模型倒推，想在 3 年達到，半年時應有約 1,776 人，這就是原型階段的過關門檻。門檻是由損益兩平算出來的，不是隨意設的。",
     "把這些放在一起，我的建議是——"),
]
FINAL = ("建議：先驗證，再做 3 人的窄題材原型",
         ["1　輕量驗證（1 至 2 個月）：訪談創作者找轉換條件，讀者問卷付費意願須高於 14%",
          "2　窄題材原型（6 個月）：公開分潤、先補貼作者，半年付費者約 1,800 人",
          "3　擴大：以實際數字重算，3 年內可打平才投入",
          "停止條件：找不到轉換條件、付費意願不足、需求落在低情境"],
         "回到一開始的問題：缺的不是平台，是讀者、曝光與透明的分潤。臺灣原創平台值得做，但要小規模、分階段、先驗證。每一關的門檻都由損益兩平倒推，成本與機率是假設，所以結論附帶條件。")
BACKUP = [
    ("平台的角色與金流", "fig4_business.png", "圖 5・第 6 章", "被問到錢怎麼流時用。"),
    ("市場推估的三種情境", "fig11_market.png", "圖 6・第 6 章", "被問到市場怎麼推時用：TAM、SAM、SOM 與低中高情境。"),
    ("哪個假設最影響市場規模", "pro_tornado.png", "圖 7・第 6 章", "被問到為什麼區間這麼大時用：校正係數與網路小說占比。"),
    ("討論集中在 2020 到 2022 年", "pro_reason_year.png", "圖 9・第 7 章", "被問到討論是否是趨勢時用：2021 年高峰主要來自單一討論串。"),
    ("相關留言的關鍵詞", "pro_keyness.png", "附錄", "被問到文字分析方法時用：G² 比較相關與其餘留言的用詞。"),
    ("各討論串的特有詞", "pro_tfidf.png", "附錄", "被問到文字分析方法時用：TF-IDF。"),
    ("高頻詞的共現", "pro_cooc_heat.png", "附錄", "被問到詞與詞的關係時用。"),
    ("主題模型", "pro_topics.png", "附錄", "被問到自動分群時用：邊界模糊，未用於結論。"),
    ("詞典情緒分析", "pro_sentiment.png", "附錄", "被問到為什麼沒用情緒分析時用：與立場方向一致僅 19／37。"),
    ("情境機率與期望淨額", "pro_ev_heat.png", "圖 18・第 9 章", "被問到決策樹與驗證價值時用。"),
]

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)


def text(slide, x, y, w, h, s, size, color=INK, bold=False):
    tf = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    tf.word_wrap = True
    for i, line in enumerate(s if isinstance(s, list) else [s]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(8)
        r = p.add_run()
        r.text = line
        f = r.font
        f.size, f.bold, f.name = Pt(size), bold, FONT
        f.color.rgb = color
        rpr = r._r.get_or_add_rPr()
        ea = rpr.makeelement(qn("a:ea"), {})
        ea.set("typeface", FONT)
        rpr.append(ea)


def picture(slide, name, top=1.2, hmax=5.15):
    path = os.path.join(FIG, name)
    w, h = Image.open(path).size
    k = min(12.5 / w, hmax / h)
    slide.shapes.add_picture(path, Inches((13.333 - w * k) / 2), Inches(top), Inches(w * k), Inches(h * k))


def add(title, fig, tag, notes, nxt=None, backup=False):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    text(s, 0.55, 0.3, 12.2, 0.9, title, 30, INK, True)
    if fig:
        picture(s, fig)
    if tag:
        text(s, 0.55, 6.62, 6, 0.4, tag, 13, SUB)
    if nxt:
        text(s, 0.55, 6.95, 12.2, 0.4, "→ " + nxt, 17, ACC, True)
    s.notes_slide.notes_text_frame.text = notes + (f"\n\n【銜接】{nxt}" if nxt else "")
    return s


# 1 開場
first = MAIN[0]
s = prs.slides.add_slide(prs.slide_layouts[6])
text(s, 0.9, 1.7, 11.5, 1.2, "臺灣原創網路小說平台，該不該做？", 42, INK, True)
text(s, 0.9, 3.1, 11.5, 0.8, "小說偏好分析與原創小說平台決策　譚揚勳", 22, SUB)
text(s, 0.9, 4.5, 11.5, 1.6, ["都說臺灣小說沒落、讀者都跑去對岸、臺灣缺好平台。", "這些說法有多少根據？"], 26, INK)
text(s, 0.55, 6.95, 12.2, 0.4, "→ " + first[4], 17, ACC, True)
s.notes_slide.notes_text_frame.text = first[3] + f"\n\n【銜接】{first[4]}"

for title, fig, tag, notes, nxt in MAIN[1:]:
    add(title, fig, tag, notes, nxt)

# 建議
s = prs.slides.add_slide(prs.slide_layouts[6])
text(s, 0.55, 0.3, 12.2, 0.9, FINAL[0], 32, INK, True)
text(s, 0.8, 1.7, 11.8, 3.8, FINAL[1], 24, INK)
text(s, 0.55, 6.5, 12.2, 0.8, "門檻由損益兩平倒推；成本編制、願意者一成實際付費與 3 年打平為假設。", 14, SUB)
s.notes_slide.notes_text_frame.text = FINAL[2]

# 備用
s = prs.slides.add_slide(prs.slide_layouts[6])
text(s, 0.9, 3.0, 11.5, 1.2, "備用圖（被問到再用）", 40, INK, True)
for title, fig, tag, note in BACKUP:
    add(title, fig, tag, note)

if os.path.exists(OUT) and "--force" not in sys.argv:
    print("已存在，未覆蓋")
else:
    prs.save(OUT)
    print("輸出", OUT, len(prs.slides), "張")

lines = ["# 上台講稿大綱（v0.8）", "",
         "故事線：大家說臺灣小說沒落、缺平台 → 讀者少但肯付費 → 創作者與網路討論都不認為缺平台 → 平台功能已具備 → 那新平台做得起嗎（市場、成本、門檻）→ 建議。",
         "每張一個結論；括號內是報告的圖號與章。【銜接】是講完這張後接下一張的一句話。", ""]
for i, (title, fig, tag, notes, nxt) in enumerate(MAIN, 1):
    lines += [f"## {i}　{title}", f"圖：{tag or '無（開場）'}", "", notes, "", f"【銜接】{nxt}", ""]
lines += [f"## {len(MAIN) + 1}　{FINAL[0]}", ""] + FINAL[1] + ["", FINAL[2], "", "## 備用圖", ""]
lines += [f"- {t}（{g}）：{n}" for t, f, g, n in BACKUP]
open(NOTE, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("輸出", NOTE)
