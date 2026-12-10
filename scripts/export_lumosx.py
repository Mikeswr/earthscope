"""Export EarthScope trend results to climate.json for LumosX. Copies values; computes no statistics."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/processed/trend_results.csv")


def clean(v):
    """NaN is not valid JSON, so turn it into null."""
    return None if pd.isna(v) else v.item() if hasattr(v, "item") else v


SHOWN = ["T2M", "PRECTOTCORR", "ALLSKY_SFC_SW_DWN"]  # what the LumosX panel displays
KEEP = ["first_year", "last_year", "sen_per_decade", "sen_ci_low_per_decade", "sen_ci_high_per_decade",
        "evidence_class"]

towns = {}
for _, r in df[df["variable"].isin(SHOWN)].round(6).iterrows():
    town = towns.setdefault(r["location"].lower(), {
        "variables": {},
    })
    town["variables"][r["variable"]] = {k: clean(r[k]) for k in KEEP}

out = {
    "source": "NASA POWER",
    "note": "Gridded estimates for one point per town, not station measurements.",
    "dashboard": "https://earthscope.streamlit.app/",
    "towns": towns,
}
path = ROOT / "reports/climate.json"
path.parent.mkdir(exist_ok=True)
path.write_text(json.dumps(out, separators=(",", ":"), allow_nan=False), encoding="utf-8")
print("Wrote", path)
