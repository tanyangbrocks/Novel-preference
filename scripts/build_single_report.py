"""產生「單頁連續捲動」的 HTML 報告（Quarto website 專案，外觀仿 book：左側章節清單、點擊跳到該章、右側本頁目錄）。
專案就在原本的 report/ 資料夾，輸出仍是 report/_output/index.html。
各章 .qmd（report/*.qmd）是內容來源；本腳本把它們合併成 report/main.qmd（產物，不進 git），
並依章節產生 report/_quarto.yml（含左側章節清單）。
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

open(os.path.join(REPORT, "main.qmd"), "w", encoding="utf-8", newline="\n").write("".join(parts))

contents = "\n".join(f'      - text: "{t}"\n        href: index.html#{i}' for t, i in sidebar)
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
    search: true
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
    include-in-header: reveal.html
    smooth-scroll: true

jupyter: python3
execute:
  echo: false
  warning: false
"""
open(os.path.join(REPORT, "_quarto.yml"), "w", encoding="utf-8", newline="\n").write(yml)
print(f"已產生 report/main.qmd 與 report/_quarto.yml（{len(ORDER)} 個檔案合併，側邊欄 {len(sidebar)} 項）")
