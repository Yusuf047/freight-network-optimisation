![Freight Network Optimisation](docs/banner.svg)

# Freight Network Optimisation

**Python · SciPy (HiGHS) · pandas · linear programming**

What is the cheapest way to ship goods from five plants, through two hubs, to six retail locations in Victoria, and which routes can the network least afford to lose?

**Answer:** the least-cost plan is **$328,805**. Losing two busy routes at once raises cost by 10.8%, but losing the single route from Truganina to Ballarat costs slightly more, at **11.0%**.

![Base and disrupted shipping plans](reports/figures/flow_plan.png)

## Results

| | Base plan | Two routes closed |
| --- | --- | --- |
| Total cost | $328,805 | $364,385 (+10.82%) |
| Units through Truganina | 570 | 740 |
| Units through Dandenong South | 320 | 150 |
| Demand met | 890 of 890 | 890 of 890 |

- **The busiest routes are not the most critical ones.** I first tested two high-volume routes, Ballarat to Truganina and Dandenong South to Traralgon. Closing every route in turn shows that four Truganina-to-store routes matter more than either of them.
- **Extra capacity is worth most in Melbourne.** One more unit there would save $381. Shepparton is not used in the base plan, so more capacity there is worth nothing.
- **Traralgon is the most expensive store to serve,** at $817.50 for one more unit.

![Cost increase if one route closes](reports/figures/closure_cost.png)

## What I did

Individual project. I chose the locations, derived the freight rate, collected the road distances, formulated the linear program, solved it in Excel Solver, and designed the two-route disruption test.

For this repository the model was rebuilt in Python and gives the same costs as the workbook. The rebuild also settled a labelling error: one summary table in the original showed $3,288.05, which was in hundreds of dollars. The route-by-route closure test and automated checks were added at this stage. The rebuild and documentation were AI-assisted.

## Skills shown

| Skill | Where to see it |
| --- | --- |
| Formulating a transhipment problem as a linear program | [`src/network.py`](src/network.py), [`docs/methodology.md`](docs/methodology.md) |
| Reading shadow prices as business information | [`base_node_prices.csv`](reports/base_node_prices.csv) |
| Scenario and resilience analysis | [`route_criticality.csv`](reports/route_criticality.csv) |
| Building a cost rate from its components | [`docs/methodology.md`](docs/methodology.md) |
| Testing an optimiser against known answers | [`tests/test_network.py`](tests/test_network.py) |

## Data

[`data/nodes.csv`](data/nodes.csv) holds illustrative capacities and demands. [`data/routes.csv`](data/routes.csv) holds 24 approximate road distances, looked up by hand from an online map in 2026. The company is fictional.

## Method

The model chooses how many units to send along each route to minimise distance × $2.50 per unit per km. Plants cannot exceed capacity, hubs must send out what they receive, and every store's demand must be met.

## Validation

- Costs match the original spreadsheet for both scenarios.
- A three-node network with a known answer is solved correctly.
- Tests confirm that capacity, hub balance and demand hold in the solution, that impossible demand is reported as infeasible, and that closing a route never makes the plan cheaper.

## Limitations

- **The rate treats one unit as one truckload.** It comes from a per-truck cost, so the dollar totals are illustrative. Relative comparisons between routes are more reliable.
- Goods must pass through a hub. Freight from the Ballarat plant travels to Truganina and back to reach the Ballarat store, so direct delivery would be the first thing to explore next.
- Demand, capacity and cost are fixed, and hubs have no capacity limit or handling charge.
- The distances were not re-checked for this repository.

## Run it

```bash
git clone https://github.com/Yusuf047/freight-network-optimisation.git
cd freight-network-optimisation
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python run_model.py                    # about 1 second
python run_model.py --close T1-R4      # your own closure, saved to reports/custom/
python make_figures.py
```

Tested on Python 3.13. No API keys are needed. To run the checks:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m ruff check .
```

## Files

| Path | Purpose |
| --- | --- |
| `src/network.py` | Data checks, linear program, shadow prices, closure test |
| `run_model.py` | Command-line run that writes every report |
| `data/` | Locations, capacities, demands and distances |
| `reports/` | Saved plans, prices and figures |

## Licence

The code is released under the [MIT licence](LICENSE).

This is a postgraduate coursework project, not a production planning system.
