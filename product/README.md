# Suffolk County access atlas

[**Live Demo**](https://civicdecision-os.limingrui2.chatgpt.site/) · [Desktop](screens/desktop.png) · [Mobile](screens/mobile.png) · [Verification workflow](../.github/workflows/product.yml)

### Does the pilot plan transfer to the whole county?

1. Set **two sites** and a **2.5 km** radius. The ten-tract pilot locations, kept fixed, cover **7.13%** of modeled county need. Reoptimizing for all 222 tracts reaches **49.94%**.
2. Choose the priority view. The overall-first plan covers **72.37%** of priority need. The priority-first plan reaches **77.21%**, with overall coverage of **46.98%**. Changing the objective changes the selected sites even though the budget and service radius stay fixed.
3. Highlight the 56 priority tracts, select a tract and compare the centers reached by each plan. The 12 outlines without matched study points provide geographic context.
4. In the separate ten-tract pilot, set 75% overall and 60% priority coverage. The minimum centroid radius falls from **1.413 km** for one site to **1.091 km** for two. Open the infeasible example to see why a recommendation can be withheld.

Weights combine the adult population and the published prevalence of transportation hardship. The model counts each covered center once, including where two radii overlap. It measures a geographic proxy. Street travel times, site availability and operating capacity require local data.

## Who changes coverage?

The map compares the overall-first and priority-first plans at the same radius and site count. Each of the 222 tract centers belongs to exactly one group. The graphic separates gains, losses, shared coverage and centers outside both plans. Select **Trace changes** to see the identities on the map. These counts give every tract one vote, while the coverage percentages weight tracts by modeled need.

## From evidence to the screen

```mermaid
flowchart TD
    A["CDC PLACES and tract centroids"] --> B["Weighted need and priority set"]
    B --> C["Enumerate one or two sites at three radii"]
    C --> D["Frozen, overall and priority plans"]
    E["Census outlines"] --> F["Interactive atlas"]
    D --> F
    G["Ten-tract pilot"] --> H["Minimum radius for 40 targets"]
```

[CDC inputs and county study](../examples/suffolk-county-transfer/) · [Pilot frontier](../examples/suffolk-radius-frontier/) · [Map controls](../web-demo/app/county.tsx)

The independent solver enumerates 74,259 candidate sets across three radii, reproduces 18 plans and checks all 40 pilot targets. Browser tests compare the exact set of highlighted tract IDs, all 54 coverage readouts and the priority overlay against those results. They also exercise the infeasible decision.

#### Rebuild the map outlines

Ordinary runs use the checked-in boundaries. To regenerate them, install `pyshp==3.1.14` and `shapely==2.2.0` in a separate environment, download the [2023 Massachusetts cartographic file](https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_25_tract_500k.zip) and run `python3 product/rebuild.py --shapes cb_2023_25_tract_500k.zip`. The checker verifies the Census archive digest before comparing the full geometry. Include `--write` only for an intentional refresh.

## Reproduce the public build

Run from the repository root with Python 3.12, Node.js 22, Bash and Google Chrome. The research checks use the committed public data and run offline.

```sh
python3 -B product/rebuild.py
python3 -B product/manifest.py
npm ci --prefix product --ignore-scripts
npm ci --prefix web-demo
npm --prefix web-demo run build
bash product/check.sh
```

The browser runs at 320, 390, 768, 1024 and 1440 pixels. The mobile and desktop runs exercise every decision control in the main study. Screenshots and the JSON report stay under `product/.artifacts/`.

Compare an existing release with the current checkout using `PRODUCT_URL=https://civicdecision-os.limingrui2.chatgpt.site node product/browser.mjs`. The test fetches each public file and compares its bytes against the local copy. The [release manifest](https://civicdecision-os.limingrui2.chatgpt.site/studies/release.json) identifies the study revision and gives SHA-256 digests for the runtime inputs and public data. The manifest excludes itself.

After an intentional study refresh, run `python3 product/rebuild.py --write`, review the changes, refresh digests with `python3 product/manifest.py --record` and repeat the checks. The default commands leave published inputs untouched.

<details>
<summary>Desktop and phone previews</summary>

[![Suffolk County site plans with estimated transport hardship coverage](screens/desktop.png)](https://civicdecision-os.limingrui2.chatgpt.site/)

<img src="screens/mobile.png" alt="Suffolk County access atlas on a phone" width="310">

</details>

## Which two sites hold up under pressure?

A plan chosen for the toughest conditions raises the weaker group’s worst coverage from 16.02% to 22.65%. Under ideal conditions, total coverage falls from 49.94% to 40.29%.

[Open the comparison](https://civicdecision-os.limingrui2.chatgpt.site/?study=worst-case) · [Data and method](validation/README.md) · [Recomputed results](validation/results.json)

### Share a map alongside a chart

Pick a site plan and inspect a tract. Open Study, choose a comparison and adjust its reference line. **Copy chart and map link** saves the chart, reference line, site count, radius, allocation rule, coverage group, tract GEOID, map overlays and pilot targets. Open the link and press Escape to return to the saved map. The stress test uses its own two-site assumptions. Changing the map does not recompute that experiment.

A versioned plan accepts only settings available in the controls. An unknown tract or malformed plan restores the default map. The link excludes unrelated query parameters.

## Do two sites still protect both groups under a new measure?

Across 13 new counties, robust siting lifted the mean worst-case group coverage from 7.78% to 12.17% for mobility difficulty. It beat total-first in 11 counties and tied in 2. Uncapped overall coverage fell from 27.89% to 22.24%.

Using CDC PLACES, each policy chose two sites per county from 129,975 pairs in total, using transportation hardship. We kept the sites and priority groups fixed, switched demand weights to mobility difficulty and averaged each county's lowest group coverage across 18 scenarios. Suffolk served only as a replication check.

Both measures are modeled estimates from the same release. The exercise tests a change of proxy and geography. It cannot establish actual trips, parcel feasibility or service use.

[Compare the results](https://civicdecision-os.limingrui2.chatgpt.site/?replica=0.0) · [Reproduce the check](validation/replication/README.md) · [Aggregate results](validation/replication/results.json)

## Do the same two sites work on a walking network?

With 30 minutes at 5 km/h, modeled coverage in Suffolk County fell from 49.94% by radius to 35.74% on foot at the same sites. Choosing two new sites recovered 3.85 percentage points but lost coverage in 10 tracts.

We held the two original locations fixed, then searched 24,531 pairs again using directed paths from 222 tract centers on OpenStreetMap. Each plan uses the same CDC PLACES demand estimates and unlimited capacity. We repeated the comparison at 3 and 4 km/h and tested long connections to the network.

Speeds are assumed. Routes use mapped paths and road segments with straight connections. The model lacks crossing delays, doorways and observed travel times.

[Explore all 9 comparisons](https://civicdecision-os.limingrui2.chatgpt.site/?test=0.0) · [Run the experiment](validation/extension/README.md) · [Inspect the results](validation/extension/results.json)

Run `python3 product/validation/extension/views.py --check` from the repository root with Python 3.11+ to compare every chart with the checked results. Omit `--check` to rebuild the views.
