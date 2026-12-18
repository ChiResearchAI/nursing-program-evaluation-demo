"""Benchmark study: first-time NCLEX-RN pass rates for Maryland associate-degree (ADN) programs.

Input:  data/public/mbon_nclex_rn_adn_first_time.csv (transcribed from Maryland Board of Nursing
        public reports; see data/public/SOURCES.md)
Output: outputs/benchmark_*.csv, outputs/fig_*.png, outputs/Benchmark_Report.md
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from stats_utils import two_proportion_test, wilson_ci

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "public"
OUT = ROOT / "outputs"
FOCUS = "Community College of Baltimore County"
BLUE, ORANGE, GREY, INK, MUTED = "#257de0", "#f47230", "#bbbbbb", "#191919", "#666666"


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA / "mbon_nclex_rn_adn_first_time.csv")
    totals = pd.read_csv(DATA / "mbon_adn_totals_published.csv").set_index("fiscal_year")
    sums = df.groupby("fiscal_year")[["tested", "passed"]].sum()
    # Reconciliation gate: program rows must add to the Board's published ADN totals.
    mismatch = (sums != totals.loc[sums.index]).any(axis=1)
    if mismatch.any():
        raise SystemExit(f"Program rows do not reconcile to published totals: {list(sums.index[mismatch])}")
    df["rate"] = df.passed / df.tested
    return df


def year_comparison(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for fy, g in df.groupby("fiscal_year"):
        f = g[g.program == FOCUS].iloc[0]
        rest = g[g.program != FOCUS]
        rn, rx = int(rest.tested.sum()), int(rest.passed.sum())
        lo, hi = wilson_ci(int(f.passed), int(f.tested))
        rlo, rhi = wilson_ci(rx, rn)
        diff, p, (dlo, dhi) = two_proportion_test(int(f.passed), int(f.tested), rx, rn)
        rank = int((g.rate > f.rate).sum()) + 1
        rows.append(dict(fiscal_year=fy, focus_tested=int(f.tested), focus_passed=int(f.passed),
                         focus_rate=f.rate, focus_ci_low=lo, focus_ci_high=hi,
                         rest_tested=rn, rest_passed=rx, rest_rate=rx / rn, rest_ci_low=rlo, rest_ci_high=rhi,
                         diff_points=100 * diff, diff_ci_low=100 * dlo, diff_ci_high=100 * dhi, p_value=p,
                         rank_of_programs=f"{rank} of {len(g)}", focus_share_of_state_testers=f.tested / g.tested.sum()))
    return pd.DataFrame(rows)


def pooled(df: pd.DataFrame) -> dict:
    f = df[df.program == FOCUS]
    r = df[df.program != FOCUS]
    x1, n1, x2, n2 = int(f.passed.sum()), int(f.tested.sum()), int(r.passed.sum()), int(r.tested.sum())
    diff, p, ci = two_proportion_test(x1, n1, x2, n2)
    return dict(x1=x1, n1=n1, x2=x2, n2=n2, diff=100 * diff, p=p, lo=100 * ci[0], hi=100 * ci[1])


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#cccccc")
    ax.grid(axis="y", color="#eeeeee", lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=MUTED, labelsize=8)


def fig_trend(cmp: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(6.5, 3.4), dpi=200)
    style(ax)
    x = range(len(cmp))
    for key, colour, label, dx in (("focus", BLUE, "CCBC", -0.06), ("rest", ORANGE, "All other Maryland ADN programs", 0.06)):
        y = 100 * cmp[f"{key}_rate"]
        lo = y - 100 * cmp[f"{key}_ci_low"]
        hi = 100 * cmp[f"{key}_ci_high"] - y
        ax.errorbar([i + dx for i in x], y, yerr=[lo, hi], color=colour, lw=2, marker="o", ms=5,
                    mec="white", mew=1.5, capsize=3, elinewidth=1, label=label)
    ax.set_xticks(list(x))
    ax.set_xticklabels(cmp.fiscal_year)
    ax.set_ylabel("First-time pass rate (%), 95% CI", fontsize=8, color=MUTED)
    ax.set_ylim(75, 100)
    ax.legend(frameon=False, fontsize=8, loc="lower right", labelcolor=INK)
    ax.set_title("First-time NCLEX-RN pass rate: CCBC vs. all other Maryland ADN programs", fontsize=9.5, color=INK, loc="left")
    fig.text(0.01, 0.01, "Source: Maryland Board of Nursing public NCLEX-RN reports. FY2024 not machine-readable; omitted.", fontsize=6.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "fig_trend.png")
    plt.close(fig)


def fig_programs(df: pd.DataFrame, fy: str) -> None:
    g = df[df.fiscal_year == fy].sort_values("rate")
    fig, ax = plt.subplots(figsize=(6.5, 4.4), dpi=200)
    style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color="#eeeeee", lw=0.8)
    for i, r in enumerate(g.itertuples()):
        lo, hi = wilson_ci(r.passed, r.tested)
        c = BLUE if r.program == FOCUS else GREY
        ax.plot([100 * lo, 100 * hi], [i, i], color=c, lw=2, solid_capstyle="round")
        ax.plot(100 * r.rate, i, "o", color=c, ms=6, mec="white", mew=1.5)
    ax.set_yticks(range(len(g)))
    ax.set_yticklabels([f"{p} (n={n})" for p, n in zip(g.program, g.tested)], fontsize=7, color=INK)
    ax.set_xlabel("First-time pass rate (%), with 95% Wilson interval", fontsize=8, color=MUTED)
    ax.set_title(f"{fy}: every Maryland ADN program, with uncertainty", fontsize=9.5, color=INK, loc="left")
    fig.text(0.01, 0.01, "Small programs have wide intervals: rank order alone overstates differences.", fontsize=6.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / f"fig_programs_{fy}.png")
    plt.close(fig)


def fmt_p(p: float) -> str:
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def report(cmp: pd.DataFrame, pool: dict) -> str:
    lines = [
        "# Licensure Outcomes Benchmark: Maryland Associate-Degree Nursing Programs, FY2022–FY2026",
        "",
        "*Independent research using public data. Prepared by ChiResearch Technologies, LLC. Not commissioned, reviewed or endorsed by the Community College of Baltimore County or the Maryland Board of Nursing.*",
        "",
        "## What this shows",
        "",
        "| Fiscal year | CCBC tested | CCBC pass rate (95% CI) | All other ADN programs | Difference, points (95% CI) | CCBC rank |",
        "|---|---:|---|---|---|---|",
    ]
    for r in cmp.itertuples():
        lines.append(
            f"| {r.fiscal_year} | {r.focus_tested} | {100*r.focus_rate:.1f}% ({100*r.focus_ci_low:.1f}–{100*r.focus_ci_high:.1f}) | "
            f"{100*r.rest_rate:.1f}% (n={r.rest_tested}) | {r.diff_points:+.1f} ({r.diff_ci_low:+.1f} to {r.diff_ci_high:+.1f}) | {r.rank_of_programs} |")
    lines += [
        "",
        f"Pooled over the four years: CCBC {pool['x1']}/{pool['n1']} vs. all other ADN programs {pool['x2']}/{pool['n2']}; "
        f"difference {pool['diff']:+.1f} points (95% CI {pool['lo']:+.1f} to {pool['hi']:+.1f}); two-proportion test {fmt_p(pool['p'])}.",
        "",
        "![Trend](fig_trend.png)",
        "",
        "![FY2026 programs](fig_programs_FY2026.png)",
        "",
        "## How to read it",
        "",
        "- Differences are shown with 95% confidence intervals (unpooled). A single year's interval can include zero; the pooled comparison is the steadier signal.",
        "- Rank order among 15 programs is shown for context only. Many programs test fewer than 100 graduates a year, so their intervals overlap.",
        "- The comparison group is every other Maryland ADN program, not the published ADN total, so the focus program is never compared with itself.",
        "",
        "## Limitations",
        "",
        "- Program-level public data only. It cannot show which students pass or fail, so it cannot measure equity gaps; that needs student-level records held by the institution.",
        "- First-time takers only, by Maryland fiscal year (July–June), as the Board reports them.",
        "- FY2024 is omitted because the Board's FY2024 report contains no machine-readable text; the values were not transcribed by hand to avoid entry error.",
        "- Associations, not causes. Nothing here measures the effect of any program or grant.",
        "",
        "## Reproduce",
        "",
        "`python src/benchmark.py` re-creates every number, table and figure from `data/public/`. The script refuses to run if the program rows do not add to the Board's published ADN totals.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    df = load()
    cmp = year_comparison(df)
    pool = pooled(df)
    cmp.to_csv(OUT / "benchmark_by_year.csv", index=False, float_format="%.4f")
    fig_trend(cmp)
    fig_programs(df, "FY2026")
    (OUT / "Benchmark_Report.md").write_text(report(cmp, pool))
    print(cmp[["fiscal_year", "focus_rate", "rest_rate", "diff_points", "p_value", "rank_of_programs"]].to_string(index=False))
    print(pool)


if __name__ == "__main__":
    main()
