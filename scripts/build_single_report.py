"""產生「單頁連續捲動」的 HTML 報告（Quarto website 專案，外觀仿 book：左側可展開的章節清單、點擊跳到該章或小節、右側本頁目錄）。
專案就在原本的 report/ 資料夾，輸出仍是 report/_output/index.html。
各章 .qmd（report/*.qmd）是內容來源；本腳本把它們合併成 report/main.qmd（產物，不進 git），
並依章節與小節產生 report/_quarto.yml（含左側巢狀章節清單）。
搜尋：Quarto 內建搜尋在直接開檔案（file://）時無法使用，所以關閉它，改由 report/reveal.html 內的腳本提供離線搜尋。
用法：python scripts/build_single_report.py　（scripts/render_report.ps1 渲染前會自動執行）
"""
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "report")
ORDER = ["index.qmd", "01-motivation.qmd", "02-data-methods.qmd", "03-readers.qmd", "04-creators.qmd", "05-platforms.qmd",
         "06-business.qmd", "07-discussion.qmd", "08-integration.qmd", "09-recommendation.qmd", "10-limits.qmd", "appendix.qmd"]

HEAD = """---
title: "小說偏好分析與原創小說平台決策"
subtitle: "譚揚勳（臺師大企管 117）"
date: today
---

<!-- 本檔由 scripts/build_single_report.py 自動產生，請修改 report/ 的各章 .qmd，不要直接改這裡。 -->

"""

H2 = re.compile(r"^## ([^\n{]*?)[ \t]*$", re.M)


def number_h2(body, cid, numbered, chapter_no):
    """替每個 ## 小節加上固定 id（chNN-sK），回傳新內文與小節清單 [(顯示文字, id)]。"""
    subs = []
    k = [0]

    def rep(m):
        k[0] += 1
        sid = f"{cid}-s{k[0]}"
        label = f"{chapter_no}.{k[0]}　{m.group(1)}" if numbered else m.group(1)
        subs.append((label, sid))
        return f"## {m.group(1)} {{#{sid}{'' if numbered else ' .unnumbered'}}}"

    return H2.sub(rep, body), subs


parts = [HEAD]
sidebar = []  # (顯示文字, id, [(小節文字, 小節 id)])
n = 0
for name in ORDER:
    text = open(os.path.join(REPORT, name), encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if name == "index.qmd":
        text = re.sub(r"^# 摘要 \{\.unnumbered\}", "# 摘要 {.unnumbered #ch00}", text, count=1, flags=re.M)
        text, subs = number_h2(text, "ch00", False, 0)
        parts.append(text.rstrip() + "\n\n")
        sidebar.append(("摘要", "ch00", subs))
        continue
    title = re.search(r'^title:\s*"?(.*?)"?\s*$', m.group(1), re.M).group(1)
    body = m.group(2).lstrip("\n")
    if name == "appendix.qmd":
        body, subs = number_h2(body, "chA", False, 0)
        parts.append(f"# 附錄　{title} {{.unnumbered #chA}}\n\n{body.rstrip()}\n\n")
        sidebar.append((f"附錄　{title}", "chA", subs))
    else:
        n += 1
        cid = f"ch{n:02d}"
        body, subs = number_h2(body, cid, True, n)
        parts.append(f"# {title} {{#{cid}}}\n\n{body.rstrip()}\n\n")
        sidebar.append((f"{n}　{title}", cid, subs))

# 每章結尾加「上一章｜下一章」按鈕（錨點跳轉，不換頁）
chunks = parts[1:]
for i, (label, cid, subs) in enumerate(sidebar):
    nav = ["::: {.chapter-nav}"]
    if i > 0:
        pl, pc, _ = sidebar[i - 1]
        nav.append(f"::: {{.nav-prev}}\n[← 上一章：{pl.replace('　', ' ')}](#{pc})\n:::")
    if i < len(sidebar) - 1:
        nl, nc, _ = sidebar[i + 1]
        nav.append(f"::: {{.nav-next}}\n[下一章：{nl.replace('　', ' ')} →](#{nc})\n:::")
    nav.append(":::")
    chunks[i] = chunks[i].rstrip() + "\n\n" + "\n".join(nav) + "\n\n"
open(os.path.join(REPORT, "main.qmd"), "w", encoding="utf-8", newline="\n").write(HEAD + "".join(chunks))

lines = []
for label, cid, subs in sidebar:
    if subs:
        lines.append(f'      - section: "{label}"\n        href: index.html#{cid}\n        contents:')
        for sl, sid in subs:
            lines.append(f'          - text: "{sl}"\n            href: index.html#{sid}')
    else:
        lines.append(f'      - text: "{label}"\n        href: index.html#{cid}')
contents = "\n".join(lines)
yml = f"""# 本檔由 scripts/build_single_report.py 依章節自動產生（左側章節清單）；其餘設定請改 scripts/build_single_report.py 內的範本。
project:
  type: website
  output-dir: _output
  render:
    - main.qmd

website:
  title: "小說偏好分析與原創小說平台決策"
  sidebar:
    style: docked
    search: false          # 內建搜尋在 file:// 無法使用，改用 reveal.html 內的離線搜尋
    collapse-level: 1
    header: "譚揚勳（臺師大企管 117）"
    contents:
{contents}

lang: zh-Hant
language: _language-zh-Hant.yml
number-sections: true

format:
  html:
    output-file: index.html
    theme: [cosmo, custom.scss]
    toc: true
    toc-depth: 2
    toc-title: "本頁目錄"
    toc-expand: true
    include-in-header: reveal.html
    smooth-scroll: true

jupyter: python3
execute:
  echo: false
  warning: false
"""
open(os.path.join(REPORT, "_quarto.yml"), "w", encoding="utf-8", newline="\n").write(yml)
print(f"已產生 report/main.qmd 與 report/_quarto.yml（{len(ORDER)} 個檔案合併，側邊欄 {len(sidebar)} 章、{sum(len(s[2]) for s in sidebar)} 個小節）")
