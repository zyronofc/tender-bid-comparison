"""Comparative statement and bid evaluation against the engineer's estimate.

estimate: item_no, description, unit, qty, est_rate
bids:     bidder, item_no, rate   (long format, one row per bidder per item)
"""
from __future__ import annotations

import pandas as pd


def _validate(estimate: pd.DataFrame, bids: pd.DataFrame) -> None:
    for name, df, cols in (("estimate", estimate, ["item_no", "description", "unit", "qty", "est_rate"]),
                           ("bids", bids, ["bidder", "item_no", "rate"])):
        missing = [c for c in cols if c not in df.columns]
        if missing:
            raise ValueError(f"{name} missing columns: {', '.join(missing)}")


def comparative_statement(estimate: pd.DataFrame, bids: pd.DataFrame) -> pd.DataFrame:
    """Item-wise rates and amounts for every bidder next to the estimate,
    with the lowest (L1) rate per item."""
    _validate(estimate, bids)
    est = estimate.assign(item_no=estimate.item_no.astype(str))
    rates = (bids.assign(item_no=bids.item_no.astype(str))
             .pivot_table(index="item_no", columns="bidder", values="rate", aggfunc="first"))
    cs = est.set_index("item_no").join(rates)
    bidders = list(rates.columns)
    cs["est_amount"] = cs.qty * cs.est_rate
    for b in bidders:
        cs[f"{b}_amount"] = cs.qty * cs[b]
    cs["L1_rate"] = cs[bidders].min(axis=1)
    cs["L1_bidder"] = cs[bidders].idxmin(axis=1)
    return cs.reset_index()


def rank_bidders(estimate: pd.DataFrame, bids: pd.DataFrame) -> pd.DataFrame:
    """Total quoted amount per bidder, % vs estimate, rank (L1, L2 ...) and
    count of items not quoted."""
    cs = comparative_statement(estimate, bids)
    bidders = sorted(bids.bidder.unique())
    est_total = cs.est_amount.sum()
    out = pd.DataFrame({
        "bidder": bidders,
        "quoted_amount": [cs[f"{b}_amount"].sum() for b in bidders],
        "items_not_quoted": [int(cs[b].isna().sum()) for b in bidders],
    })
    out["vs_estimate_pct"] = (100 * (out.quoted_amount - est_total) / est_total).round(2)
    out = out.sort_values(["items_not_quoted", "quoted_amount"]).reset_index(drop=True)
    out["rank"] = [f"L{i + 1}" for i in range(len(out))]
    out["responsive"] = out.items_not_quoted == 0
    return out


def unbalanced_items(estimate: pd.DataFrame, bids: pd.DataFrame,
                     threshold_pct: float = 30.0) -> pd.DataFrame:
    """Items where a bidder's rate is more than threshold_pct above or below
    the estimate rate. Very high rates on items likely to increase in quantity
    (or very low ones on items likely to drop) are a classic unbalanced bid."""
    cs = comparative_statement(estimate, bids)
    rows = []
    for b in sorted(bids.bidder.unique()):
        dev = 100 * (cs[b] - cs.est_rate) / cs.est_rate
        hit = cs[dev.abs() > threshold_pct]
        for idx, r in hit.iterrows():
            rows.append({
                "bidder": b, "item_no": r.item_no, "description": r.description,
                "est_rate": r.est_rate, "quoted_rate": r[b],
                "deviation_pct": round(dev[idx], 1),
                "direction": "Front-loaded / high" if dev[idx] > 0 else "Low (check viability)",
                "impact_if_qty_+20pct": round(0.2 * r.qty * (r[b] - r.est_rate), 2),
            })
    return pd.DataFrame(rows)
