"""Test two frozen site locations and reoptimize on directed pedestrian routes."""

import argparse
import csv
import hashlib
import io
import json
import math
from itertools import combinations
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
WALKS = "f867c733ed50355f8ac38f9297674db15e3f37969ebb774b63442eaf374839d8"
GRAPH = "508e35b5844b7a508b929ba27d84939777781f8d2100ac6b8757fa544044d75a"
PLACES = "5c1f10ae89fae7ad47d0de8483b86b43a16d78fcd7c8f25c12738a8aeec5f4e7"


def read(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Input changed: {path.name}")
    return raw.decode()


def circle(a, b):
    x, y = a
    u, v = b
    h = math.sin((v - y) / 2) ** 2 + math.cos(v) * math.cos(y) * math.sin((x - u) / 2) ** 2
    return 12742017.6 * math.asin(math.sqrt(h))


def run(root):
    prior = root / "product/validation/replication"
    rows = list(csv.DictReader(io.StringIO(read(prior / "massachusetts.csv", PLACES))))
    tracts = {r["tract"]: r for r in rows if r["county"] == "Suffolk"}
    ids = sorted(tracts)
    assert len(ids) == 222
    graph = json.loads(read(HERE / "graph.json", GRAPH))
    connectors = graph["connectors_m"]
    assert sorted(connectors) == ids
    positions = {
        k: tuple(map(math.radians, [float(r["lon"]), float(r["lat"])])) for k, r in tracts.items()
    }
    rates = {i: round(10 * float(tracts[i]["transport_pct"])) for i in ids}
    w = {i: rates[i] * int(tracts[i]["adults"]) for i in ids}
    vulnerable = set(sorted(ids, key=lambda k: (-rates[k], -w[k], k))[: math.ceil(len(ids) / 4)])
    straight = {(i, j): circle(positions[i], positions[j]) for i in ids for j in ids}
    paths = {(i, i): 0.0 for i in ids}
    for row in csv.DictReader(io.StringIO(read(HERE / "walk.csv", WALKS))):
        key = row["from_tract"], row["to_tract"]
        d = float(row["metres"])
        assert key not in paths and straight[key] <= d + 0.001 and 0 <= d <= 2500
        paths[key] = d
    anchor = json.loads((prior / "results.json").read_bytes())
    previous = anchor["details"]["counties"]["Suffolk"]["plans"]
    fixed = tuple(previous[0]["sites"])

    def compare(limit, strict=False):
        # Travel from origin i to facility j. A missing route is beyond this grid
        # or disconnected. The strict sensitivity drops long terminal connectors.
        def reach(distance):
            by_site = {j: set() for j in ids}
            for (i, j), d in distance.items():
                if d <= limit and (not strict or max(connectors[i], connectors[j]) <= 100):
                    by_site[j].add(i)
            return by_site

        lines, routes = reach(straight), reach(paths)

        def select(by_site):
            def rank(pair):
                group = by_site[pair[0]] | by_site[pair[1]]
                return sum(w[i] for i in group), sum(w[i] for i in group & vulnerable)

            return max(combinations(ids, 2), key=rank)

        line_best = select(lines)
        walk_best = select(routes)

        def measure(pair, by_site, distance):
            served = by_site[pair[0]] | by_site[pair[1]]
            # Independently check every tract via its nearest of the two sites.
            check = set()
            for i in ids:
                if any(
                    distance.get((i, j), math.inf) <= limit
                    and (not strict or max(connectors[i], connectors[j]) <= 100)
                    for j in pair
                ):
                    check.add(i)
            assert check == served

            def pct(group):
                return round(100 * sum(w[i] for i in served & group) / sum(w[i] for i in group), 6)

            return dict(
                pair=list(pair),
                coverage=pct(set(ids)),
                priority=pct(vulnerable),
                other=pct(set(ids) - vulnerable),
                tracts=len(served),
            ), served

        predicted, before = measure(line_best, lines, straight)
        transferred, after = measure(line_best, routes, paths)
        new, active = measure(walk_best, routes, paths)
        reference, _ = measure(fixed, routes, paths)
        assert after <= before and new["coverage"] >= transferred["coverage"]
        assert new["coverage"] >= reference["coverage"]
        if limit == 2500 and not strict:
            assert fixed == line_best and abs(previous[0]["total"] - predicted["coverage"]) < 1e-5
        transitions = {
            "radius_overstates": sorted(before - after),
            "gained": sorted(active - after),
            "lost": sorted(after - active),
        }
        return dict(
            radius=predicted, frozen=transferred, rerouted=new, fixed=reference, changes=transitions
        )

    tests = {str(t): compare(t) for t in (1500, 2000, 2500)}
    return dict(
        tracts=len(ids),
        pairs=math.comb(len(ids), 2),
        directed_routes=len(paths) - len(ids),
        nodes=graph["nodes"],
        arcs=graph["arcs"],
        scenario=tests,
        connectors_median_m=median(connectors.values()),
        over_100m=sum(d > 100 for d in connectors.values()),
        strict_2500=compare(2500, True),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    d = run(args.root)
    write_result(d, args.check)


def write_result(d, check):
    plans = d["scenario"]["2500"]
    labels = ["Radius estimate", "Same sites on foot", "New sites on foot"]
    chart = [plans[key] for key in ("radius", "frozen", "rerouted")]
    r0, r1, r2 = [x["coverage"] for x in chart]
    result = {
        "title": "Do the same two sites work on a walking network?",
        "answer": (
            f"With 30 minutes at 5 km/h, modeled coverage in Suffolk County fell from {r0:.2f}% "
            f"by radius to {r1:.2f}% on foot at the same sites. Choosing two new sites "
            f"recovered {r2 - r1:.2f} percentage points but lost coverage "
            f"in {len(plans['changes']['lost'])} tracts."
        ),
        "metric": "Estimated transportation hardship covered (%)",
        "unit": "%",
        "digits": 2,
        "rows": [
            [
                name,
                x["coverage"],
                f"{x['tracts']} tracts. Priority group coverage {x['priority']:.2f}%.",
            ]
            for name, x in zip(labels, chart, strict=True)
        ],
        "method": (
            f"We held the two original locations fixed, then searched {d['pairs']:,} pairs "
            "again using directed paths from 222 tract centers on OpenStreetMap. Each plan "
            "uses the same CDC PLACES demand estimates and unlimited capacity. We repeated "
            "the comparison at 3 and 4 km/h and tested long connections to the network."
        ),
        "boundary": (
            "Speeds are assumed. Routes use mapped paths and road segments with straight "
            "connections. The model lacks crossing delays, doorways and observed travel times."
        ),
        "source": "© OpenStreetMap contributors (ODbL), Geofabrik and CDC PLACES",
        "sourceUrl": "https://download.geofabrik.de/north-america/us/massachusetts.html",
        "details": d,
    }
    path = HERE / "results.json"
    if check:
        if json.loads(path.read_bytes()) != result:
            raise ValueError("Recomputed results differ from results.json")
    else:
        path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(result["answer"])


if __name__ == "__main__":
    main()
