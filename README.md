# Tender Bid Comparison

Builds the **comparative statement** for a works tender, ranks bidders (L1, L2, ...) against the **engineer's estimate**, and flags **unbalanced bids** that look cheapest on paper but cost more once quantities change.

Based on the BOQ and tender evaluation work I do for PWD and Minor Irrigation projects.

> All bidders and figures are fictional and for demonstration only.

![Bid comparison](images/bid_comparison.png)

## Why L1 is not always the cheapest

In the sample tender, **Bidder C is L1 at 6.6% below estimate**, but the tool shows why it needs a closer look:

```
Unbalanced rates (> 30% from estimate):
  bidder item_no                       description  deviation_pct             direction
Bidder C       1 Site clearance and jungle cutting           55.0   Front-loaded / high
Bidder C       2 Earthwork excavation in all soils           55.0   Front-loaded / high
Bidder C      11         Bituminous concrete 30 mm          -38.0 Low (check viability)
```

High rates on early items (earthwork) bring the contractor's cash in early, and a very low rate on a late item (bituminous concrete) raises the risk of slow work or claims later. If earthwork quantities grow during execution, the "cheapest" bid gets more expensive. The report estimates the impact of a 20% quantity increase on each flagged item.

Bidder D left one item blank, so it is marked **non-responsive** and ranked last.

## What it produces

`comparative_statement.xlsx` with three sheets:

| Sheet | Contents |
|---|---|
| Ranking | Total quoted, % vs estimate, rank, items not quoted, responsive flag |
| Comparative statement | Item-wise rates and amounts for every bidder beside the estimate, with the L1 rate and bidder per item |
| Unbalanced items | Rates more than ±30% from estimate, direction, and cost impact if quantity rises 20% |

## Quick start

```bash
pip install -r requirements.txt
python make_sample_data.py
python evaluate.py data/engineers_estimate.csv data/bids.csv --threshold 30
pytest -q
```

## Input format

`engineers_estimate.csv`: `item_no, description, unit, qty, est_rate`
`bids.csv` (one row per bidder per item): `bidder, item_no, rate`

## Skills shown

Tender evaluation, BOQ assessment, cost analysis, risk spotting, Python (pandas, matplotlib), Excel reporting, unit testing.

## Author

**Darshan Harish Bhandary** · Procurement Analyst · MBA in Analytics and Data Science
