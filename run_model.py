"""Solve the base network, a two-route disruption, and every single-route closure.

    python run_model.py
    python run_model.py --close P3-T1 T2-R6
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from src.network import hub_throughput, load, route_criticality, solve

ROOT = Path(__file__).parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data"))
    ap.add_argument("--close", nargs="*", metavar="FROM-TO", help="default: P3-T1 T2-R6")
    ap.add_argument("--out", help="default: reports/, or reports/custom/ when --close is given")
    args = ap.parse_args()
    out = Path(args.out) if args.out else ROOT / "reports" / ("custom" if args.close is not None else "")
    if args.close is None:
        args.close = ["P3-T1", "T2-R6"]
    out.mkdir(parents=True, exist_ok=True)
    nodes, routes = load(args.data)
    closed = [tuple(c.split("-")) for c in args.close]

    base, hit = solve(nodes, routes), solve(nodes, routes, closed)
    base.flows.to_csv(out / "base_flows.csv", index=False)
    base.node_prices.to_csv(out / "base_node_prices.csv", index=False)
    summary = {"base_cost": round(base.cost, 2), "closed_routes": args.close, "disrupted_feasible": hit.feasible,
               "base_hub_units": hub_throughput(base, nodes)}
    if hit.feasible:
        hit.flows.to_csv(out / "disrupted_flows.csv", index=False)
        summary |= {"disrupted_cost": round(hit.cost, 2), "increase": round(hit.cost - base.cost, 2),
                    "increase_pct": round(100 * (hit.cost / base.cost - 1), 2),
                    "disrupted_hub_units": hub_throughput(hit, nodes)}
    crit = route_criticality(nodes, routes)
    crit.round(2).to_csv(out / "route_criticality.csv", index=False)
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    print("Base plan\n" + base.flows.to_string(index=False))
    print("\nNode prices\n" + base.node_prices.to_string(index=False))
    print("\nMost costly single closures\n" + crit.head(8).round(2).to_string(index=False))
    print("\n" + json.dumps(summary, indent=2))


if __name__ == "__main__":
    pd.set_option("display.width", 140)
    main()
