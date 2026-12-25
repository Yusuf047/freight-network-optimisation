from pathlib import Path

import pandas as pd
import pytest

from src.network import hub_throughput, load, route_criticality, solve

NODES, ROUTES = load(Path(__file__).parents[1] / "data")


def test_base_and_disrupted_costs():
    assert solve(NODES, ROUTES).cost == pytest.approx(328_805)
    assert solve(NODES, ROUTES, [("P3", "T1"), ("T2", "R6")]).cost == pytest.approx(364_385)


def test_plan_respects_capacity_balance_and_demand():
    s = solve(NODES, ROUTES)
    out = s.flows.groupby("origin")["units"].sum()
    into = s.flows.groupby("destination")["units"].sum()
    q = NODES.set_index("node")["quantity"]
    for n in NODES.loc[NODES["type"] == "plant", "node"]:
        assert out.get(n, 0) <= q[n] + 1e-6
    for n in NODES.loc[NODES["type"] == "hub", "node"]:
        assert out[n] == pytest.approx(into[n])
    for n in NODES.loc[NODES["type"] == "retail", "node"]:
        assert into[n] == pytest.approx(q[n])
    assert sum(hub_throughput(s, NODES).values()) == pytest.approx(890)


def test_small_network_with_known_answer():
    nodes = pd.DataFrame({"node": ["P1", "T1", "R1"], "type": ["plant", "hub", "retail"], "quantity": [10, 0, 4]})
    routes = pd.DataFrame({"origin": ["P1", "T1"], "destination": ["T1", "R1"], "distance_km": [10.0, 5.0]})
    assert solve(nodes, routes, rate=2).cost == pytest.approx(4 * 15 * 2)


def test_impossible_demand_is_reported_not_hidden():
    assert not solve(NODES, ROUTES, [("T1", "R6"), ("T2", "R6")]).feasible


def test_closing_a_route_never_saves_money():
    assert (route_criticality(NODES, ROUTES)["increase"].dropna() >= -1e-6).all()


def test_unknown_route_is_rejected():
    with pytest.raises(ValueError):
        solve(NODES, ROUTES, [("P1", "R1")])
