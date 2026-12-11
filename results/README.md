# results/: what each file and key means

All files are written by `analysis/analysis.py` (run `python3 -I analysis/analysis.py`; tests: `python3 -I analysis/test_analysis.py`). Nothing here is edited by hand except this README. Numbers are rounded to 4 decimals in JSON.

Notation, as in the analysis spec and the docstring of `analysis.py`:

- **D**: a local (Europe/London) day, every half-hour whose local start date is D (46 periods on the March clock-change day, 50 on the October one, 48 otherwise).
- **W(D)**: the off-peak window, periods of D with local start in [00:30, 05:30). 10 periods normally, 8 in March, 12 in October.
- **G(D) / C(D)**: the 10 periods of D with the lowest carbon intensity / lowest price ("the 5 greenest / cheapest hours"). Ties go to the earlier start.
- **N(D)**: the overnight plug-in window, local [18:00 on D-1, 08:00 on D). **Gn / Cn**: the 10 greenest / cheapest periods inside N(D).
- **Gfc(D)** (added 10 Dec 2026): the 10 periods of D with the lowest NESO **forecast** CI, scored on **actual** CI. Ties to the earlier start.
- **F_s(D)** (added 10 Dec 2026): the fixed 5-hour window starting at local clock label s, for s = 00:00, 00:30, ..., 19:00 (39 starts): the periods of D whose local start label is one of the 10 labels s to s + 4:30. On the March change day labels that do not exist are skipped; on the October one both occurrences of a doubled label are used. So F_00:30 is exactly W, and its mean equals `ci_W` on every day (checked on all 1,095 days with a `ci_W`). A fixed window needs at least 8 periods with CI, the same rule as W. Windows do not wrap past midnight, so a 22:30 to 03:30 window is not among the candidates.
- **CI**: NESO national carbon intensity, gCO2/kWh, "actual" (forecast if actual is null; this never happened in this data). **Price**: Elexon MID, APXMIDP, GBP/MWh. A period with volume 0 is missing.
- Years run December to November: **Y1** Dec 2023 to Nov 2024, **Y2** Dec 2024 to Nov 2025, **Y3** Dec 2025 to Nov 2026 (the main year).

Validity rules:

- A day is carbon-valid with at least 40 periods with CI and price-valid with at least 40 with price.
- Carbon-only metrics need a carbon-valid day, price-only metrics a price-valid day, and mixed metrics (`ci_C`, `p_G`, `spearman_day`) a day valid for both. (The spec leaves the mixed case open; this is the choice made.)
- A W mean (`ci_W`, `p_W`) needs at least 8 W periods with data.
- Overnight metrics need at least 24 periods of N(D) with the quantity being ranked (CI for Gn, price for Cn). Mixed ones (`ci_Cn`, `p_Gn`) need both.
- A Gfc metric needs a carbon-valid day with at least 40 periods with a forecast (the forecast is null on 43 half-hours; 2 Y2 days fail).
- Savings and ratios are differences of means over the **same days**, meaning the days on which every input of that statistic is defined. The `*_days` keys give that count.

## results.json

### `meta`
| key | meaning |
|---|---|
| `generated_by` | script that wrote the file |
| `generated_utc` | always null, so reruns are byte-identical |
| `sources.carbon` | file, provider, unit, licence; `rows` = rows in the CSV; `forecast_fallbacks` = periods where forecast replaced a null actual (and `forecast_fallback_periods`, their UTC starts); `both_null` = rows with neither |
| `sources.price` | file, provider, unit, attribution; `rows` = rows in the CSV; `zero_volume_treated_missing` = rows dropped because volume was 0 |
| `periods_with_ci`, `periods_with_price` | half-hours with a usable value |
| `days` | local days analysed (Dec 1 2023 to Nov 30 2026) |
| `rules` | the thresholds and windows used |
| `exclusions.carbon_days` / `price_days` | days failing the 40-period rule |
| `exclusions.night_carbon_days` / `night_price_days` | days whose N(D) fails the 24-period rule (1 Dec 2023 always fails: its evening before is outside the data) |
| `clock_change_days` | days with 46 or 50 periods |
| `rules.ratio_min_saving` | 20 (g/kWh): the threshold for `ratio_unstable` (added 10 Dec 2026) |
| `rules.fixed_window_starts` | ["00:00", "19:00"]: first and last fixed-window start (added 10 Dec 2026) |

### `slots`
The 48 local clock labels "00:00" to "23:30", which are the columns of every heatmap.

### `years.Y1 | Y2 | Y3`
| key | meaning |
|---|---|
| `from`, `to` | first and last local day of the year |
| `month_keys` | the 12 months "YYYY-MM", December first; the rows of every heatmap |
| `months[]` | one object per month, with `month` and every aggregate key below |
| `year` | the same aggregate keys over all days of the year |
| `heatmap_green.share` | 12 x 48: for each month and clock slot, the share of carbon-valid days on which that slot was in G. On the October change day a label that occurs twice counts once, as "in G" if either of its periods is. On the March change day the labels that do not exist (01:00, 01:30) are left out of that slot's denominator. null = no day in the denominator |
| `heatmap_green.days` | 12 x 48: the denominator (number of days) for each cell |
| `heatmap_cheap.share`, `.days` | the same for C, over price-valid days |
| `fixedbest_seasons` | (added 10 Dec 2026) `{"DJF", "MAM", "JJA", "SON"}`, each with `months` (its 3 month keys) and `fixedbest_start`, `ci_fixedbest`, `fixedbest_saving`, `fixedbest_share`, `fixedbest_days` as defined below, computed over that season's days. The whole-year best fixed window is in `year` |
| `fixedbest_seasonal_schedule` | (added 10 Dec 2026) the year scored with each season's own best fixed window: `ci` = mean CI, `saving` = mean ci_W - `ci`, `share` = `saving` / (mean ci_W - mean ci_G), `days` = days used (ci_W, ci_G and that day's window all defined) |

### Aggregate keys (in every `months[]` entry and in `year`)
| key | meaning |
|---|---|
| `days_total` | local days in the month or year |
| `days_valid_carbon`, `days_valid_price`, `days_valid_both` | days passing the 40-period rule(s) |
| `days_excluded_carbon`, `days_excluded_price` | days failing it |
| `days_valid_night_carbon`, `days_valid_night_price`, `days_excluded_night_carbon`, `days_excluded_night_price` | the same for N(D) and the 24-period rule |
| `mean_overlap_green` | mean of \|G ∩ W\| / 10. 1 = the 5 greenest hours are all inside off-peak |
| `mean_overlap_cheap` | mean of \|C ∩ W\| / 10 |
| `mean_ci_W`, `mean_ci_G`, `mean_ci_C` | mean CI (gCO2/kWh) of the off-peak window, the greenest 10 periods and the cheapest 10 periods |
| `mean_p_W`, `mean_p_G`, `mean_p_C` | mean price (GBP/MWh) of the same three sets |
| `mean_spearman_day` | mean over days of the Spearman rank correlation between CI and price across the day's half-hours |
| `mean_best_block_ci` | mean CI of each day's greenest run of 10 consecutive periods |
| `share_days_mostly_outside` | share of carbon-valid days with overlap_green < 0.5, meaning most of the 5 greenest hours were outside off-peak |
| `share_days_cheap_mostly_outside` | the same for C (an extra, not in the spec) |
| `carbon_saving`, `carbon_saving_pct`, `carbon_saving_days` | mean ci_W - mean ci_G (g/kWh), as % of mean ci_W, and the number of days used |
| `price_saving`, `price_saving_pct`, `price_saving_days` | mean p_W - mean p_C (GBP/MWh), as % of mean p_W, days used |
| `carbon_captured_by_price`, `carbon_captured_days` | (mean ci_W - mean ci_C) / (mean ci_W - mean ci_G): the share of the carbon saving from greenest-hour timing that you get anyway by cheapest-hour timing. 1 = all, 0 = none, below 0 = the cheapest hours are dirtier than off-peak |
| `mean_overlap_green_night`, `mean_overlap_cheap_night` | mean of \|Gn ∩ W(D)\| / 10 and \|Cn ∩ W(D)\| / 10 |
| `mean_ci_Gn`, `mean_ci_Cn`, `mean_p_Cn`, `mean_p_Gn` | means over the overnight greenest / cheapest sets |
| `share_days_mostly_outside_night` | share of days with overlap_green_night < 0.5 |
| `carbon_saving_night`, `_pct`, `_days` | mean ci_W - mean ci_Gn |
| `price_saving_night`, `_pct`, `_days` | mean p_W - mean p_Cn |
| `carbon_captured_by_price_night`, `carbon_captured_night_days` | (mean ci_W - mean ci_Cn) / (mean ci_W - mean ci_Gn) |
| `fixedbest_start` | (added 10 Dec 2026, domain review should-2) the start s of the best fixed window: the F_s with the lowest mean over days of its mean CI. Ties to the earlier start |
| `ci_fixedbest` | that lowest mean (gCO2/kWh) |
| `fixedbest_saving` | mean ci_W - `ci_fixedbest` (g/kWh) |
| `fixedbest_share` | (mean ci_W - `ci_fixedbest`) / (mean ci_W - mean ci_G): the share of the dynamic (greenest-10) saving that one well-chosen fixed window gets. 1 = all of it, 0 = none (the best fixed window is W itself). null if ci_W = ci_G |
| `fixedbest_days` | days used for all four keys above: days with ci_W, ci_G and all 39 fixed-window means defined. The start is chosen on these same days |
| `mean_ci_Gfc` | (added 10 Dec 2026, domain review should-1) mean actual CI of Gfc |
| `mean_overlap_gfc_g` | mean of \|Gfc ∩ G\| / 10: how many of the hindsight-greenest periods the forecast ranking picks |
| `gfc_saving`, `gfc_share`, `gfc_days` | mean ci_W - mean ci_Gfc (g/kWh); (mean ci_W - mean ci_Gfc) / (mean ci_W - mean ci_G), the share of the hindsight saving kept when ranking on the forecast; days used (ci_W, ci_Gfc, ci_G all defined) |
| `ratio_unstable` | (added 10 Dec 2026, domain review should-4) true when `carbon_saving` (mean ci_W - mean ci_G) is below 20 g/kWh. Then `carbon_captured_by_price`, `fixedbest_share` and `gfc_share` divide by a small number and swing a lot: show the grams (mean ci_W, ci_G, ci_C, `ci_fixedbest`, `mean_ci_Gfc`) instead of the ratio. Set on the year too (Y1's year is flagged: 19.3 g) |
| `ratio_unstable_night` | the same test on `carbon_saving_night`, for `carbon_captured_by_price_night` (true in every month and year) |
| `best_block_start_counts` | {local start label: number of days} for each day's greenest 5-hour block (10 consecutive periods of D with the lowest mean CI, all with CI, ties to the earlier start; blocks do not wrap past midnight) |

## daily_y3.json
`{"year": "Y3", "units": {...}, "days": [...]}`, one entry per Y3 day (365), in columnar form so the page can inline it:

| key | meaning |
|---|---|
| `date` | local date |
| `t` | local start clock label of each period of D (46/48/50 entries; on the October day 01:00 and 01:30 appear twice, in time order) |
| `ci`, `p` | CI (gCO2/kWh) and price (GBP/MWh, 2 decimals) per period; null if missing |
| `w`, `g`, `c` | 1 if the period is in W(D), G(D), C(D) |
| `gn`, `cn` | 1 if the period is in Gn(D), Cn(D). Only the 00:00 to 07:30 periods of D can be 1 here, because the rest of N(D) is the evening before |
| `eve` | the D-1 evening part of N(D) (18:00 to 23:30 the day before): `t`, `ci`, `p`, `gn`, `cn` in the same form |

## daily_metrics_y3.csv
One row per Y3 day. Columns: `date`; `n_periods`, `n_window`, `n_ci`, `n_price`; `carbon_valid`, `price_valid`; `overlap_green`, `overlap_cheap`; `ci_W`, `ci_G`, `ci_C`, `p_W`, `p_C`, `p_G`; `spearman_day`; `best_block_start` (local label), `best_block_ci`; `n_night`, `n_night_ci`, `n_night_price`, `night_carbon_valid`, `night_price_valid`; `overlap_green_night`, `overlap_cheap_night`; `ci_Gn`, `ci_Cn`, `p_Cn`, `p_Gn`; and, added 10 Dec 2026 at the end, `n_forecast` (periods of D with a forecast), `ci_Gfc`, `overlap_gfc_g` (\|Gfc ∩ G\| / 10). Empty cell = not defined under the validity rules. The per-day fixed-window means are not in the CSV (39 columns); they are recomputed by `analysis.fixed_window_means`.

## Limits of the two added baselines (10 Dec 2026)

- **Gfc is still optimistic.** The `forecast` column NESO's API returns for a past half-hour is its **latest** forecast for that half-hour, made shortly before it, not a day-ahead forecast. A scheduler committing the day before would rank on an older, less accurate forecast, so `gfc_share` is an upper bound on what forecast-based carbon timing keeps, not an estimate of it. It does remove perfect hindsight on CI; it does not touch the price side (C still uses outturn MID).
- **The best fixed window is also chosen in hindsight**: it is the best of 39 windows for that month (or season or year) once the month is over. A tariff fixed in advance would do no better and probably worse, so `fixedbest_share` flatters the fixed-window side. Windows do not wrap past midnight, which slightly handicaps fixed windows in winter.
- Both baselines are average intensity, as every other carbon figure here.

## summary.md
The findings in words, written from `results.json`.
