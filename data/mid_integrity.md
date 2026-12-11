# MID integrity (APXMIDP, Elexon Insights)

Window: [2023-12-01T00:00Z, 2026-12-01T00:00Z). Expected rows: 52,608 (1,096 days x 48).

- Raw files: 157; raw records: 104,971; by provider: {'APXMIDP': 52606, 'N2EXMIDP': 52365}
- APXMIDP unique half-hours kept: **52,606** (expected 52,608); outside window: 0
- Missing half-hours: **2**; runs: 2023-12-12T19:00Z to 2023-12-12T19:00Z (1); 2024-04-13T07:00Z to 2024-04-13T07:00Z (1)
- Duplicate APXMIDP startTime records: 0; disagreements between duplicates: 0
- Chunking: from/to filter on startTime, both ends inclusive, max 7 days inclusive; chunks are 336 half-hours with no overlap, so zero duplicates expected.
- Periods with volume 0: 23 (2025-06-27T08:00:00Z, 2025-06-27T08:30:00Z, 2025-06-27T10:00:00Z, 2025-06-28T22:00:00Z, 2025-06-28T22:30:00Z, 2025-06-28T23:00:00Z, 2025-06-28T23:30:00Z, 2025-06-29T00:00:00Z, 2025-06-29T00:30:00Z, 2025-06-29T01:00:00Z, 2025-09-06T12:00:00Z, 2026-05-09T10:00:00Z, 2026-05-09T10:30:00Z, 2026-07-27T02:00:00Z, 2026-07-27T02:30:00Z, 2026-07-27T03:00:00Z, 2026-07-27T03:30:00Z, 2026-07-27T04:00:00Z, 2026-07-27T04:30:00Z, 2026-09-11T22:00:00Z ...)
- Periods with price exactly 0: 25 (2024-04-11T01:00:00Z, 2024-12-22T03:00:00Z, 2025-06-27T08:00:00Z, 2025-06-27T08:30:00Z, 2025-06-27T10:00:00Z, 2025-06-28T22:00:00Z, 2025-06-28T22:30:00Z, 2025-06-28T23:00:00Z, 2025-06-28T23:30:00Z, 2025-06-29T00:00:00Z, 2025-06-29T00:30:00Z, 2025-06-29T01:00:00Z, 2025-09-06T12:00:00Z, 2026-05-09T10:00:00Z, 2026-05-09T10:30:00Z, 2026-07-27T02:00:00Z, 2026-07-27T02:30:00Z, 2026-07-27T03:00:00Z, 2026-07-27T03:30:00Z, 2026-07-27T04:00:00Z ...)
- Negative prices: 1431; 2023-12-20T04:00:00Z -14.74, 2023-12-20T04:30:00Z -19.03, 2023-12-21T03:00:00Z -1.59, 2023-12-21T23:30:00Z -0.56, 2023-12-22T03:00:00Z -4.55, 2023-12-22T03:30:00Z -6.2, 2023-12-22T04:00:00Z -3.01, 2023-12-22T04:30:00Z -4.55, 2023-12-23T02:00:00Z -0.87, 2023-12-23T02:30:00Z -3.96, 2023-12-23T03:00:00Z -2.13, 2023-12-23T03:30:00Z -7.1, 2023-12-23T04:00:00Z -6.48, 2023-12-23T05:30:00Z -2.98, 2023-12-23T23:00:00Z -6.76, 2023-12-24T01:30:00Z -2.97, 2023-12-24T02:00:00Z -1.92, 2023-12-24T03:30:00Z -2.6, 2023-12-24T04:00:00Z -5.7, 2023-12-24T04:30:00Z -7.76 ...
- Min price: -102.92 GBP/MWh at 2025-09-06T12:30:00Z (vol 493.7); max price: 1352.9 GBP/MWh at 2025-01-08T16:30:00Z (vol 2196.2)
- settlementDate matches Europe/London date of startTime: 52,606 of 52,606 (0 mismatches)
- Settlement period range: 1-50; SP 47-50 counts: 46:1096, 47:1093, 48:1093, 49:3, 50:3

## Notes on the exceptions
- The 2 missing half-hours (2023-12-12T19:00Z, 2024-04-13T07:00Z) are absent from APXMIDP in the API; N2EXMIDP carries them only as price 0.0 / volume 0.0 placeholders. They are left as gaps, not filled.
- All 23 zero-volume APXMIDP rows have price exactly 0.0: these are "no trades" placeholders, not real prices of GBP 0. Analyses should treat them as missing (the other 2 price-0 rows, 2024-04-11T01:00Z and 2024-12-22T03:00Z, have non-zero volume and are real).
- Negative prices are genuine traded prices (non-zero volume) and are kept.
- Settlement periods 49-50 occur only on the 3 autumn clock-change days (long days, 50 periods); 47-48 appear 1,093 times because the 3 spring short days have 46 periods. start_utc is the unambiguous key.
- Rows are APXMIDP only; N2EXMIDP (52,365 rows) is discarded as instructed.
