"""面向 E：Dcard 的期待發言，併入期待圖（2026-12-13，AI 讀可見內容判定、未核對）。

判準、分類與計分同 PTT（e_expectations_fine.py、e_engagement.py）。收合的回覆未展開。
原文節錄存於 data_raw/dcard/，不進版本控制；列號 900001 起，與 PTT 列號區隔。
具名創作者的 2 篇長文列在 e_creator_longform.py，不在此。
輸出：data_processed/e_expectations_dcard.csv、e_engagement_dcard.csv（本機）
"""
import json
import os
import re

import pandas as pd

from e_engagement_words import P8, P9, P10

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "data_processed")
ITEMS = {  # 編號: (符合的第 2 至 7 項, 期待)
    "D30a": ("2457", ["有足夠多的讀者", "讀者回饋與互動"]),
    "D30b": ("457", ["介面好用、註冊容易、少廣告", "有足夠多的讀者"]),
    "D30c": ("45", ["讀者回饋與互動"]),
    "D07a": ("245", ["有足夠多的讀者", "讀者回饋與互動"]),
    "D07b": ("246", ["讀者回饋與互動"]),
    "D32": ("24", ["介面好用、註冊容易、少廣告", "作品數量多"]),
    "D27": ("4", ["題材多元"]),
    "D02": ("245", ["作品品質好"]),
    "D01": ("45", ["作品有曝光、被宣傳", "介面好用、註冊容易、少廣告", "制度與排名透明", "持續改版、不擺爛"]),
}


def read_all(name):
    """PTT 的結果加上 Dcard 的對應檔（name 為 e_expectations_fine.csv 或 e_engagement.csv）。"""
    extra = {"e_expectations_fine.csv": "e_expectations_dcard.csv", "e_engagement.csv": "e_engagement_dcard.csv"}[name]
    return pd.concat([pd.read_csv(os.path.join(P, f), encoding="utf-8-sig") for f in (name, extra)], ignore_index=True)


if __name__ == "__main__":
    text = json.load(open(os.path.join(ROOT, "data_raw", "dcard", "dcard_expect_20261213.json"), encoding="utf-8"))
    big = pd.read_csv(os.path.join(P, "e_expectations_fine.csv"), encoding="utf-8-sig").drop_duplicates("期待").set_index("期待")["大類"]
    ex, sc = [], []
    for n, (key, (items, wants)) in enumerate(ITEMS.items()):
        i, s = 900001 + n, re.sub(r"\s+", "", text[key])
        level = "短" if len(s) <= 40 else "長"
        extra = sum(bool(re.search(p, s)) for p in (P8, P9, P10)) if level == "短" else sum(k in items for k in "567")
        hits = 1 + sum(k in items for k in "234") + extra
        sc.append({"列號": i, "字數": len(s), "組": level, "符合項": hits, "分數": 1 + (hits - 1) * 1.5})
        ex += [{"列號": i, "大類": big[w], "期待": w, "臺灣": True, "討論串": f"Dcard|{key[:3]}"} for w in wants]
    pd.DataFrame(ex).to_csv(os.path.join(P, "e_expectations_dcard.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(sc).to_csv(os.path.join(P, "e_engagement_dcard.csv"), index=False, encoding="utf-8-sig")
    d = pd.DataFrame(sc)
    print(len(d), "則", d["組"].value_counts().to_dict(), "分數", d["分數"].tolist())
