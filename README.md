# PVT Risk Monitor

A one-page view of geopolitical risk for a political violence and terrorism (PVT) insurance book, built on the Caldara and Iacoviello Geopolitical Risk (GPR) index. It ranks 44 countries, separates global threats from acts, maps the GPR article categories to PVT perils, and ends with three underwriting questions.

![PVT Risk Monitor](output/pvt_risk_monitor.png)

## What it shows (data to June 2026)

- **Threats against acts.** Over the last 12 months, threats ran 1.12 times acts, against 1.29 times in 2015-24. Acts have caught up with threats, so more of the coverage now reports events rather than warnings.
- **Perils.** War-related coverage is 2.0 times its 2015-24 share (beginning of war 3.4 times, war threats 2.1 times). Terrorism coverage is slightly below its 2015-24 share (0.9 times).
- **Countries.** Israel and Venezuela are in the Critical tier. The fastest risers this quarter are Switzerland, Hong Kong and Vietnam.

## Three underwriting questions

1. **Deductibles.** Should Critical-tier territories carry higher deductibles or lower sub-limits for war and civil war, while terrorism-only cover stays priced on acts, not headlines?
2. **Accumulation.** Where threats outrun acts, is exposure clustering in a few cities that one escalation could hit together, and does the aggregate fit the consortium line size?
3. **Strikes and riots.** SRCC is driven by local unrest that the GPR index does not measure. Which second signal (protest data, elections, inflation) should sit beside it before pricing SRCC?

## Method

| Measure | Definition |
|---|---|
| Level | Mean country GPR over the last 12 months |
| Elevation | Last 12 months divided by the 2015-24 average |
| Spikes | Months in the last 24 above the country's 2015-24 95th percentile |
| Momentum | Last 3 months divided by the 9 months before |
| Score | 30% level, 40% elevation, 20% spikes, 10% momentum (percentile ranks) |
| Tier | Critical above 80, Elevated 50-80, Stable below 50 |

Peril mapping uses the eight GPR article categories: war threats, peace threats, military build-ups, nuclear threats, beginning of war and escalation of war map to war and civil war; terror threats and terror acts map to terrorism and sabotage.

## Limits

- Country GPR is the share of articles in 10 newspapers that link a country to geopolitical tension. A country can rise because it hosts talks or sits in the news, not only because it is dangerous (Switzerland is an example).
- Threats and acts, and the article categories, are published only at global level.
- Press coverage is not loss experience. Use the monitor to flag where to look, not to set rates.
- 44 countries only: no Central Asia, and no Sub-Saharan Africa beyond South Africa.

## Run it

```bash
pip install -r requirements.txt
# download data_gpr_export.xls from https://www.matteoiacoviello.com/gpr.htm into data/
python pvt_monitor.py data/data_gpr_export.xls
```

Outputs go to `output/`: the one-page PDF and PNG, `country_scores.csv` and `peril_signals.csv`.

## Source

Caldara, D. and Iacoviello, M. (2022). Measuring Geopolitical Risk. *American Economic Review*, 112(4), 1194-1225. The data file is not redistributed here; download it from the authors' site.

The same index underpins my Durham MSc dissertation on how geopolitical shocks affect Islamic and conventional banks ([Zenodo](https://zenodo.org/records/24155470)).

Shukurullo Nurmatov
