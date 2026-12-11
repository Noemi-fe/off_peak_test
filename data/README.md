# Data

All three files are half-hourly, from 1 December 2023 to 30 November 2026 (UK local days).

**halfhourly-2023-26.csv** has one row per half-hour, with both series side by side.

| Column | Meaning |
|---|---|
| `start_utc` | start of the half-hour, UTC |
| `start_local` | the same instant in UK local time, with its offset |
| `ci_actual_gco2_kwh` | NESO national carbon intensity, the “actual” series, gCO₂/kWh (empty if missing) |
| `mid_price_gbp_mwh` | Elexon Market Index Data, APXMIDP provider, £/MWh (empty if missing) |
| `mid_volume_mwh` | its traded volume, MWh. Rows with volume 0 are kept as published, and the analysis treats their price as missing |

**carbon_halfhourly.csv** and **mid_halfhourly.csv** are the two inputs of `analysis/analysis.py`, as fetched and tidied by the scripts in `scripts/` (NESO actual and forecast intensity, and the Elexon MID rows from the APXMIDP provider). `carbon_integrity.md` and `mid_integrity.md` record what the tidying found, such as gaps and duplicates.

These files are a copy for checking the analysis, not a replacement for the NESO and Elexon sources.

## Licences

Carbon intensity data: National Energy System Operator (NESO) Carbon Intensity API, [carbonintensity.org.uk](https://carbonintensity.org.uk), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Half-hourly values aggregated and analysed by the author. NESO has not endorsed this analysis.

Market Index Data (APXMIDP) as published by Elexon. Contains BMRS data © Elexon Limited copyright and database right 2026. Used under the [licence to use BMRS data](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/). Elexon does not endorse this analysis.
