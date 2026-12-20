# CivicDecision OS

Compare public-service locations under explicit budget and access targets, then export the calculations in a DecisionPack. [**Live Demo**](https://civicdecision-os.limingrui2.chatgpt.site/) · [Architecture and checks](product/) · [Mobile view](product/screens/mobile.png) · [Browse the documentation](https://limingrui679-design.github.io/civicdecision-os/)

**Suffolk County access atlas.** Choose two sites and a 2.5 km radius. Switch from countywide need to priority areas to see which tracts gain coverage.

[![Suffolk County site plans with estimated transport hardship coverage](product/screens/desktop.png)](https://civicdecision-os.limingrui2.chatgpt.site/)

[![Minimum service radius for 40 budget and coverage combinations](examples/suffolk-radius-frontier/frontier.svg)](examples/suffolk-radius-frontier/)

## What can a second site change?

In a ten-tract Suffolk County sample, covering **75% of modeled overall need and 60% of priority need** takes a minimum centroid radius of **1.413 km with one site** or **1.091 km with two**. At a fixed 1.25 km standard, only the two-site budget meets both targets. The analysis checks each threshold against every permitted alternative. [Reproduce the frontier](examples/suffolk-radius-frontier/) · [See all 40 results and selected tracts](examples/suffolk-radius-frontier/frontier.csv)

**[Commit to one pair across walking speeds](examples/suffolk-walking-choice/)** · On 4,026 directed routes the worst coverage gap falls from 7.20 to 3.11 points. A two-point safeguard for each group leaves only two possible pairs, and just one still meets it under a second demand measure.

## Explore the project

[Compare the ten-tract plan against all 222 county tracts →](https://limingrui679-design.github.io/civicdecision-os/county-access.html) · [CDC records and exact enumeration](examples/suffolk-county-transfer/)


| Work with | Open |
|---|---|
| Candidate sites, policy constraints, budgets and sensitivity | [Suffolk decision brief](examples/outputs/suffolk-heat-access/decision-brief.md) |
| Source provenance, verification and DecisionPack interfaces | [Project guide](PROJECT_GUIDE.md) |
| Installation and example commands | [Run the reference case](PROJECT_GUIDE.md#start-in-three-steps) |
| Source data and licensing | [Data attribution](docs/DATA_ATTRIBUTION.md) · [MIT license](LICENSE) |
