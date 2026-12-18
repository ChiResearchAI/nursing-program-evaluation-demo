# Licensure Outcomes Benchmark: Maryland Associate-Degree Nursing Programs, FY2022–FY2026

*Independent research using public data. Prepared by ChiResearch Technologies, LLC. Not commissioned, reviewed or endorsed by the Community College of Baltimore County or the Maryland Board of Nursing.*

## What this shows

| Fiscal year | CCBC tested | CCBC pass rate (95% CI) | All other ADN programs | Difference, points (95% CI) | CCBC rank |
|---|---:|---|---|---|---|
| FY2022 | 158 | 89.2% (83.4–93.2) | 83.5% (n=1275) | +5.8 (+0.5 to +11.0) | 5 of 15 |
| FY2023 | 242 | 93.0% (89.0–95.6) | 84.5% (n=1300) | +8.4 (+4.7 to +12.2) | 3 of 15 |
| FY2025 | 220 | 93.2% (89.1–95.8) | 90.6% (n=1332) | +2.6 (-1.1 to +6.2) | 8 of 15 |
| FY2026 | 257 | 91.8% (87.8–94.6) | 87.7% (n=1378) | +4.2 (+0.4 to +7.9) | 10 of 15 |

Pooled over the four years: CCBC 807/877 vs. all other ADN programs 4578/5285; difference +5.4 points (95% CI +3.4 to +7.4); two-proportion test p < 0.001.

![Trend](fig_trend.png)

![FY2026 programs](fig_programs_FY2026.png)

## How to read it

- Differences are shown with 95% confidence intervals (unpooled). A single year's interval can include zero; the pooled comparison is the steadier signal.
- Rank order among 15 programs is shown for context only. Many programs test fewer than 100 graduates a year, so their intervals overlap.
- The comparison group is every other Maryland ADN program, not the published ADN total, so the focus program is never compared with itself.

## Limitations

- Program-level public data only. It cannot show which students pass or fail, so it cannot measure equity gaps; that needs student-level records held by the institution.
- First-time takers only, by Maryland fiscal year (July–June), as the Board reports them.
- FY2024 is omitted because the Board's FY2024 report contains no machine-readable text; the values were not transcribed by hand to avoid entry error.
- Associations, not causes. Nothing here measures the effect of any program or grant.

## Reproduce

`python src/benchmark.py` re-creates every number, table and figure from `data/public/`. The script refuses to run if the program rows do not add to the Board's published ADN totals.
