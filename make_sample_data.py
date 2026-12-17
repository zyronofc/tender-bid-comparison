"""Synthetic tender: engineer's estimate for a canal lining + road work, five bidders.
All bidders and figures are fictional."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(11)
est = pd.DataFrame([
    ("1", "Site clearance and jungle cutting", "sqm", 18000, 18),
    ("2", "Earthwork excavation in all soils", "cum", 14500, 185),
    ("3", "Earth filling, compacted in layers", "cum", 9200, 240),
    ("4", "PCC M15 bedding", "cum", 480, 5450),
    ("5", "RCC M25 incl. formwork", "cum", 720, 7850),
    ("6", "HYSD steel Fe500", "MT", 85, 78500),
    ("7", "RR masonry CM 1:6 canal lining", "cum", 1600, 4350),
    ("8", "Cement plaster 12 mm CM 1:4", "sqm", 7200, 265),
    ("9", "GSB Grade I", "cum", 2800, 1650),
    ("10", "WMM 250 mm", "cum", 2300, 2150),
    ("11", "Bituminous concrete 30 mm", "cum", 420, 11200),
    ("12", "RCC hume pipe NP3 900 mm", "m", 260, 6150),
], columns=["item_no", "description", "unit", "qty", "est_rate"])

profiles = {  # bidder: (overall factor, noise)
    "Bidder A": (0.96, 0.05), "Bidder B": (1.03, 0.04), "Bidder C": (0.93, 0.03),
    "Bidder D": (1.08, 0.06), "Bidder E": (0.99, 0.04),
}
rows = []
for b, (f, s) in profiles.items():
    for _, r in est.iterrows():
        rate = r.est_rate * f * rng.normal(1, s)
        if b == "Bidder C" and r.item_no in ("1", "2"):   # front-loaded early items
            rate = r.est_rate * 1.55
        if b == "Bidder C" and r.item_no == "11":         # under-priced late item
            rate = r.est_rate * 0.62
        if b == "Bidder D" and r.item_no == "12":         # item not quoted
            continue
        rows.append((b, r.item_no, round(rate, 2)))

if __name__ == "__main__":
    out = Path(__file__).parent / "data"
    est.to_csv(out / "engineers_estimate.csv", index=False)
    pd.DataFrame(rows, columns=["bidder", "item_no", "rate"]).to_csv(out / "bids.csv", index=False)
    print("Wrote sample tender to", out)
