"""產生「單頁連續捲動」的 HTML 版報告（外觀仿 Quarto book：左側章節清單、點擊跳到該章、右側本頁目錄）。
各章 .qmd（report/*.qmd）仍是唯一的內容來源；DOCX、PDF 仍由 report/ 的 book 專案渲染，格式不變。
本腳本把各章合併成 report/single/index.qmd，產生側邊欄清單 report/single/_quarto.yml，並複製圖片與樣式檔。
report/single/ 整個資料夾是產物，不進 git，不要直接修改。
用法：python scripts/build_single_report.py　（scripts/render_report.ps1 渲染 html 時會先執行它）
"""
import os
import re
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "report")
OUT = os.path.join(REPORT, "single")
ORDER = ["index.qmd", "01-motivation.qmd", "02-data-methods.qmd", "03-readers.qmd", "04-creators.qmd", "05-platforms.qmd",
         "06-business.qmd", "07-discussion.qmd", "08-integration.qmd", "09-recommendation.qmd", "10-limits.qmd", "appendix.qmd"]
os.makedirs(OUT, exist_ok=True)

HEAD = """---
title: "小說偏好分析與原創小說平台決策"
subtitle: "譚揚勳（臺師大企管 117）"
date: today
---

<!-- 本檔由 scripts/build_single_report.py 自動產生，請修改 report/ 的各章 .qmd，不要直接改這裡。 -->

"""

UNNUM = re.compile(r"^(## [^\n{]*?)[ \t]*$", re.M)
parts = [HEAD]
sidebar = []
n = 0
for name in ORDER:
    text = open(os.path.join(REPORT, name), encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if name == "index.qmd":
        text = UNNUM.sub(r"\1 {.unnumbered}", text)
        text = re.sub(r"^# 摘要 \{\.unnumbered\}", "# 摘要 {.unnumbered #ch00}", text, count=1, flags=re.M)
        parts.append(text.rstrip() + "\n\n")
        sidebar.append(("摘要", "ch00"))
        continue
    title = re.search(r'^title:\s*"?(.*?)"?\s*$', m.group(1), re.M).group(1)
    body = m.group(2).lstrip("\n")
    if name == "appendix.qmd":
        body = UNNUM.sub(r"\1 {.unnumbered}", body)
        parts.append(f"# 附錄　{title} {{.unnumbered #chA}}\n\n{body.rstrip()}\n\n")
        sidebar.append((f"附錄　{title}", "chA"))
    else:
        n += 1
        cid = f"ch{n:02d}"
        parts.append(f"# {title} {{#{cid}}}\n\n{body.rstrip()}\n\n")
        sidebar.append((f"{n}　{title}", cid))

open(os.path.join(OUT, "index.qmd"), "w", encoding="utf-8", newline="\n").write("".join(parts))

contents = "\n".join(f'      - text: "{t}"\n        href: index.html#{i}' for t, i in sidebar)
yml = f"""project:
  type: website
  output-dir: _output

website:
  title: "小說偏好分析與原創小說平台決策"
  sidebar:
    style: docked
    search: true
    contents:
{contents}

lang: zh-Hant
language: _language-zh-Hant.yml
number-sections: true

format:
  html:
    theme: [cosmo, custom.scss]
    toc: true
    toc-depth: 2
    toc-title: "本頁目錄"
    include-in-header: reveal.html
    smooth-scroll: true

jupyter: python3
execute:
  echo: false
  warning: false
"""
open(os.path.join(OUT, "_quarto.yml"), "w", encoding="utf-8", newline="\n").write(yml)

# 複製圖片與樣式檔（單頁專案是獨立資料夾，需要自己的一份）
for f in ("custom.scss", "reveal.html", "_language-zh-Hant.yml"):
    shutil.copy2(os.path.join(REPORT, f), os.path.join(OUT, f))
fig_src, fig_dst = os.path.join(REPORT, "figures"), os.path.join(OUT, "figures")
os.makedirs(fig_dst, exist_ok=True)
for f in os.listdir(fig_src):
    shutil.copy2(os.path.join(fig_src, f), os.path.join(fig_dst, f))
print(f"已產生 {OUT}（{len(ORDER)} 個檔案合併，側邊欄 {len(sidebar)} 項）")
