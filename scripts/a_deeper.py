"""面向 A 加深分析：選作品與選電子閱讀的理由、每月消費分布、平台重疊使用。

分組：電子圖書讀者 694 人中，用過任一小說相關平台者（使用者）與其他電子圖書讀者。
全部未加權、網路樣本，只描述關聯。理由題問的是出版作品或電子圖書，不限小說。
輸出：面向/A_讀者偏好與消費/A_加深分析_20261207.md、report/figures/a_reasons.png、a_overlap.png
"""
import math
import os

import pandas as pd
from plotnine import (aes, coord_flip, element_blank, element_text, geom_col, geom_line, geom_point,
                      geom_segment, geom_text, ggplot, labs, scale_color_manual, scale_x_discrete,
                      scale_y_continuous, theme, theme_minimal)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "report", "figures")
df = pd.read_pickle(os.path.join(ROOT, "data_processed", "raw_A_subset.pkl"))
lab = pd.read_csv(os.path.join(ROOT, "data_processed", "A_candidate_variables.csv"), encoding="utf-8-sig")
LABEL = dict(zip(lab.iloc[:, 0], lab.iloc[:, 1]))

plat = [c for c in df.columns if c.startswith("E22_C1_slice")]
NOVEL = [f"E22_C1_slice{i}" for i in (12, 16, 17, 39, 47, 52, 53, 54, 55, 56)]
ebook = df[plat].notna().any(axis=1)
e = df[ebook]
user = (e[[c for c in NOVEL if c in e]].fillna(0) == 1).any(axis=1)
TXT = ["# A　讀者資料加深分析（2026-12-07）", "",
       f"電子圖書讀者 {len(e)} 人：用過小說相關平台 {user.sum()} 人、其他 {len(e) - user.sum()} 人。未加權網路樣本，只描述關聯。", ""]


def short(c):
    s = LABEL[c].split(": ")[-1].strip()
    if s.startswith("C") and " - " in s:
        s = s.split(" - ", 1)[1]
    return s.split("（")[0].strip(" 　")


def compare(cols, title):
    sub = e[e[cols].notna().any(axis=1)]
    u = user[sub.index]
    n1, n0 = int(u.sum()), int((~u).sum())
    rows = []
    for c in cols:
        if "其他" in short(c) or "以上皆無" in short(c):
            continue
        x1, x0 = int((sub.loc[u, c] == 1).sum()), int((sub.loc[~u, c] == 1).sum())
        p1, p0, p = x1 / n1, x0 / n0, (x1 + x0) / (n1 + n0)
        se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n0))
        pv = math.erfc(abs(p1 - p0) / se / math.sqrt(2)) if se else 1.0
        rows.append({"理由": short(c), "使用者": p1, "其他": p0, "差": p1 - p0, "p": pv})
    t = pd.DataFrame(rows)
    # Benjamini-Hochberg
    t = t.sort_values("p").reset_index(drop=True)
    m = len(t)
    q = (t["p"] * m / (t.index + 1))[::-1].cummin()[::-1]
    t["q"] = q.clip(upper=1)
    k1 = (sub.loc[u, cols] == 1).sum(axis=1).mean()
    k0 = (sub.loc[~u, cols] == 1).sum(axis=1).mean()
    TXT.extend([f"## {title}（使用者 n={n1}，其他 n={n0}）",
                f"平均勾選項數：使用者 {k1:.1f}、其他 {k0:.1f}。",
                "| 理由 | 使用者 | 其他 | 差（百分點） | p | 校正後 q |", "|---|---|---|---|---|---|"])
    for r in t.sort_values("使用者", ascending=False).itertuples():
        TXT.append(f"| {r.理由} | {r.使用者:.1%} | {r.其他:.1%} | {r.差 * 100:+.1f} | {r.p:.3f} | {r.q:.3f} |")
    TXT.append("")
    return t, n1, n0


e19, _, _ = compare([c for c in df.columns if c.startswith("E19")], "閱讀出版作品的影響因素（E19）")
compare([c for c in df.columns if c.startswith("E15_C1")], "選擇電子閱讀圖書的原因（E15）")

# 理由圖：使用者前 10 名
top = e19.sort_values("使用者", ascending=False).head(10).copy()
order = list(top.sort_values("使用者")["理由"])
long = top.melt(id_vars="理由", value_vars=["使用者", "其他"], var_name="組", value_name="比例")
p = (ggplot(long, aes("理由", "比例"))
     + geom_segment(top, aes(x="理由", xend="理由", y="其他", yend="使用者"), color="#c9c9c9", size=2, inherit_aes=False)
     + geom_point(aes(color="組"), size=4)
     + scale_x_discrete(limits=order)
     + scale_y_continuous(labels=lambda v: [f"{a:.0%}" for a in v])
     + scale_color_manual(values={"使用者": "#d96c2c", "其他": "#8a8a86"}, breaks=["使用者", "其他"], labels=["小說平台使用者", "其他電子圖書讀者"])
     + coord_flip() + labs(x="", y="勾選比例", color="")
     + theme_minimal(base_family="Microsoft JhengHei", base_size=12)
     + theme(figure_size=(9, 5), legend_position="top", panel_grid_minor=element_blank()))
p.save(os.path.join(FIG, "a_reasons.png"), dpi=200, verbose=False)

# 消費分布
MID = {1: 0, 2: 50, 3: 150, 4: 250, 5: 350, 6: 450, 7: 550, 8: 650, 9: 750, 10: 850, 11: 950, 12: 1200}
code = e["E12ab_C2_slice"]
TXT.append("## 每月電子閱讀圖書消費分布")
TXT += ["| 組 | 人數 | 無付費 | 平均 | 中位數 | 付費者中位數 | 前 10% 占總額 |", "|---|---|---|---|---|---|---|"]
for name, mask in (("使用者", user), ("其他", ~user)):
    s = code[mask].map(MID).dropna()
    k = max(1, round(len(s) * 0.1))
    TXT.append(f"| {name} | {len(s)} | {(s == 0).mean():.1%} | {s.mean():.0f} | {s.median():.0f} | {s[s > 0].median():.0f} | {s.nlargest(k).sum() / s.sum():.0%} |")
TXT += ["", "最高組（1,001 元以上）的代表值改變時，使用者平均消費："]
for v in (1001, 1200, 2000):
    TXT.append(f"- {v:,} 元：{code[user].map({**MID, 12: v}).mean():.0f} 元")
TXT.append(f"- 使用者中選最高組：{int((code[user] == 12).sum())} 人")
TXT.append("")

# 平台重疊
others = [c for c in plat if not any(w in LABEL.get(c, "") for w in ("其他",))]
nov = e[[c for c in NOVEL if c in e]].fillna(0).eq(1).sum(axis=1)
allp = e[others].fillna(0).eq(1).sum(axis=1)
TXT.append("## 平台重疊使用")
TXT.append(f"- 全部電子書平台平均使用數：使用者 {allp[user].mean():.1f}（中位數 {allp[user].median():.0f}）、其他 {allp[~user].mean():.1f}（中位數 {allp[~user].median():.0f}）")
TXT.append(f"- 使用者中只用 1 個小說相關平台：{(nov[user] == 1).mean():.1%}；2 個以上：{(nov[user] >= 2).mean():.1%}")
nonnov = [c for c in others if c not in NOVEL]
TXT.append(f"- 使用者同時用其他電子書平台：{e.loc[user, nonnov].fillna(0).eq(1).any(axis=1).mean():.1%}")
co = {short(c): float(e.loc[user, c].fillna(0).eq(1).mean()) for c in nonnov}
co = pd.DataFrame(sorted(co.items(), key=lambda x: -x[1])[:8], columns=["平台", "比例"])
base = {short(c): float(e.loc[~user, c].fillna(0).eq(1).mean()) for c in nonnov}
TXT += ["", "| 平台 | 使用者中比例 | 其他讀者中比例 |", "|---|---|---|"]
TXT += [f"| {r.平台} | {r.比例:.1%} | {base[r.平台]:.1%} |" for r in co.itertuples()]
co["標"] = [f"{v:.0%}" for v in co["比例"]]
p = (ggplot(co, aes("平台", "比例")) + geom_col(fill="#d96c2c", width=0.7)
     + geom_text(aes(label="標"), nudge_y=0.02, size=10)
     + scale_x_discrete(limits=list(co["平台"])[::-1])
     + scale_y_continuous(labels=lambda v: [f"{a:.0%}" for a in v])
     + coord_flip() + labs(x="", y="小說平台使用者中也使用的比例")
     + theme_minimal(base_family="Microsoft JhengHei", base_size=12)
     + theme(figure_size=(9, 4.2), panel_grid_minor=element_blank()))
p.save(os.path.join(FIG, "a_overlap.png"), dpi=200, verbose=False)

with open(os.path.join(ROOT, "面向", "A_讀者偏好與消費", "A_加深分析_20261207.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(TXT) + "\n")
print("\n".join(TXT))
