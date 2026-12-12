# Which pair protects both groups when travel and demand change?

Across 18 planning scenarios, the robust pair covers at least **22.653%** of each group's estimated need. The total-first pair guarantees 16.016% under the same stresses. This extra protection comes at a cost. At baseline the robust pair covers 40.293% of county need, compared with 49.939% for the total-first pair.

| Two-site objective | Baseline overall | Baseline priority | Baseline other tracts | Lowest group coverage over 18 stresses |
| --- | ---: | ---: | ---: | ---: |
| County total | 49.939% | 72.370% | 33.959% | 16.016% |
| Priority tracts | 46.976% | 77.214% | 25.434% | 8.698% |
| Baseline group minimum | 41.128% | 44.081% | 39.024% | 14.989% |
| Worst group across stresses | 40.293% | 52.981% | 31.253% | 22.653% |

The final pair uses the centroids of tracts 25025010404 and 25025100500. This is a planning exercise. The model says nothing about parcel feasibility, real routes or uptake.

## Reproduce

From this file's directory, run the following with standard-library Python 3.11 or later.

```sh
python study.py --root /path/to/civicdecision-os --check
```

Omit `--check` to regenerate [results.json](results.json). The input is the hash-checked `examples/suffolk-county-transfer/cdc-places.json` projection of [CDC PLACES 2025 census tract estimates](https://data.cdc.gov/d/yjkw-uj5s) for Suffolk County, Massachusetts. Its neighboring `source.json` records the query.

## Group definitions and stress choices

Multiply each tract's adult population by estimated transportation hardship prevalence. The baseline total is 77,441.921 proxy units. Rank the 222 tracts by prevalence, then need, then ascending tract ID. The first 56 are the priority group throughout. The other 166 form a second disjoint group. A group's coverage is served proxy weight divided by its scenario-specific total.

The baseline uses 2.5 km great-circle catchments and unlimited capacity. Stress scenarios cross travel multipliers of 1, 1.25 and 1.5 with capacities of 12,000 and 18,000 units per site and three demand cases. Demand is unchanged, raised 25% in priority tracts, or raised 25% elsewhere. Multipliers apply to centroid distance before checking the same 2.5 km limit. These are explicit hypotheses. They are neither fitted route distances nor observed demand shocks.

## Shared capacity and exact search

Service can split across eligible sites. Fix locations before the scenario and allow assignments to adjust afterward. For any group or both groups together, let X and Y be demand within reach of each site, U the union counted once, and C the common capacity. The maximum flow is the smallest of U, C + X, C + Y and 2C. These are the four cuts from placing neither, one or both sites on the source side.

Call the two single-group maxima P and O, and the combined maximum T. At throughput T the priority group's allocation lies between T − O and P. Clamping its proportional allocation into that interval maximizes the lower of the two service rates. The script independently checks these allocations by routing demand through each tract for all 76 displayed plan and scenario combinations.

Enumerate 24,531 distinct pairs. Resolve baseline ties by the other group's outcome or total throughput, then source order. The robust plan maximizes the lowest group rate across all 18 stresses, then the mean group minimum and baseline total. The JSON's `best_floor` allows a different pair for each scenario and is an upper benchmark. The reported worst-case guarantee covers only the defined finite grid.

### Inspect the published figures

[Open the interactive study](https://civicdecision-os.limingrui2.chatgpt.site/?study=worst-case). The target control changes the decision threshold on a fixed comparison. The values in the table and downloaded chart use the same rows. From this directory, run `python3 figures.py --check` to compare computed results with the published panels. Run `node cover.mjs preview.png` with Chrome installed after installing the product’s pinned Playwright dependency to render the social preview. The readout uses the same numeric data as the study. The main experiment retains its own settings when the study closes.
