"""把各章 .qmd 合併成 report/main.qmd（單頁連續捲動的報告；章節檔仍是唯一的內容來源，不要直接改 main.qmd）。
順序：index.qmd（摘要）、01–10 章、appendix.qmd（附錄）。
每個章節檔的 YAML title 會變成一個一級標題，內文的 ## 小節保持不變；摘要與附錄不編號。
用法：python scripts/build_single_report.py　（scripts/render_report.ps1 會自動先執行它）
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
author: "譚揚勳（臺師大企管 117）"
date: today
lang: zh-Hant
language: _language-zh-Hant.yml
number-sections: true
toc: true
toc-depth: 2
toc-title: "目錄"
format:
  html:
    output-file: index.html
    toc-location: left
---

<!-- 本檔由 scripts/build_single_report.py 自動產生，請修改各章 .qmd，不要直接改這裡。 -->

"""

UNNUM = re.compile(r"^(## [^\n{]*?)[ \t]*$", re.M)
parts = [HEAD]
for name in ORDER:
    text = open(os.path.join(REPORT, name), encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if m:
        title = re.search(r'^title:\s*"?(.*?)"?\s*$', m.group(1), re.M).group(1)
        body = m.group(2).lstrip("\n")
        if name == "appendix.qmd":
            heading = f"# 附錄　{title} {{.unnumbered}}"
            body = UNNUM.sub(r"\1 {.unnumbered}", body)  # 附錄底下的小節也不編號
        else:
            heading = f"# {title}"
        parts.append(f"{heading}\n\n{body.rstrip()}\n\n")
    else:
        text = UNNUM.sub(r"\1 {.unnumbered}", text)  # 摘要底下的小節也不編號
        parts.append(text.rstrip() + "\n\n")  # index.qmd 本身就以「# 摘要 {.unnumbered}」開頭

out = os.path.join(REPORT, "main.qmd")
open(out, "w", encoding="utf-8", newline="\n").write("".join(parts))
print(f"已產生 {out}（{len(ORDER)} 個檔案合併）")
