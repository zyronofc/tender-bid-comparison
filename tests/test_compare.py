import pandas as pd

from tender import rank_bidders, unbalanced_items

EST = pd.DataFrame({"item_no": ["1", "2"], "description": ["a", "b"], "unit": ["cum", "cum"],
                    "qty": [10, 20], "est_rate": [100.0, 50.0]})


def bids(rows):
    return pd.DataFrame(rows, columns=["bidder", "item_no", "rate"])


def test_lowest_total_is_l1():
    b = bids([("X", "1", 90), ("X", "2", 50), ("Y", "1", 100), ("Y", "2", 55)])
    r = rank_bidders(EST, b)
    assert r.iloc[0].bidder == "X" and r.iloc[0]["rank"] == "L1"
    assert r.iloc[0].vs_estimate_pct == -5.0


def test_missing_item_makes_bid_non_responsive():
    b = bids([("X", "1", 50), ("Y", "1", 100), ("Y", "2", 50)])
    r = rank_bidders(EST, b)
    assert r.iloc[0].bidder == "Y"
    assert not r.set_index("bidder").loc["X", "responsive"]


def test_unbalanced_flagged_both_ways():
    b = bids([("X", "1", 150), ("X", "2", 30)])
    u = unbalanced_items(EST, b, threshold_pct=30)
    assert set(u.item_no) == {"1", "2"}
    assert u.set_index("item_no").loc["1", "deviation_pct"] == 50.0
