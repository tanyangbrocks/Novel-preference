"""面向 E：扣掉長短比例後的各類期待投入分數。

迴歸「分數＝期待類別＋長短級別」，一點一列；同一則留言（或同一位創作者）的多點以叢集穩健標準誤處理。
調整後平均＝各類在全體長短比例下的預測值。需先跑 e_engagement.py、e_creator_longform.py。
輸出：面向/E_網路討論/E_期待調整後平均_20261208.csv
"""
import os

import pandas as pd
import statsmodels.formula.api as smf

from e_expectations_dcard import read_all
from e_points import point_scores

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "data_processed")
read = lambda f: pd.read_csv(os.path.join(P, f), encoding="utf-8-sig")

ex = read_all("e_expectations_fine.csv")
ex = ex[ex["臺灣"] & ~ex["期待"].str.startswith("籠統")]
m = ex.merge(point_scores(), on=["列號", "期待"])
m["人"] = m["列號"].astype(str)
cr = read("e_creator_longform.csv")
cr = cr[cr["期待"].isin(m["期待"])].assign(組="長").rename(columns={"作者": "人"})
d = pd.concat([m, cr])[["人", "期待", "分數", "組"]].reset_index(drop=True)
d["長"] = (d["組"] == "長").astype(int)

fit = smf.ols("分數 ~ C(期待) + 長", d).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d["人"])[0]})
ks = sorted(d["期待"].unique())
share = d["長"].mean()
pred = fit.get_prediction(pd.DataFrame({"期待": ks, "長": share})).summary_frame()
adj = pd.DataFrame({"期待": ks, "點數": d.groupby("期待").size().loc[ks].values,
                    "原始平均": d.groupby("期待")["分數"].mean().loc[ks].values,
                    "調整後": pred["mean"].values, "下界": pred["mean_ci_lower"].values, "上界": pred["mean_ci_upper"].values})
overall = d["分數"].mean()
adj.round(2).to_csv(os.path.join(ROOT, "面向", "E_網路討論", "E_期待調整後平均_20261208.csv"), index=False, encoding="utf-8-sig")

full = smf.ols("分數 ~ C(期待) + 長", d).fit()
f_p = full.compare_f_test(smf.ols("分數 ~ 長", d).fit())[1]
out = adj[(adj["下界"] > overall) | (adj["上界"] < overall)]
if __name__ == "__main__":
    print("點", len(d), "長的係數", round(fit.params["長"], 2), "類別整體 F 檢定 p", round(f_p, 4))
    print("調整後範圍", round(adj["調整後"].min(), 2), round(adj["調整後"].max(), 2), "區間寬中位數", round((adj["上界"] - adj["下界"]).median(), 2))
    print("區間不含全體平均的類", len(out))
    print(out.round(2).to_string(index=False))
