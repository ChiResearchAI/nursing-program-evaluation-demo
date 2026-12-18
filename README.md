# Nursing Program Evaluation: a working sample

**Who this is for:** reviewers at a college or grant program who want to see how ChiResearch Technologies, LLC would evaluate a nursing workforce program, before they hire us.

**In one sentence:** instead of describing our evaluation work, we did a small piece of it in the open, so you can read the results and, if you like, rerun every number yourself.

## ▶ [Open the interactive report](https://wilfred-stack.github.io/nursing-program-evaluation-demo/)

It opens in any web browser, with nothing to install. You can pick a program, change the year, filter student groups and hover over any chart for exact figures. The rest of this page summarizes the same findings.

---

## 1. What we looked at

The Maryland Board of Nursing publishes, every year, how many graduates of each nursing program took the national licensing exam (the NCLEX-RN) for the first time and how many passed. We took those public reports for Maryland's 15 two-year (associate-degree) nursing programs and asked a simple question an evaluator would ask first:

> **Is the Community College of Baltimore County's first-time pass rate really higher than other Maryland programs, or could the difference be luck?**

## 2. What we found

![CCBC compared with all other Maryland associate-degree programs](outputs/fig_trend.png)

- **CCBC's graduates passed at a higher rate than graduates of the other Maryland two-year programs in each year we could read.** Over the four years combined: **92.0% at CCBC against 86.6% elsewhere**, a gap of about **5 points** that is very unlikely to be chance.
- **In single years the picture is less certain.** In FY2025 the gap was small enough that it could be chance. The vertical bars on the chart show this "margin of error".
- **Rankings can mislead.** In FY2026 CCBC ranked 10th of 15, yet it was within about four and a half points of every program ranked 3rd to 9th. Small programs bounce around a lot from year to year.

![Every Maryland associate-degree program in FY2026](outputs/fig_programs_FY2026.png)

- **What public data cannot tell you:** *which* students pass. Whether students from low-income or first-generation backgrounds pass at the same rate as their classmates can only be answered with the college's own student records. That is where a real evaluation starts.

Full write-up: [`outputs/Benchmark_Report.md`](outputs/Benchmark_Report.md)

## 3. What a college would get from us each quarter

The second half of this repository shows the work we would do with a college's own student records. **It runs on made-up students only** (800 invented records), because real student records are protected by federal privacy law (FERPA) and never leave the college.

It produces the same kinds of outputs a program team would receive:

- **Who is staying enrolled**, term by term, for students in the support program and those who are not:

![Persistence, synthetic data](outputs/fig_persistence_synthetic.png)

- **Results broken out by student group**, with any group of fewer than 10 students hidden so no individual can be identified.
- **A one-page quarterly brief** for program leaders: a few numbers against target, what was agreed last quarter and whether it got done, and two or three suggested changes. See [`outputs/RCQI_Brief_synthetic.md`](outputs/RCQI_Brief_synthetic.md).

> The numbers in this section describe invented students. They say nothing about any real college.

## 4. Why we built it this way

- **Every number can be checked.** The data, the code and the outputs are all here. Before it runs, the analysis checks that our copy of the Board's figures adds up exactly to the Board's own published totals, and it stops if they don't.
- **We show uncertainty, not just averages.** A difference is only reported as real when the margin of error supports it.
- **Privacy is built in.** No real student data, plus small-group suppression, the same rule we apply to a college's data.

**Independence.** This is independent work using public data. It was not commissioned, reviewed or endorsed by the Community College of Baltimore County, the Maryland Board of Nursing, HRSA or any other institution named in the data.

**Contact:** ChiResearch Technologies, LLC (d/b/a ChiResearchAI) · Hyattsville, Maryland · wilfred@chiresearchai.com

---

## For technical reviewers

### Rerun everything

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/benchmark.py        # public-data study  -> outputs/
python src/synth_cohort.py     # creates the made-up students in data/synthetic/
python src/evaluate.py         # student-level pipeline -> outputs/
python tests/test_stats_utils.py
python report_src/make_report.py . report_src/template.html   # rebuilds index.html
```

Requires Python 3.10 or later.

### What is where

| Path | Contents |
|---|---|
| `data/public/` | Program-level counts from the Board's public reports, plus the Board's published totals. `SOURCES.md` lists the report links. |
| `data/synthetic/` | Made-up student file and control totals. |
| `src/benchmark.py` | The public-data study. |
| `src/synth_cohort.py` | Generates the made-up students from a fixed random seed. |
| `src/evaluate.py` | Retention, persistence, group breakdowns, adjusted comparison, quarterly brief. |
| `src/stats_utils.py` | Wilson intervals, two-proportion test, small-cell suppression. |
| `docs/measurement_matrix.csv` | Example measurement matrix: indicator, definition, source, frequency, owner and target. |
| `outputs/` | Every table, chart and report the scripts produce. |
| `index.html` | The interactive report (one self-contained page). Rebuild it with `python report_src/make_report.py . report_src/template.html`. |

### Methods

- **Margins of error:** 95% Wilson score intervals for rates, and unpooled 95% intervals for differences. The four-year comparison also uses a two-proportion test.
- **Comparison group:** CCBC is compared with all *other* programs, never with a total that includes CCBC.
- **Small groups:** any group of 1–9 students is hidden. If only one group in a breakdown is hidden, the next smallest is hidden too, so the hidden number can't be worked out by subtraction. In a real report, small groups would be combined instead.
- **Adjusted comparison:** logistic regression with average marginal effects. It shows an association after accounting for measured characteristics, not proof that a program caused the result.
- **FY2024** is left out because the Board's FY2024 report has no machine-readable text. We did not retype it by hand, to avoid copying errors.

### Data and licence

Board of Nursing figures are public records, reproduced with attribution. They contain no individual-level information. Code: MIT License (see `LICENSE`). Synthetic data: CC0.

### Publishing the interactive report

In the repository on GitHub, open Settings, then Pages. Under "Build and deployment", choose "Deploy from a branch", select branch `main` and folder `/ (root)`, and save. The report appears at `https://<account>.github.io/nursing-program-evaluation-demo/`.
