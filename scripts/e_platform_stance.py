"""面向 E：從網路討論推測「在不在意有沒有臺灣平台」（自建指標，AI 判讀）。
範圍：PTT 嚴格相關留言中提到「平台」的 105 則（已去除引述）。每則依整句意思歸入一類（單一判讀者：AI，未經第二人核對）：
  S1 期待或支持臺灣平台　　　　　S2 認為平台存在但沒人看、不夠好、作者外流（問題不在「沒有平台」）
  S3 質疑缺平台是主因，或不看好新建　S4 談營運障礙（封鎖、金流、審查、政治、盜版、外匯）　S5 其他、離題或無法判斷
意見相關的是 S1、S2、S3；S4 談「中國作者與讀者」這條路能不能走，不直接表態在不在意。
輸出：data_processed/e_platform_stance.csv（本機）、面向/E_網路討論/E_對臺灣平台的態度_20261130.md、report/figures/fig12_stance.png
"""
import collections
import csv
import json
import os
import re
import sys

import pandas as pd
from plotnine import aes, coord_flip, element_text, geom_col, geom_text, ggplot, labs, scale_fill_identity, scale_y_continuous, theme

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from fig_style import ACCENT, GRAY, MAIN, theme_report  # noqa: E402


def P(*a):
    return os.path.join(ROOT, *a)


CODES = ("S4 S4 S4 S4 S4 S3 S4 S4 S3 S5 S2 S2 S4 S4 S3 S4 S4 S5 S3 S3 "
         "S4 S3 S2 S3 S2 S3 S3 S5 S4 S4 S3 S3 S4 S5 S5 S5 S5 S1 S3 S1 "
         "S1 S5 S1 S5 S2 S3 S5 S4 S2 S2 S1 S4 S1 S2 S2 S5 S2 S2 S4 S2 "
         "S4 S2 S2 S1 S2 S3 S2 S2 S2 S3 S2 S2 S2 S2 S5 S3 S4 S5 S4 S5 "
         "S2 S2 S2 S2 S2 S4 S5 S5 S2 S1 S5 S5 S3 S5 S5 S5 S3 S3 S5 S2 "
         "S2 S2 S5 S5 S5").split()
assert len(CODES) == 105, len(CODES)

rows = list(csv.DictReader(open(P("data_processed", "ptt_comments.csv"), encoding="utf-8-sig")))
fp = list(csv.DictReader(open(P("data_processed", "e_coding_firstpass.csv"), encoding="utf-8-sig")))
QUOTE = ("：", ":", "※", ">", "--")


def clean(t):
    ls = [l for l in t.split("\n") if not l.lstrip().startswith(QUOTE)]
    return re.sub(r"https?://\S+", " ", " ".join(ls)).strip()


sel = [(i, clean(r["text"])) for i, (r, f) in enumerate(zip(rows, fp)) if f["relevant_firstpass"] == "Y" and "平台" in r["text"]]
sel = [(i, t) for i, t in sel if t]
assert len(sel) == len(CODES), (len(sel), len(CODES))

out = []
for (i, t), c in zip(sel, CODES):
    r = rows[i]
    out.append({"列號": i, "討論串": r["thread_key"].split("|", 1)[1][:30], "年": r["thread_date"][:4], "代碼": c, "前 40 字": t[:40].replace("\n", " ")})
pd.DataFrame(out).to_csv(P("data_processed", "e_platform_stance.csv"), index=False, encoding="utf-8-sig")

cnt = collections.Counter(CODES)
NAME = {"S1": "期待或支持臺灣平台", "S2": "平台存在但沒人看、不夠好", "S3": "質疑缺平台是主因或不看好新建", "S4": "談營運障礙", "S5": "其他或無法判斷"}
opin = cnt["S1"] + cnt["S2"] + cnt["S3"]
thr = collections.Counter(o["討論串"] for o in out)
top_thr = thr.most_common(1)[0]
d = pd.DataFrame([{"類": NAME[k], "則": cnt[k], "fill": (ACCENT if k == "S1" else MAIN if k in ("S2", "S3") else GRAY)} for k in ("S1", "S2", "S3", "S4", "S5")])
d["類"] = pd.Categorical(d["類"], categories=list(d["類"])[::-1], ordered=True)
d["標"] = d.apply(lambda r: f"{r['則']} 則（{r['則'] / len(CODES):.0%}）", axis=1)
p = (ggplot(d, aes("類", "則", fill="fill")) + geom_col(width=0.7) + scale_fill_identity() + geom_text(aes(label="標"), ha="left", nudge_y=0.8, size=9)
     + coord_flip() + scale_y_continuous(expand=(0, 0, 0.2, 0))
     + labs(title=f"圖 12　PTT 討論對「臺灣平台」的態度（提到平台的 {len(CODES)} 則；AI 判讀）", x="", y="留言數",
            caption=f"橘色為「期待或支持」，藍色為對「缺平台」前提的其他看法。表態的 S1–S3 共 {opin} 則，其中 S1 占 {cnt['S1'] / opin:.0%}。" + chr(10) + "單一判讀者（AI），未經第二人核對；PTT 留言者不等於創作者；同一討論串的留言不獨立。")
     + theme_report((10, 4.4)) + theme(plot_caption=element_text(size=8, ha="left", linespacing=1.6, margin={"t": 10})))
p.save(P("report", "figures", "fig12_stance.png"), dpi=160, verbose=False)

md = f"""# E　PTT 討論對「臺灣平台」的態度（推估，2026-11-30）

範圍：嚴格相關留言中提到「平台」的 {len(CODES)} 則（去除引述）。每則依整句意思歸類，單一判讀者（AI），未經第二人核對。逐則表在 `data_processed/e_platform_stance.csv`（本機）。

| 類別 | 說明 | 則數 | 占 {len(CODES)} 則 |
|---|---|---|---|
""" + "\n".join(f"| {k} | {NAME[k]} | {cnt[k]} | {cnt[k] / len(CODES):.0%} |" for k in ("S1", "S2", "S3", "S4", "S5")) + f"""

- 表態的 S1、S2、S3 共 {opin} 則：期待或支持 {cnt['S1'] / opin:.0%}，認為平台存在但沒人看或不夠好 {cnt['S2'] / opin:.0%}，質疑缺平台是主因或不看好新建 {cnt['S3'] / opin:.0%}。
- 單一討論串最多占 {top_thr[1]} 則（{top_thr[0]}）。

## 推測的方式與限制
- 「在不在意有沒有臺灣平台」沒有人直接被問，所以用留言怎麼談平台來推測；這是推估，不是調查結果。
- 發言者是 PTT 板友，包含讀者與少數創作者，不能當作創作者的態度。
- 判讀由單一判讀者完成，沒有計算一致性；逐則表可由研究者逐筆核對。
"""
open(P("面向", "E_網路討論", "E_對臺灣平台的態度_20261130.md"), "w", encoding="utf-8").write(md)
print(md)
