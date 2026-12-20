"""Choose one pair before the walking standard is known. Integer units throughout."""

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "product/validation"
LOW, HIGH = 1_500_000, 2_500_000
FIXED = ("25025070901", "25025092300")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def records(file, sha, count):
    path = DATA / file
    require(hashlib.sha256(path.read_bytes()).hexdigest() == sha, file)
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    require(len(rows) == count, "Unexpected row count")
    return rows


def inputs():
    people = records(
        "replication/massachusetts.csv",
        "5c1f10ae89fae7ad47d0de8483b86b43a16d78fcd7c8f25c12738a8aeec5f4e7",
        1597,
    )
    county = {r["tract"]: r for r in people if r["county"] == "Suffolk"}
    routes = records(
        "extension/walk.csv",
        "f867c733ed50355f8ac38f9297674db15e3f37969ebb774b63442eaf374839d8",
        4026,
    )
    paths = {j: {j: 0} for j in county}
    for row in routes:
        i, j = row["from_tract"], row["to_tract"]
        mm = Decimal(row["metres"]) * 1000
        require(
            i in county and i not in paths[j] and 0 < mm <= HIGH and mm == int(mm),
            "Invalid directed route",
        )
        paths[j][i] = int(mm)
    return county, paths


def rates(county, key):
    raw = {i: Decimal(r[key]) * 10 for i, r in county.items()}
    require(all(x == int(x) and 0 <= x <= 1000 for x in raw.values()), "Rate precision")
    return {i: int(x) * int(county[i]["adults"]) for i, x in raw.items()}


def curve(pair, paths, weights, priority):
    # Collapsing ties before taking a max prevents fictitious intermediate choices.
    nearest = paths[pair[0]].copy()
    for i, d in paths[pair[1]].items():
        nearest[i] = min(d, nearest.get(i, HIGH + 1))
    changes = defaultdict(lambda: [0, 0])
    for i, d in nearest.items():
        bucket = changes[max(LOW, d)]
        bucket[0] += weights[i]
        bucket[1] += weights[i] * (i in priority)
    return changes


def search(paths, weights, priority):
    pairs = list(combinations(sorted(paths), 2))
    events = defaultdict(list)
    for k, pair in enumerate(pairs):
        for d, (total, group) in curve(pair, paths, weights, priority).items():
            events[d].append((k, total, group))
    totals, groups = [0] * len(pairs), [0] * len(pairs)
    gaps, witness = [0] * len(pairs), [LOW] * len(pairs)
    reference = pairs.index(FIXED)
    loss_a, loss_b = [0] * len(pairs), [0] * len(pairs)
    frontier = []
    previous = (-1, -1)
    best = -1
    for d, additions in sorted(events.items()):
        for k, delta, special in additions:
            totals[k] += delta
            groups[k] += special
        # Regret can only increase when the best coverage rises.
        current = max(totals)
        if current > best:
            best = current
            frontier.append((d, best, pairs[totals.index(best)]))
            for k, v in enumerate(totals):
                if best - v > gaps[k]:
                    gaps[k], witness[k] = best - v, d
        floor = (groups[reference], totals[reference] - groups[reference])
        if floor != previous:
            for k, g in enumerate(groups):
                loss_a[k] = max(loss_a[k], floor[0] - g)
                loss_b[k] = max(loss_b[k], floor[1] - totals[k] + g)
            previous = floor
    return pairs, gaps, witness, list(zip(loss_a, loss_b, strict=True)), frontier, len(events)


def evaluate(paths, weights, priority, selected=None):
    pairs, gaps, witness, loss, frontier, steps = search(paths, weights, priority)

    def choose(keys):
        return pairs[min(keys, key=lambda k: (gaps[k], pairs[k]))]

    domain = range(len(pairs))
    a = sum(weights[i] for i in priority)
    b = sum(weights.values()) - a

    def feasible(k, tolerance):
        return 100 * loss[k][0] <= tolerance * a and 100 * loss[k][1] <= tolerance * b

    if selected is None:
        last = [
            sum(value[0] for value in curve(p, paths, weights, priority).values()) for p in pairs
        ]
        selected = {
            "radius_pair": FIXED,
            "fastest_pair": pairs[last.index(max(last))],
            "minimax": choose(domain),
            **{f"floor_{t}pp": choose(k for k in domain if feasible(k, t)) for t in (0, 2, 5)},
        }
    total = sum(weights.values())

    def pct(amount):
        return round(100 * amount / total, 6)

    results = {}
    for name, pair in selected.items():
        k = pairs.index(pair)
        points = curve(pair, paths, weights, priority)

        def score(d, points=points):
            return pct(sum(a for t, (a, _) in points.items() if t <= d))

        results[name] = dict(
            pair=pair,
            worst_gap_pp=pct(gaps[k]),
            witness_m=witness[k] / 1000,
            max_loss_pp=[round(100 * loss[k][0] / a, 6), round(100 * loss[k][1] / b, 6)],
            at_1500_2000_2500=[score(d) for d in (LOW, 2000000, HIGH)],
        )
    report = dict(
        pairs=len(pairs),
        thresholds=steps,
        eligible={str(t): sum(feasible(k, t) for k in domain) for t in (0, 2, 5)},
        oracle=[dict(metres=d / 1000, share=pct(a), sites=sites) for d, a, sites in frontier],
        plans=results,
    )
    return selected, report


def run():
    county, paths = inputs()
    w = rates(county, "transport_pct")
    priority = set(sorted(w, key=lambda i: (-Decimal(county[i]["transport_pct"]), -w[i], i))[:56])
    plans, design = evaluate(paths, w, priority)
    # Both sites and group membership remain frozen for the second demand measure.
    _, audit = evaluate(paths, rates(county, "mobility_pct"), priority, plans)
    return {"transport": design, "mobility": audit}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = json.dumps(run(), indent=2, sort_keys=True) + "\n"
    path = HERE / "results.json"
    if args.check:
        require(path.read_text() == output, "Outputs differ")
    else:
        path.write_text(output)
    for key, data in json.loads(output).items():
        print(key, data["thresholds"], data["eligible"], len(data["oracle"]))
        for name, plan in data["plans"].items():
            print(name, plan)
