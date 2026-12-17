"""python evaluate.py data/engineers_estimate.csv data/bids.csv"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from tender import comparative_statement, rank_bidders, unbalanced_items


def main() -> None:
    p = argparse.ArgumentParser(description="Tender bid comparison")
    p.add_argument("estimate"); p.add_argument("bids")
    p.add_argument("--threshold", type=float, default=30.0, help="Unbalanced-rate threshold %%")
    p.add_argument("--out", default="comparative_statement.xlsx")
    p.add_argument("--chart", default="images/bid_comparison.png")
    a = p.parse_args()

    est, bids = pd.read_csv(a.estimate), pd.read_csv(a.bids)
    cs = comparative_statement(est, bids)
    rank = rank_bidders(est, bids)
    unb = unbalanced_items(est, bids, a.threshold)
    est_total = cs.est_amount.sum()

    print(f"Engineer's estimate: Rs {est_total:,.0f}\n")
    print(rank.to_string(index=False, formatters={"quoted_amount": "{:,.0f}".format}))
    if not unb.empty:
        print(f"\nUnbalanced rates (> {a.threshold:.0f}% from estimate):")
        print(unb[["bidder", "item_no", "description", "deviation_pct", "direction"]].to_string(index=False))

    with pd.ExcelWriter(a.out) as xw:
        rank.to_excel(xw, sheet_name="Ranking", index=False)
        cs.to_excel(xw, sheet_name="Comparative statement", index=False)
        unb.to_excel(xw, sheet_name="Unbalanced items", index=False)

    r = rank.sort_values("quoted_amount")
    fig, ax = plt.subplots(figsize=(8, 4))
    colors = ["#2a9d8f" if ok else "#bbbbbb" for ok in r.responsive]
    ax.bar(r.bidder, r.quoted_amount / 1e7, color=colors)
    ax.axhline(est_total / 1e7, color="#e76f51", ls="--", label="Engineer's estimate")
    for i, (_, x) in enumerate(r.iterrows()):
        ax.text(i, x.quoted_amount / 1e7 * 0.95, f"{x['rank']}\n{x.vs_estimate_pct:+.1f}%", ha="center", va="top", fontsize=10, color="white", fontweight="bold")
    ax.set_ylabel("Quoted amount (Rs Cr)"); ax.set_ylim(0, r.quoted_amount.max() / 1e7 * 1.2)
    ax.set_title("Bid comparison (grey = non-responsive, item missing)")
    ax.spines[["top", "right"]].set_visible(False); ax.legend(frameon=False, loc="upper left")
    fig.tight_layout(); fig.savefig(a.chart, dpi=120)
    print(f"\nSaved {a.out} and {a.chart}")


if __name__ == "__main__":
    main()
