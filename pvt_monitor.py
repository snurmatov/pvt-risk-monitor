"""PVT risk monitor: a one-page view of geopolitical risk for a political violence and terrorism book.

Data: Caldara and Iacoviello Geopolitical Risk (GPR) index, monthly file data_gpr_export.xls
(matteoiacoviello.com/gpr.htm). Country indices (GPRC_*) are the share of newspaper articles
that mention both geopolitical tension and the country. Threats (GPRT) and acts (GPRA) are
only published at global level, and the eight article categories (SHAREH_CAT_1..8) also global.

Run: python pvt_monitor.py data/data_gpr_export.xls
Outputs: output/country_scores.csv, output/peril_signals.csv, output/pvt_risk_monitor.png,
         output/pvt_risk_monitor.pdf
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "data/data_gpr_export.xls")
OUT = Path("output")
OUT.mkdir(exist_ok=True)

COUNTRY = {
    "ARG": "Argentina", "AUS": "Australia", "BEL": "Belgium", "BRA": "Brazil", "CAN": "Canada",
    "CHE": "Switzerland", "CHL": "Chile", "CHN": "China", "COL": "Colombia", "DEU": "Germany",
    "DNK": "Denmark", "EGY": "Egypt", "ESP": "Spain", "FIN": "Finland", "FRA": "France",
    "GBR": "United Kingdom", "HKG": "Hong Kong", "HUN": "Hungary", "IDN": "Indonesia",
    "IND": "India", "ISR": "Israel", "ITA": "Italy", "JPN": "Japan", "KOR": "South Korea",
    "MEX": "Mexico", "MYS": "Malaysia", "NLD": "Netherlands", "NOR": "Norway", "PER": "Peru",
    "PHL": "Philippines", "POL": "Poland", "PRT": "Portugal", "RUS": "Russia",
    "SAU": "Saudi Arabia", "SWE": "Sweden", "THA": "Thailand", "TUN": "Tunisia", "TUR": "Turkey",
    "TWN": "Taiwan", "UKR": "Ukraine", "USA": "United States", "VEN": "Venezuela",
    "VNM": "Vietnam", "ZAF": "South Africa",
}
# Article categories in Caldara and Iacoviello (2022), mapped to PVT perils.
CATS = {
    1: ("War threats", "War / civil war"),
    2: ("Peace threats", "War / civil war"),
    3: ("Military build-ups", "War / civil war"),
    4: ("Nuclear threats", "War / civil war"),
    5: ("Terror threats", "Terrorism / sabotage"),
    6: ("Beginning of war", "War / civil war"),
    7: ("Escalation of war", "War / civil war"),
    8: ("Terror acts", "Terrorism / sabotage"),
}

raw = pd.read_excel(SRC)
raw["month"] = pd.to_datetime(raw["month"])
d = raw.set_index("month").sort_index()
last = d["GPRC_USA"].dropna().index.max()          # latest month with country data
w12 = slice(last - pd.DateOffset(months=11), last)  # last 12 months
w3 = slice(last - pd.DateOffset(months=2), last)    # last quarter
prior9 = slice(last - pd.DateOffset(months=11), last - pd.DateOffset(months=3))
w24 = slice(last - pd.DateOffset(months=23), last)
base = slice("2015-01-01", "2024-12-01")            # ten-year baseline

# ---------- country scores ----------
rows = []
for code, name in COUNTRY.items():
    s = d[f"GPRC_{code}"]
    b = s.loc[base]
    p95 = b.quantile(0.95)
    rows.append({
        "code": code,
        "country": name,
        "level_12m": s.loc[w12].mean(),
        "baseline_2015_24": b.mean(),
        "elevation_x": s.loc[w12].mean() / b.mean(),
        "momentum_x": s.loc[w3].mean() / s.loc[prior9].mean(),
        "spike_months_24m": int((s.loc[w24] > p95).sum()),
        "latest": s.loc[last],
    })
sc = pd.DataFrame(rows)
# Composite: level (30%) catches chronic hot spots, elevation (40%) catches new ones,
# spike frequency (20%) and momentum (10%) catch volatility and direction.
sc["score"] = (0.30 * sc["level_12m"].rank(pct=True)
               + 0.40 * sc["elevation_x"].rank(pct=True)
               + 0.20 * sc["spike_months_24m"].rank(pct=True)
               + 0.10 * sc["momentum_x"].rank(pct=True)) * 100
sc["tier"] = pd.cut(sc["score"], [-1, 50, 80, 101], labels=["Stable", "Elevated", "Critical"])
sc = sc.sort_values("score", ascending=False).reset_index(drop=True)
sc.round(3).to_csv(OUT / "country_scores.csv", index=False)

# ---------- peril signals (global article categories) ----------
prow = []
for k, (lab, peril) in CATS.items():
    s = d[f"SHAREH_CAT_{k}"]
    prow.append({"category": lab, "peril": peril,
                 "share_12m": s.loc[w12].mean(), "share_2015_24": s.loc[base].mean()})
pr = pd.DataFrame(prow)
pr["change_x"] = pr["share_12m"] / pr["share_2015_24"]
pr.round(4).to_csv(OUT / "peril_signals.csv", index=False)
peril = pr.groupby("peril")[["share_12m", "share_2015_24"]].sum()
peril["change_x"] = peril["share_12m"] / peril["share_2015_24"]

ta = d.loc["2015-01-01":last, ["GPRT", "GPRA"]]
ta_ratio_12m = d.loc[w12, "GPRT"].mean() / d.loc[w12, "GPRA"].mean()
ta_ratio_base = d.loc[base, "GPRT"].mean() / d.loc[base, "GPRA"].mean()

# ---------- one-page monitor ----------
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
fig = plt.figure(figsize=(8.27, 11.69))  # A4 portrait
fig.text(0.06, 0.965, "PVT Risk Monitor", fontsize=17, weight="bold")
fig.text(0.06, 0.945, f"Geopolitical risk signals for a political violence and terrorism book, "
         f"data to {last:%B %Y}  |  Shukurullo Nurmatov", fontsize=8.5, color="#444")

# Panel A: global threats vs acts
ax1 = fig.add_axes([0.08, 0.755, 0.86, 0.16])
ax1.plot(ta.index, ta["GPRT"], color="#1f4e79", lw=1.2, label="Threats (GPRT)")
ax1.plot(ta.index, ta["GPRA"], color="#c0504d", lw=1.2, label="Acts (GPRA)")
ax1.axhline(100, color="#999", lw=0.6, ls="--")
ax1.set_title("A. Global threats against acts (1985-2019 = 100)", loc="left", fontsize=9, weight="bold")
ax1.legend(frameon=False, loc="upper left")
ax1.spines[["top", "right"]].set_visible(False)

# Panel B: top 15 countries by elevation
top = sc.head(15).iloc[::-1]
ax2 = fig.add_axes([0.20, 0.47, 0.30, 0.225])
colors = top["tier"].map({"Critical": "#c0504d", "Elevated": "#e3a33b", "Stable": "#7f9fbf"})
ax2.barh(top["country"], top["elevation_x"], color=colors)
ax2.axvline(1, color="#999", lw=0.6, ls="--")
ax2.set_title("B. Top 15 by risk score: last 12m\nvs 2015-24 average (x)", loc="left", fontsize=9, weight="bold")
ax2.spines[["top", "right"]].set_visible(False)

# Panel C: peril signals
ax3 = fig.add_axes([0.62, 0.47, 0.32, 0.225])
pp = pr.sort_values("change_x")
ax3.barh(pp["category"], pp["change_x"],
         color=np.where(pp["peril"].str.startswith("Terror"), "#8064a2", "#1f4e79"))
ax3.axvline(1, color="#999", lw=0.6, ls="--")
ax3.set_title("C. Article categories: share vs\n2015-24 (x)", loc="left", fontsize=9, weight="bold")
ax3.spines[["top", "right"]].set_visible(False)

# Text: findings and underwriting questions
crit = sc[sc["tier"] == "Critical"]["country"].tolist()
mom = sc.sort_values("momentum_x", ascending=False).head(3)
war, terr = peril.loc["War / civil war", "change_x"], peril.loc["Terrorism / sabotage", "change_x"]
lines = [
    ("What the data says", True),
    (f"- Threats ran {ta_ratio_12m:.2f}x acts over the last 12 months, against {ta_ratio_base:.2f}x in "
     f"2015-24: " + ("acts have caught up with threats, so more of the news now reports events, not warnings."
     if ta_ratio_12m < ta_ratio_base else "threats are running ahead of acts, so headlines may run ahead of events."), False),
    (f"- War-related coverage is {war:.1f}x its 2015-24 share; terrorism coverage is {terr:.1f}x.", False),
    (f"- Critical tier ({len(crit)}): {', '.join(crit[:9])}{'...' if len(crit) > 9 else ''}.", False),
    (f"- Fastest risers this quarter: " + ", ".join(f"{r.country} ({r.momentum_x:.1f}x)" for r in mom.itertuples()) + ".", False),
    ("Three underwriting questions", True),
    ("1. Deductibles: should Critical-tier territories carry higher deductibles or lower sub-limits "
     "for war and civil war, while terrorism-only cover stays priced on acts, not headlines?", False),
    ("2. Accumulation: where threats outrun acts, is exposure clustering in a few cities that one "
     "escalation could hit together, and does the aggregate fit the consortium line size?", False),
    ("3. Strikes and riots: SRCC is driven by local unrest the GPR index does not measure. Which "
     "second signal (protest data, elections, inflation) should sit beside it before pricing SRCC?", False),
    ("Method and limits", True),
    ("Country GPR = share of articles in 10 newspapers linking a country to geopolitical tension "
     "(Caldara and Iacoviello, 2022). Score = 30% 12-month level, 40% elevation on the 2015-24 "
     "average, 20% spike months above the 2015-24 95th percentile, 10% momentum. Tiers: Critical >80, "
     "Elevated 50-80. A country can rise because it hosts talks or sits in the news, not only because "
     "it is dangerous. Press coverage is not loss experience: use it to flag where to look, not to "
     "set rates. 44 countries only; no Central Asia or Sub-Saharan coverage beyond South Africa.", False),
]
y = 0.42
for txt, head in lines:
    if head:
        y -= 0.008
        fig.text(0.06, y, txt, fontsize=9.5, weight="bold", color="#1f4e79")
        y -= 0.022
    else:
        import textwrap
        for wl in textwrap.wrap(txt, 122):
            fig.text(0.06, y, wl, fontsize=8)
            y -= 0.0145
        y -= 0.004
fig.text(0.06, 0.015, "Source: Caldara, D. and Iacoviello, M. (2022), Measuring Geopolitical Risk, AER. "
         "Code: github.com/snurmatov/pvt-risk-monitor", fontsize=7, color="#666")
fig.savefig(OUT / "pvt_risk_monitor.pdf")
fig.savefig(OUT / "pvt_risk_monitor.png", dpi=130)
print(sc.head(15)[["country", "elevation_x", "momentum_x", "spike_months_24m", "score", "tier"]].round(2).to_string())
print(pr.round(3).to_string())
print("threats/acts 12m", round(ta_ratio_12m, 2), "base", round(ta_ratio_base, 2))
