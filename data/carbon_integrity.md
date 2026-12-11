# Carbon intensity data integrity

Source: NESO Carbon Intensity API, /intensity/{from}/{to}, 110 ten-day chunks, raw files in raw/carbon/ (manifest.csv has url, time, status, bytes, sha256).

- Range: [2023-12-01T00:00Z, 2026-12-01T00:00Z), expected rows 1,096 days x 48 = 52608
- Raw periods across all responses: 52687; outside range (the period just before 'from' returned by each call): 1; in range before dedup: 52686
- Final rows: 52577 (DOES NOT MATCH expected)
- Missing half-hour starts: 31 -> 2024-06-11T23:00Z, 2024-06-11T23:30Z, 2024-06-12T00:00Z, 2024-06-12T00:30Z, 2024-06-12T01:00Z, 2024-06-12T01:30Z, 2024-06-12T02:00Z, 2024-06-12T02:30Z, 2024-06-12T03:00Z, 2024-06-12T03:30Z, 2024-06-12T04:00Z, 2024-06-12T04:30Z, 2024-06-12T05:00Z, 2024-06-12T05:30Z, 2024-06-12T06:00Z, 2024-06-12T06:30Z, 2024-06-12T07:00Z, 2024-06-12T07:30Z, 2024-06-12T08:00Z, 2024-06-12T08:30Z, 2024-06-12T09:00Z, 2024-06-12T09:30Z, 2024-06-12T10:00Z, 2024-06-12T10:30Z, 2024-06-12T11:00Z, 2024-06-12T11:30Z, 2024-06-12T12:00Z, 2024-06-12T12:30Z, 2024-06-12T13:00Z, 2024-06-12T13:30Z, 2024-06-12T14:00Z
- Unexpected starts (not on the expected grid): 0
- Duplicate starts in range: 109 (these are chunk-boundary overlaps); duplicates that disagree on end/actual/forecast: 0
- Out-of-range duplicate periods (before 'from') dropped: 1; of these, not already present in range: 1
- Null forecasts: 43
- Null actuals: 0
  (no null actuals in any month)

- Actual: min 0, max 309, mean 126.7 gCO2/kWh
- Forecast: min 5, max 319
- Rows with actual or forecast below 0 or above 600: 0

## Notes

- Missing starts are one contiguous gap: 2024-06-11T23:00Z to 2024-06-12T14:00Z inclusive (31 half-hours, about 15.5 hours). It is in the API itself: a separate re-query of 2024-06-11T22:00Z to 2024-06-12T16:00Z (raw/carbon_recheck/) returned the same 6 periods and nothing between. The gap is left as missing, not filled.
- Null forecasts (43) are in four runs: 2025-01-12 (2), 2025-01-13 (24), 2025-08-10 (2), 2025-08-11 (15). Actuals are present on all 52,577 rows, so analyses on actual are unaffected.
- All 109 duplicates are the one-period overlap at chunk boundaries and agree exactly. One extra period (2023-11-30T23:30Z, before 'from') appears in the first response and is dropped.
- Max actual 309 and min 0 gCO2/kWh; nothing below 0 or above 600. One row has actual = 0 (2026-08-06T11:00Z); it is a value in the feed, not a null, and is worth a glance before it is quoted.
