"""Build index.html: a self-contained interactive report (no server, no external libraries)."""
import json, sys
from pathlib import Path
import pandas as pd
R = Path(sys.argv[1])
pub = pd.read_csv(R/"data/public/mbon_nclex_rn_adn_first_time.csv")
syn = pd.read_csv(R/"data/synthetic/synthetic_students.csv")
terms = ["2022FA","2023SP","2023FA","2024SP","2024FA","2025SP","2025FA","2026SP"]
rows=[]
for r in syn.itertuples(index=False):
    d=r._asdict()
    rows.append([d["entry_term"], d["participant"], d["pell_eligible"], d["first_generation"], d["age_band"],
                 d["nclex_first_attempt"], (None if pd.isna(d["nclex_pass_first_attempt"]) else int(d["nclex_pass_first_attempt"])),
                 "".join("-" if pd.isna(d[f"enrolled_{t}"]) else str(int(d[f"enrolled_{t}"])) for t in terms)])
data = dict(pub=pub.to_dict(orient="list"), syn=rows, terms=terms)
html = (Path(sys.argv[2]).read_text()).replace("/*__DATA__*/", "const DATA = " + json.dumps(data, separators=(",",":")) + ";")
(R/"index.html").write_text(html)
print("wrote", R/"index.html", len(html)//1024, "KB")
