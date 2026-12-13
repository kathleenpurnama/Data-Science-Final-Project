#!/usr/bin/env python3
"""Collect the numbers used by the website's charts into data/site_data.json.

The inputs are the notebook's DataFrames (q1, q2, intensity, q3, q4, q5, electricity, q6)
saved as CSV files with those names after running the project notebook from top to bottom.

Usage:
    python3 scripts/extract_chart_data.py <folder with the CSV files>
"""
import json
import sys
from pathlib import Path

import pandas as pd

src = Path(sys.argv[1])
out = Path(__file__).resolve().parent.parent / "data" / "site_data.json"
out.parent.mkdir(exist_ok=True)

q1, q2, intensity, q3, q4, q5, elec, q6 = (
    pd.read_csv(src / f"{n}.csv") for n in ["q1", "q2", "intensity", "q3", "q4", "q5", "electricity", "q6"]
)

INCOME = ["Low income", "Lower middle income", "Upper middle income", "High income"]
CATS = ["Absolute decoupling", "Relative decoupling", "Coupled growth", "Contraction or stagnation"]
D = {}

# ---- Q1: 2023 snapshot -------------------------------------------------------------------------
x, y = q1.gdp_per_capita_ppp, q1.co2_per_capita
D["q1_points"] = [[r.country_wb, r.income_group, round(r.gdp_per_capita_ppp, 1), round(r.co2_per_capita, 3)] for r in q1.itertuples()]
D["q1_n"] = len(q1)
D["q1_pearson"] = round(float(x.corr(y)), 3)
D["q1_spearman"] = round(float(x.rank().corr(y.rank())), 3)

# ---- Q2: change over time ----------------------------------------------------------------------
corr = []
for year, g in q2.groupby("year"):
    a, b = g.gdp_per_capita_ppp, g.co2_per_capita
    corr.append([int(year), round(float(a.corr(b)), 3), round(float(a.rank().corr(b.rank())), 3)])
D["q2_corr"] = corr
D["q2_n"] = int(q2.iso_code.nunique())
med = intensity.groupby(["year", "income_group"]).carbon_intensity.median().unstack()[INCOME]
D["q2_intensity"] = {g: [[int(yr), round(float(v), 4)] for yr, v in med[g].items()] for g in INCOME}

# ---- Q3: where economies were in 2000 and 2023 -------------------------------------------------
D["q3_points"] = [
    [r.country_wb, r.iso_code,
     round(r.gdp_per_capita_ppp_start, 1), round(r.co2_per_capita_start, 3), round(r.low_carbon_share_elec_start, 2),
     round(r.gdp_per_capita_ppp_end, 1), round(r.co2_per_capita_end, 3), round(r.low_carbon_share_elec_end, 2)]
    for r in q3.itertuples()
]
D["q3_n"] = len(q3)
D["q3_richer_and_lower"] = int(((q3.gdp_per_capita_ppp_difference > 0) & (q3.co2_per_capita_difference < 0)).sum())
D["q3_low_carbon_up"] = int((q3.low_carbon_share_elec_difference > 0).sum())

# ---- Q4: decoupling, 1995 to 2023 --------------------------------------------------------------
D["q4_n"] = len(q4)
D["q4_counts"] = {c: int((q4.decoupling == c).sum()) for c in CATS}
D["q4_by_income"] = {g: {c: int(((q4.income_group == g) & (q4.decoupling == c)).sum()) for c in CATS} for g in INCOME}
D["q4_waffle"] = [
    [r.country_wb, r.income_group, r.decoupling]
    for r in q4.sort_values(["decoupling", "income_group", "country_wb"]).itertuples()
]

# ---- Q5: cleaner electricity, 2000 to 2023 -----------------------------------------------------
D["q5_n"] = len(q5)
D["q5_points"] = [[r.country_wb, r.decoupling, round(r.electricity_change_pp, 2)] for r in q5.itertuples()]
D["q5_summary"] = {
    c: {
        "n": len(g),
        "start": round(float(g.low_carbon_share_elec_start.median()), 2),
        "end": round(float(g.low_carbon_share_elec_end.median()), 2),
        "change": round(float(g.electricity_change_pp.median()), 2),
    }
    for c, g in q5.groupby("decoupling")
}
SOURCES = ["coal", "gas", "oil", "nuclear", "hydro", "wind", "solar", "other_renewables"]
D["q5_electricity"] = {
    r_name: [[int(r.year)] + [round(float(getattr(r, f"{s}_share_elec")), 2) for s in SOURCES] + [round(float(r.low_carbon_share_elec), 2)]
             for r in g.sort_values("year").itertuples()]
    for r_name, g in elec.groupby("country")
}

# ---- Q6: trade ---------------------------------------------------------------------------------
terr = q6.decoupling == "Absolute decoupling"
cons = q6.consumption_decoupling == "Absolute decoupling"
D["q6_n"] = len(q6)
D["q6_territorial"] = int(terr.sum())
D["q6_consumption"] = int(cons.sum())
D["q6_flow"] = (
    [[n, "kept"] for n in sorted(q6[terr & cons].country_wb)]
    + [[n, "lost"] for n in sorted(q6[terr & ~cons].country_wb)]
    + [[n, "gained"] for n in sorted(q6[~terr & cons].country_wb)]
)
D["q6_changed"] = [
    [r.country_wb, round(float(r.co2_change), 2), round(float(r.consumption_change), 2)]
    for r in q6[terr != cons].sort_values("consumption_change").itertuples()
]

out.write_text(json.dumps(D, indent=1, ensure_ascii=False))
print("wrote", out)
