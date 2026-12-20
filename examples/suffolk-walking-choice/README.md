# Two sites before the walking standard is known

A planner can commit to only one pair. Choosing the best locations for a 2.5 km walk leaves a **3.57 percentage point** shortfall at 2.087 km. Minimizing the largest shortfall across the whole 1.5–2.5 km range reduces it to **3.11 points**. That choice gives up 2.12 points at 2.5 km. The two best locations depend on which guarantee matters.

## Whose access changes?

For each distance, the benchmark can choose the best of 24,531 pairs. The shortfall of a fixed pair is the difference in percentage points of total weighted need covered, measured at the **same distance**. Separately, each group's loss compares that group with its own coverage under the original radius pair on the walking network. The two groups are the 56 highest transport hardship tracts and the remaining 166. Each column shows its own worst distance.

| Rule for choosing two sites | Largest shortfall | Largest loss in priority group | Largest loss elsewhere | Shortfall after changing demand measure |
|---|---:|---:|---:|---:|
| Original radius pair | 7.20 | 0 | 0 | 5.18 |
| Fit at 2.5 km | 3.57 | 0 | 8.98 | 4.74 |
| Minimize maximum shortfall | 3.11 | 0 | 5.27 | 3.66 |
| Limit each group's loss to 5 points | 3.36 | 0 | 4.54 | 3.94 |
| Limit each group's loss to 2 points | 4.76 | 0.25 | 1.76 | 4.22 |

**A tighter guarantee can be fragile.** Just two pairs meet the two-point limit under transportation hardship, including the original one. Freeze the selected locations and groups, then change the weights to mobility disability. The alternative now loses up to **4.68 points** outside the priority group. Only the original pair satisfies that limit under both measures. This is a sensitivity check within Suffolk County. Both indicators come from the same PLACES release.

## Reproduce the decision

The [directed route study](../../product/validation/extension/) provides 4,026 paths plus free access at the home tract. The [CDC estimates](../../product/validation/replication/) supply population times crude prevalence. The priority group uses transportation prevalence, then weighted need, then tract code. All pairs use the same candidates and unlimited capacity. The range represents 30 minutes at assumed speeds of 3–5 km/h. Modeled access cannot establish whether someone could or did use a particular route.

The sweep uses integer millimetres and population times tenths of a percent. A tract contributes once, when its nearer site becomes reachable. All ties enter together. The lower endpoint and 1,273 later route lengths cover every distinct state. Only an increase in the best achievable score can raise a fixed plan's shortfall. Only an improvement in the original pair can tighten a group's constraint. Smaller tract codes break equal objectives.

Run from the repository root with standard Python 3.11 or later.

```sh
python examples/suffolk-walking-choice/study.py --check
python examples/suffolk-walking-choice/certificate.py
python examples/suffolk-walking-choice/test_study.py
```

The [certificate](certificate.py) reads the tracts and routes directly. For every interval of constant best coverage it checks a pair attaining that score at the start and an upper bound on every pair at the last millimetre. A separate binary search over each pair's sorted paths verifies the winners, group constraints and worst thresholds in [results.json](results.json). Remove `--check` only to regenerate the results.

Route data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Source hashes, access rules and extraction instructions are in the linked route study.
