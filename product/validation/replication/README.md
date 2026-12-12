# What transfers when the definition of need changes?

We replicated the Suffolk study, then applied the four site selection rules to **all 13 other Massachusetts counties**. Across 1,375 tracts and 129,975 candidate pairs outside Suffolk, the robust rule gave both groups more protection under stress. The same rule sacrificed reach at baseline, with no capacity limit and a 2.5 km catchment.

| Policy | Mean transport floor | Mean mobility floor | Mean mobility coverage at baseline |
| --- | ---: | ---: | ---: |
| Total first | 9.69% | 7.78% | 27.89% |
| Priority first | 8.16% | 6.63% | 26.65% |
| Balanced | 12.91% | 10.34% | 23.57% |
| Robust | 15.05% | 12.17% | 22.24% |

The mobility floor improved in 11 counties and tied in Dukes and Nantucket. The mean difference of 4.38 percentage points ranges from 3.80 to 4.75 points when omitting one county at a time. This is a sensitivity range. Each county counts once, so a small island county has the same weight as Middlesex. See [results.json](results.json) for every tract pair and county outcome in the four selected plans.

## Design

The [original two-site study](../README.md) defines the four objectives, travel multipliers and capacity limits. We used every candidate pair within each county. Estimated transportation hardship times adult population sets each tract's demand. The highest quarter of tracts by prevalence, rounded up, forms the priority group. Demand and ascending tract code break prevalence ties. The reference case uses a 2.5 km radius at tract centroids with unlimited capacity.

After each rule selected its two sites, we froze the sites and group membership. Only then did we replace transportation hardship with [mobility disability prevalence](https://www.cdc.gov/places/measure-definitions/disability.html), a measure of serious difficulty walking or climbing stairs. The proxy check asks whether a transportation-based decision still protects both original groups under this different distribution of demand. It leaves room for assignments to adapt within each scenario.

For each group, coverage is the share of its estimated demand that can be served. A county's floor is the worst of the 18 scenario-specific guarantees, each defined as the highest service rate achievable for both groups at once. Travel factors of 1, 1.25 and 1.5 combine with site capacities of 12,000 and 18,000 proxy units. Demand either stays fixed or rises 25% for one group. The cut-based calculation is checked independently by augmenting flow on reachability classes. For each of 2,016 county, plan, proxy and stress combinations, the reported guarantee must be feasible and an increase of 0.000001 in fraction must fail. Suffolk must reproduce the original four pairs and their reported transportation floors.

Both proxies come from the same release and may be correlated. The results describe fixed assumptions about a divisible resource, centroid distances and capacity. They give no estimate of actual visits, building suitability, or program effects.

## Reproduce

From this directory with Python 3.11 or later, run the following command. The standard library suffices.

```sh
python -B experiment.py --root /path/to/civicdecision-os --check
```

The script verifies the SHA-256 of [massachusetts.csv](massachusetts.csv), then recomputes the plans and compares the complete result. Omit `--check` to regenerate it.

The seven fields are a projection of [CDC PLACES 2025 census tract estimates](https://data.cdc.gov/d/yjkw-uj5s), ordered by tract ID. Percentages use crude prevalence. To audit the projection, download the [selected public fields](https://data.cdc.gov/resource/yjkw-uj5s.json?%24select=countyname%2Ctractfips%2Ctotalpop18plus%2Clacktrpt_crudeprev%2Cmobility_crudeprev_%2Cgeolocation&%24where=stateabbr%3D%27MA%27&%24limit=10000&%24order=tractfips) as `ma.json` and append `--source ma.json` to the command. It rebuilds the CSV and compares every byte. The archived response SHA-256 is `43dad53c9ddd96f0e6f20e65773bbdb2f3449bc4ac910b99f7938ca256dd0f96`.
