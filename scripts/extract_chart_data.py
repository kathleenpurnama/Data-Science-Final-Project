#!/usr/bin/env python3
"""Collect the small set of numbers used by the website's charts into data/site_data.json.

The inputs are the analysis DataFrames (df_q1 ... df_q6, df_analysis) written out as CSV files after
running the project notebook end to end.

Usage:
    python3 scripts/extract_chart_data.py <folder with the CSV files>
"""
import json
import sys
from pathlib import Path

import pandas as pd
from scipy.stats import pearsonr, spearmanr

src = Path(sys.argv[1])
out = Path(__file__).resolve().parent.parent / "data" / "site_data.json"
out.parent.mkdir(exist_ok=True)

q1 = pd.read_csv(src / "df_q1.csv")
q2 = pd.read_csv(src / "df_q2.csv")
q3 = pd.read_csv(src / "df_q3.csv")
q4 = pd.read_csv(src / "df_q4.csv")
q5 = pd.read_csv(src / "df_q5.csv")
q6 = pd.read_csv(src / "df_q6.csv")
an = pd.read_csv(src / "df_analysis.csv")

INCOME = ["Low income", "Lower middle income", "Upper middle income", "High income"]
D = {}

# ---- Q1: 2023 snapshot -------------------------------------------------------------------------
D["q1_points"] = [
    [r.country_wb, r.income_group, round(r.gdp_per_capita_ppp, 1), round(r.co2_per_capita, 3)]
    for r in q1.itertuples()
]
D["q1_spearman"] = round(spearmanr(q1.gdp_per_capita_ppp, q1.co2_per_capita)[0], 3)
D["q1_n"] = len(q1)
top = q1[q1.prosperity_group == "Highest GDP per capita"].sort_values("co2_per_capita")
D["q1_wealthy_low"] = [[r.country_wb, round(r.co2_per_capita, 2)] for r in top.head(5).itertuples()]
D["q1_wealthy_high"] = [[r.country_wb, round(r.co2_per_capita, 2)] for r in top.tail(5).itertuples()][::-1]

# ---- Q2: change over time ----------------------------------------------------------------------
yrs = sorted(q2.year.unique())
corr = []
for y in yrs:
    d = q2[q2.year == y].dropna(subset=["gdp_per_capita_ppp", "co2_per_capita"])
    corr.append([int(y), round(pearsonr(d.gdp_per_capita_ppp, d.co2_per_capita)[0], 3),
                 round(spearmanr(d.gdp_per_capita_ppp, d.co2_per_capita)[0], 3)])
D["q2_corr"] = corr
D["q2_n"] = int(q2.iso_code.nunique())
med = q2.groupby(["year", "income_group"]).carbon_intensity.median().unstack()[INCOME]
D["q2_intensity"] = {g: [[int(y), round(float(v), 4)] for y, v in med[g].items()] for g in INCOME}
paths = {}
for name in ["United States", "China", "India", "United Kingdom", "Sweden", "South Africa"]:
    d = q2[q2.country_wb == name].sort_values("year")
    paths[name] = [[int(r.year), round(r.gdp_per_capita_ppp, 1), round(r.co2_per_capita, 3)] for r in d.itertuples()]
D["q2_paths"] = paths
a95 = q2[q2.year == 1995].set_index("country_wb")
a23 = q2[q2.year == 2023].set_index("country_wb")
D["q2_ends"] = {
    n: {
        "gdp_pc_change_pct": round((a23.loc[n, "gdp_per_capita_ppp"] / a95.loc[n, "gdp_per_capita_ppp"] - 1) * 100, 1),
        "co2_pc_change_pct": round((a23.loc[n, "co2_per_capita"] / a95.loc[n, "co2_per_capita"] - 1) * 100, 1),
        "intensity_change_pct": round((a23.loc[n, "carbon_intensity"] / a95.loc[n, "carbon_intensity"] - 1) * 100, 1),
    }
    for n in paths
}

# ---- Q3: decoupling ----------------------------------------------------------------------------
cats = ["Absolute decoupling", "Relative decoupling", "Coupled growth", "Contraction or stagnation"]
D["q3_counts"] = {c: int((q3.decoupling_type == c).sum()) for c in cats}
D["q3_n"] = len(q3)
D["q3_by_income"] = {
    g: {c: int(((q3.income_group == g) & (q3.decoupling_type == c)).sum()) for c in cats} for g in INCOME
}
D["q3_waffle"] = [
    [r.country_wb, r.income_group, r.decoupling_type]
    for r in q3.sort_values(["decoupling_type", "income_group", "country_wb"]).itertuples()
]
ad = q3[q3.decoupling_type == "Absolute decoupling"].sort_values("co2_change_pct")
D["q3_top_cut"] = [[r.country_wb, round(r.co2_change_pct, 1), round(r.gdp_change_pct, 1)] for r in ad.head(8).itertuples()]

# ---- Q4: electricity ---------------------------------------------------------------------------
D["q4_median_pp"] = {c: round(float(q4[q4.decoupling_type == c].low_carbon_change_pp.median()), 2) for c in cats}
D["q4_n_by_type"] = {c: int((q4.decoupling_type == c).sum()) for c in cats}
D["q4_n"] = len(q4)

# ---- Q5: trade ---------------------------------------------------------------------------------
D["q5_n"] = len(q5)
D["q5_prod_abs"] = int((q5.decoupling_type == "Absolute decoupling").sum())
D["q5_cons_abs"] = int((q5.consumption_decoupling_type == "Absolute decoupling").sum())
lost = q5[(q5.decoupling_type == "Absolute decoupling") & (q5.consumption_decoupling_type != "Absolute decoupling")]
D["q5_lost"] = [[r.country_wb, round(r.co2_change_pct, 1), round(r.consumption_co2_change_pct, 1)] for r in lost.itertuples()]
a = an[(an.year == 2023)].dropna(subset=["net_imported_co2"])
D["q5_net_import_n"] = len(a)
D["q5_net_import_by_income"] = {g: round(float(a[a.income_group == g].net_imported_co2.sum()), 1) for g in INCOME}

# ---- Q6: clusters ------------------------------------------------------------------------------
cl = {}
for k, g in q6.groupby("cluster_labels"):
    cl[int(k)] = {
        "n": len(g),
        "gdp_change_pct": round(float(g.gdp_change_pct.mean()), 1),
        "co2_change_pct": round(float(g.co2_change_pct.mean()), 1),
        "low_carbon_change_pp": round(float(g.low_carbon_change_pp.mean()), 2),
        "examples": g.sort_values("gdp_change_pct", ascending=False).country_wb.head(6).tolist(),
        "income": {i: int((g.income_group == i).sum()) for i in INCOME},
    }
D["q6_clusters"] = cl
D["q6_points"] = [[r.country_wb, int(r.cluster_labels), round(r.gdp_change_pct, 1), round(r.co2_change_pct, 1)] for r in q6.itertuples()]

out.write_text(json.dumps(D, indent=1))
print("wrote", out)
