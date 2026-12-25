# Methodology

## Model

- **Decision:** units shipped on each route, zero or more.
- **Objective:** minimise the sum of units × distance × rate.
- **Plants:** net outflow is at most capacity.
- **Hubs:** inflow equals outflow. Freight may move between hubs.
- **Stores:** net inflow is at least demand.

There are 24 allowed routes: plant to hub, hub to hub, and hub to store. The original workbook used a full 13 × 13 grid with invalid routes forced to zero. Listing only the valid routes gives the same answer with a smaller model.

## Freight rate

| Component | $ per km |
| --- | --- |
| Fuel | 0.60 |
| Driver | 0.80 |
| Maintenance and depreciation | 0.50 |
| Overheads | 0.30 |
| Total | 2.20 |

The total is rounded up to $2.50 to allow for delays. These are estimates, not quotes from a carrier.

## Shadow prices

The solver reports how much the total cost would change if a constraint moved by one unit. For a plant, that is the value of extra capacity. For a store, it is the cost of serving one more unit. These values hold for small changes only.

## Disruption tests

A closed route is removed and the network is solved again. `reports/route_criticality.csv` repeats this for every route on its own.
