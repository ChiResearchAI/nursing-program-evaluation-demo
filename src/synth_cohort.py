"""Generate a SYNTHETIC student-level file for demonstrating the evaluation pipeline.

Every record is invented by a seeded random-number generator. No real student, institution
record or survey response is used or represented. Field names mirror what an institutional
research office typically supplies, so the pipeline can be run end to end without any
protected data.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "synthetic"
SEED = 20261217
TERMS = ["2022FA", "2023SP", "2023FA", "2024SP", "2024FA", "2025SP", "2025FA", "2026SP"]
ENTRY_TERMS = ["2022FA", "2023SP", "2023FA", "2024SP", "2024FA"]
PROGRAM_START = "2023FA"  # synthetic "support program" available from this entry term on


def generate(n_per_cohort: int = 160) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    rows = []
    sid = 0
    for entry in ENTRY_TERMS:
        for _ in range(n_per_cohort):
            sid += 1
            age = rng.choice(["Under 25", "25-34", "35+"], p=[0.45, 0.35, 0.20])
            gender = rng.choice(["Female", "Male", "Another gender / not reported"], p=[0.84, 0.14, 0.02])
            race = rng.choice(["Group A", "Group B", "Group C", "Group D", "Not reported"], p=[0.38, 0.33, 0.12, 0.12, 0.05])
            pell = rng.random() < 0.42
            first_gen = rng.random() < 0.35
            eligible = TERMS.index(entry) >= TERMS.index(PROGRAM_START)
            participant = bool(eligible and rng.random() < 0.6)
            # Latent persistence propensity: synthetic effects chosen only to make the demo non-trivial.
            base = 0.88 - 0.05 * pell - 0.03 * first_gen + (0.04 if participant else 0.0) - (0.02 if age == "35+" else 0.0)
            start = TERMS.index(entry)
            enrolled, still = [], True
            for t in TERMS:
                i = TERMS.index(t)
                if i < start:
                    enrolled.append(None)
                    continue
                if i > start and still:
                    still = rng.random() < base
                enrolled.append(int(still))
            terms_completed = sum(1 for v in enrolled if v == 1)
            graduated = terms_completed >= 4 and rng.random() < 0.9
            tested = graduated and rng.random() < 0.93
            p_pass = 0.86 + (0.03 if participant else 0.0) - 0.03 * pell
            passed = bool(tested and rng.random() < p_pass)
            row = dict(synthetic_id=f"S{sid:05d}", entry_term=entry, age_band=age, gender=gender,
                       race_ethnicity=race, pell_eligible=int(pell), first_generation=int(first_gen),
                       participant=int(participant), graduated=int(graduated),
                       nclex_first_attempt=int(tested), nclex_pass_first_attempt=int(passed) if tested else None)
            for t, v in zip(TERMS, enrolled):
                row[f"enrolled_{t}"] = v
            rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = generate()
    df.to_csv(OUT / "synthetic_students.csv", index=False)
    # Control totals an institutional research office would supply, used for reconciliation.
    df.groupby("entry_term").size().rename("headcount").to_csv(OUT / "synthetic_control_totals.csv")
    print(f"Wrote {len(df)} synthetic records")


if __name__ == "__main__":
    main()
