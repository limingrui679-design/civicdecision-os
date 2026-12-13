# What changes when people follow mapped paths?

For Suffolk County's two original sites, a 2.5 km circle covers 89 tract centers. Following mapped pedestrian routes within the same distance reaches 62. The 27 lost tracts account for **14.20 percentage points** of modeled demand. A fresh search over 24,531 pairs restores 3.85 points. The new pair reaches 13 additional tracts and loses 10 others.

| Assumed speed for 30 minutes | Original sites on foot | Best radius pair at this speed, on foot | Best network pair |
| --- | ---: | ---: | ---: |
| 3 km/h | 15.51% | 16.81% | 19.89% |
| 4 km/h | 24.42% | 27.11% | 28.95% |
| 5 km/h | 35.74% | 35.74% | 39.59% |

We retained the [previous study's](../replication/README.md) 222 tract centers and transportation hardship weights from [CDC PLACES](https://data.cdc.gov/d/yjkw-uj5s). Each pair maximizes the estimated demand served once, with unlimited capacity. Higher coverage in the original priority group and then ascending tract IDs break ties. The radius benchmark reproduces the two original locations and their coverage.

At 5 km/h the sites change from tracts 25025070901 and 25025092300 to 25025080601 and 25025091900. On the network, coverage for the priority group rises from 50.00% to 64.27% while coverage for the other group falls from 25.58% to 22.01%. [Results](results.json) list gained, lost and radius-only tracts at every speed.

## Network and limits

We used [Geofabrik's January 2026 Massachusetts archive](https://download.geofabrik.de/north-america/us/massachusetts-260101.osm.pbf), clipped to a box extending over 5 km beyond the tract centers. The walking graph retains paths, steps, pedestrian streets and selected road classes. It excludes tagged private or forbidden access, applies foot-specific direction restrictions and admits cycleways with explicit pedestrian permission. The code gives the full filters. A mapped road may lack a sidewalk.

The largest weak component has 1,016,196 nodes and 2,251,510 directed edges. Each center connects to its nearest retained node by a straight segment, median length 19.9 m. Five connectors exceed 100 m. Excluding origins and destinations with these long connectors while keeping the denominator fixed leaves the 5 km/h result unchanged. We use directed shortest paths including both connectors. A tract reaches its own candidate site at zero distance. The 4,026 other directed routes within 2.5 km all satisfy the great-circle lower bound. Mapped distances and assumed speeds cannot establish actual travel times, crossing delays, accessible entrances or individual use.

## Reproduction

The first command uses standard-library Python 3.11 or later. It checks all three input hashes, recalculates the optima and verifies the complete output. To regenerate the network projection, download the linked PBF and run the second command with osmium 4.4.0, SciPy 1.15.3 and NumPy 2.1.3. Both commands run from the extension directory. Omit `--check` to regenerate outputs.

```sh
python -B experiment.py --root /path/to/civicdecision-os --check
python -B extract.py --root /path/to/civicdecision-os --pbf /path/to/massachusetts-260101.osm.pbf --check
```

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), distributed by Geofabrik. The derived route and connector data in [walk.csv](walk.csv) and [graph.json](graph.json) are available under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The PBF SHA-256 is `908984fb6c69d332d3cc83b82e0b350131a64a84167ab8285f24e12035fb1c40`.
