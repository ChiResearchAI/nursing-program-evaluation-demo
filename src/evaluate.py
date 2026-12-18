"""End-to-end evaluation pipeline on SYNTHETIC data.

Steps: reconcile to control totals -> cohort retention and persistence -> disaggregation with
small-cell suppression -> adjusted comparison (logistic regression) -> RCQI brief.
Outputs go to outputs/. Results describe invented data and mean nothing about any real program.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf

from stats_utils import suppress_small_cells, wilson_ci

ROOT = Path(__file__).resolve().parents[1]
SYN = ROOT / "data" / "synthetic"
OUT = ROOT / "outputs"
TERMS = ["2022FA", "2023SP", "2023FA", "2024SP", "2024FA", "2025SP", "2025FA", "2026SP"]
BLUE, ORANGE, INK, MUTED = "#257de0", "#f47230", "#191919", "#666666"


def reconcile(df: pd.DataFrame) -> None:
    ctl = pd.read_csv(SYN / "synthetic_control_totals.csv").set_index("entry_term").headcount
    got = df.groupby("entry_term").size()
    if not got.equals(ctl.loc[got.index]):
        raise SystemExit("Extract does not reconcile to control totals; stopping before analysis.")


def term_after(entry: str, k: int) -> str | None:
    i = TERMS.index(entry) + k
    return TERMS[i] if i < len(TERMS) else None


def retention(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (entry, part), g in df.groupby(["entry_term", "participant"]):
        rec = dict(entry_term=entry, group="Participant" if part else "Non-participant", n=len(g))
        for k, label in ((1, "next_term"), (2, "one_year")):
            t = term_after(entry, k)
            if t is None:
                rec[label] = None
                continue
            kept = int(g[f"enrolled_{t}"].sum())
            lo, hi = wilson_ci(kept, len(g))
            rec[label] = kept / len(g)
            rec[f"{label}_ci"] = f"{100*lo:.0f}–{100*hi:.0f}%"
        rows.append(rec)
    return pd.DataFrame(rows)


def persistence_curve(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(6.5, 3.2), dpi=200)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color="#eeeeee")
    ax.tick_params(colors=MUTED, labelsize=8)
    elig = df[df.entry_term.isin(["2023FA", "2024SP"])]
    for part, colour, label in ((1, BLUE, "Participants"), (0, ORANGE, "Non-participants")):
        g = elig[elig.participant == part]
        ys = []
        for k in range(0, 5):
            vals = [r[f"enrolled_{term_after(r['entry_term'], k)}"] for _, r in g.iterrows() if term_after(r["entry_term"], k)]
            ys.append(100 * sum(vals) / len(vals))
        ax.plot(range(5), ys, color=colour, lw=2, marker="o", ms=5, mec="white", mew=1.5, label=f"{label} (n={len(g)})")
    ax.set_xticks(range(5))
    ax.set_xticklabels(["Entry", "+1 term", "+2", "+3", "+4"])
    ax.set_ylabel("Still enrolled (%)", fontsize=8, color=MUTED)
    ax.set_ylim(40, 102)
    ax.legend(frameon=False, fontsize=8, labelcolor=INK)
    ax.set_title("Persistence by term since entry (SYNTHETIC DATA)", fontsize=9.5, color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "fig_persistence_synthetic.png")
    plt.close(fig)


def disaggregate(df: pd.DataFrame) -> pd.DataFrame:
    tested = df[df.nclex_first_attempt == 1]
    rows = []
    for var in ("race_ethnicity", "pell_eligible", "age_band", "gender"):
        counts = tested.groupby(var).size().to_dict()
        shown = suppress_small_cells({str(k): int(v) for k, v in counts.items()})
        for k, n in shown.items():
            g = tested[tested[var].astype(str) == k]
            rows.append(dict(measure="NCLEX first-attempt pass", variable=var, group=k,
                             n="suppressed" if n is None else n,
                             pass_rate="suppressed" if n is None else f"{100*g.nclex_pass_first_attempt.mean():.1f}%"))
    return pd.DataFrame(rows)


def adjusted(df: pd.DataFrame) -> str:
    d = df[df.nclex_first_attempt == 1].copy()
    d["y"] = d.nclex_pass_first_attempt.astype(int)
    m = smf.logit("y ~ participant + pell_eligible + first_generation + C(age_band)", data=d).fit(disp=False)
    ame = m.get_margeff(at="overall").summary_frame().loc["participant"]
    return (f"Average marginal effect of participation on first-attempt pass, adjusted for Pell, first-generation "
            f"status and age band: {100*ame['dy/dx']:+.1f} points (95% CI {100*ame['Conf. Int. Low']:+.1f} to "
            f"{100*ame['Cont. Int. Hi.']:+.1f}), n = {int(m.nobs)}. Observational and adjusted only for measured "
            f"characteristics; it is an association, not proof of impact.")


def rcqi_brief(ret: pd.DataFrame, dis: pd.DataFrame, adj: str) -> str:
    latest = ret[(ret.entry_term == "2024SP")].set_index("group")
    def pct(v):
        return "n/a" if v is None or pd.isna(v) else f"{100*v:.0f}%"
    lines = [
        "# RCQI Brief — Quarter 2 (SYNTHETIC DATA, illustration only)",
        "",
        "| Indicator | Target | Result | Status |",
        "|---|---|---|---|",
        f"| Next-term retention, participants (2024SP entrants) | 90% | {pct(latest.loc['Participant','next_term'])} | "
        f"{'On track' if latest.loc['Participant','next_term'] >= 0.90 else 'Below target'} |",
        f"| One-year retention, participants (2024SP entrants) | 80% | {pct(latest.loc['Participant','one_year'])} | "
        f"{'On track' if latest.loc['Participant','one_year'] >= 0.80 else 'Below target'} |",
        f"| Gap in one-year retention, participants vs. non-participants | Report | "
        f"{100*(latest.loc['Participant','one_year']-latest.loc['Non-participant','one_year']):+.0f} points | Monitor |",
        "",
        "**Last quarter's actions (sample):**",
        "",
        "| Action agreed | Owner | Due | Status |",
        "|---|---|---|---|",
        "| Move Bootcamp registration before the add/drop deadline | Program coordinator | Week 1 | Done |",
        "| Add a week-6 Retention Specialist check-in for Pell-eligible participants | Retention Specialist lead | Week 6 | In progress |",
        "",
        "**Recommended corrective strategies (for leadership to decide):**",
        "1. Early-alert outreach in week 3 for students with a missed clinical or gateway-course assessment.",
        "2. Retention Specialist check-in before registration opens for every participant not yet registered.",
        "",
        f"**Adjusted comparison:** {adj}",
        "",
        "Cells with fewer than 10 students are suppressed, with complementary suppression; see `outputs/disaggregation_synthetic.csv`.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    df = pd.read_csv(SYN / "synthetic_students.csv")
    reconcile(df)
    ret = retention(df)
    ret.to_csv(OUT / "retention_synthetic.csv", index=False, float_format="%.3f")
    persistence_curve(df)
    dis = disaggregate(df)
    dis.to_csv(OUT / "disaggregation_synthetic.csv", index=False)
    adj = adjusted(df)
    (OUT / "RCQI_Brief_synthetic.md").write_text(rcqi_brief(ret, dis, adj))
    print(ret.to_string(index=False))
    print(dis.to_string(index=False))
    print(adj)


if __name__ == "__main__":
    main()
