# Does the original placement transfer across Suffolk County?

[Explore the paired plans](https://limingrui679-design.github.io/civicdecision-os/county-access.html) · [All 18 comparisons](../../docs/county-access.json) · [CDC extraction and checksum](source.json)

The ten original candidate tracts are the first ten records by GEOID. The remaining 212 are a geographic expansion of the same CDC PLACES 2025 release. Verify that every common source field agrees for the ten retained records. Freeze the locations for the original 75% overall and 60% priority targets before examining the full county.

The adult-population times transportation-hardship prevalence proxy matches the adult denominator of the CDC estimate. Priority means the top county quartile by prevalence, with ties resolved by proxy weight and tract ID. Apply the identical county weights to every frozen and redesigned plan. The two county benchmarks enumerate all 222 individual centroids or 24,531 distinct pairs and maximize either total or priority-group weight inside the service radius. The other measure breaks ties before tract ID. For every chosen plan the replay independently checks coverage via nearest-site distances.

At two sites and 2.5 km, the frozen locations cover 7.13% of county need and 3.47% among the additional tracts. Re-optimising county-wide for total need covers 49.94% and 51.91%, respectively. Optimising priority need reaches 77.21% of the priority group versus 72.37% for the total-first rule, at a lower overall share of 46.98%. The county redesign sees the full geography. Its performance describes the attainable comparison on these tracts. The original sample is contiguous in the source ordering. Straight-line catchments and hypothetical facilities represent planning scenarios.

From the repository root, run `python examples/suffolk-county-transfer/replay.py --check` after installing the package. The pinned CDC query selects six public fields for county 25025 in tract order. It returned 222 unique tracts, below its 10,000-record page limit.
