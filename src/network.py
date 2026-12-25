"""Minimum-cost transhipment model solved as a linear program (HiGHS via SciPy)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog

RATE_PER_UNIT_KM = 2.50  # dollars; scenario assumption, see docs/methodology.md


@dataclass
class Solution:
    feasible: bool
    cost: float
    flows: pd.DataFrame
    node_prices: pd.DataFrame


def load(folder) -> tuple[pd.DataFrame, pd.DataFrame]:
    folder = Path(folder)
    nodes, routes = pd.read_csv(folder / "nodes.csv"), pd.read_csv(folder / "routes.csv")
    unknown = set(routes["origin"]) | set(routes["destination"])
    unknown -= set(nodes["node"])
    if unknown:
        raise ValueError(f"Routes mention unknown nodes: {sorted(unknown)}")
    if (routes["distance_km"] <= 0).any() or (nodes["quantity"] < 0).any():
        raise ValueError("Distances must be positive and quantities non-negative")
    return nodes, routes


def solve(nodes, routes, closed=(), rate=RATE_PER_UNIT_KM) -> Solution:
    """Ship at least cost: plants within capacity, hubs in balance, retail demand met.

    `closed` is a collection of (origin, destination) pairs that cannot be used.
    """
    closed = set(closed)
    unknown = closed - set(zip(routes["origin"], routes["destination"]))
    if unknown:
        raise ValueError(f"Cannot close routes that do not exist: {sorted(unknown)}")
    r = routes[[(o, d) not in closed for o, d in zip(routes["origin"], routes["destination"])]].reset_index(drop=True)
    unit_cost = r["distance_km"].to_numpy() * rate

    def net_out(node):
        return (r["origin"] == node).to_numpy(float) - (r["destination"] == node).to_numpy(float)

    plants = nodes[nodes["type"] == "plant"]
    hubs = nodes[nodes["type"] == "hub"]
    retail = nodes[nodes["type"] == "retail"]
    a_ub = np.array([net_out(n) for n in plants["node"]] + [net_out(n) for n in retail["node"]])
    b_ub = np.concatenate([plants["quantity"], -retail["quantity"]]).astype(float)
    a_eq = np.array([net_out(n) for n in hubs["node"]])
    res = linprog(unit_cost, A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=np.zeros(len(hubs)), method="highs")
    if res.status == 2:
        return Solution(False, float("nan"), pd.DataFrame(), pd.DataFrame())
    if res.status != 0:
        raise RuntimeError(res.message)
    flows = r.assign(unit_cost=unit_cost, units=res.x.round(6), cost=(res.x * unit_cost).round(2))
    prices = pd.DataFrame({
        "node": list(plants["node"]) + list(retail["node"]),
        "meaning": ["cost change per extra unit of capacity"] * len(plants)
        + ["cost to serve one more unit of demand"] * len(retail),
        "dollars_per_unit": np.concatenate([res.ineqlin.marginals[:len(plants)],
                                            -res.ineqlin.marginals[len(plants):]]).round(2) + 0.0,
    })
    return Solution(True, float(res.fun), flows[flows["units"] > 1e-6].reset_index(drop=True), prices)


def hub_throughput(sol: Solution, nodes) -> dict:
    hubs = nodes.loc[nodes["type"] == "hub", "node"]
    return {h: float(sol.flows.loc[sol.flows["destination"] == h, "units"].sum()) for h in hubs}


def route_criticality(nodes, routes) -> pd.DataFrame:
    """Close each route in turn and re-solve."""
    base = solve(nodes, routes).cost
    rows = []
    for o, d in zip(routes["origin"], routes["destination"]):
        s = solve(nodes, routes, closed=[(o, d)])
        rows.append({"route": f"{o}->{d}", "feasible": s.feasible, "cost": s.cost,
                     "increase": s.cost - base, "increase_pct": 100 * (s.cost / base - 1)})
    return pd.DataFrame(rows).sort_values("increase", ascending=False).reset_index(drop=True)
