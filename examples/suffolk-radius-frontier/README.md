# How far must a modeled catchment extend?

A service radius is an assumption planners can question. This example inverts the existing facility-location solver to find the shortest straight-line distance that meets two coverage targets together. Each scenario uses the same [ten-tract CDC PLACES snapshot and checksum](../data/cdc-places/cdc-places-7ccf6e7d6dc3.manifest.json) as the main [Suffolk decision brief](../outputs/suffolk-heat-access/decision-brief.md).

One budget allows one site at $8,000. A $16,000 budget permits up to two sites. Distances connect tract centroids. Each modeled need weight multiplies total tract population by estimated prevalence of lacking transportation. The priority group comprises the three tracts with the highest prevalence, with estimated need and tract code breaking ties. Both coverage measures are shares of estimated need within their respective groups.

For each site combination, calculate the nearest-site distance for every origin. The weighted distance quantile gives the smallest radius that reaches a target. Take the larger of the overall and priority radii, then select the combination with the smallest resulting radius. Ties favour more estimated need reached, fewer sites and lexical tract codes. For each of the 40 scenarios, the original forward solver verifies the chosen plan at its unrounded radius and checks that no plan qualifies at the previous distance breakpoint.

[All scenarios and selected tracts](frontier.csv) · [Solver and independent checks](study.py)

At 75% overall and 60% priority, raising the site cap from one to two cuts the required geographic radius by 322 metres. That difference describes a coverage model using ten candidate centroids. A local deployment decision would also need travel routes, accessible buildings, operating capacity and community priorities.

```sh
python -m pip install -e .
python examples/suffolk-radius-frontier/study.py --check
```

Run without `--check` to regenerate the CSV. `plot.py` uses Matplotlib to render the heatmaps.
