"""Transfer four policies to every other Massachusetts county, then change the proxy."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import math
from collections import Counter, defaultdict, deque
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
DIGEST = "5c1f10ae89fae7ad47d0de8483b86b43a16d78fcd7c8f25c12738a8aeec5f4e7"
FIELDS = ("county", "tract", "adults", "transport_pct", "mobility_pct", "lon", "lat")
SETTINGS = list(itertools.product((1.0, 1.25, 1.5), (12000, 18000), ((1, 1), (1.25, 1), (1, 1.25))))
NAMES = ["Total first", "Priority first", "Balanced", "Robust"]
LANDING = "https://data.cdc.gov/d/yjkw-uj5s"


def project(path):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(FIELDS)
    for row in json.loads(path.read_bytes()):
        writer.writerow(
            [
                row["countyname"],
                row["tractfips"],
                row["totalpop18plus"],
                row["lacktrpt_crudeprev"],
                row["mobility_crudeprev_"],
                *row["geolocation"]["coordinates"],
            ]
        )
    return out.getvalue().encode()


def fits(shapes, demands, cap, fraction):
    """Feasibility of equal group service via residual flow on tract eligibility classes."""
    graph = defaultdict(dict)

    def arc(i, j, c):
        graph[i][j] = c
        graph[j][i] = 0.0

    for group in range(2):
        arc(-1, group, demands[group] * fraction)
        for mask in [1, 2, 3]:
            node = 2 + 3 * group + mask - 1
            mass = shapes[group, mask]
            arc(group, node, mass)
            if mask & 1:
                arc(node, 8, mass)
            if mask & 2:
                arc(node, 9, mass)
    arc(8, 10, cap)
    arc(9, 10, cap)
    while True:
        parent = {-1: None}
        queue = deque([-1])
        while queue and 10 not in parent:
            i = queue.popleft()
            for j, c in graph[i].items():
                if c > 1e-9 and j not in parent:
                    parent[j] = i
                    queue.append(j)
        if 10 not in parent:
            return sum(graph[-1].values()) < 1e-7
        j = 10
        path = []
        while j != -1:
            path.append((parent[j], j))
            j = parent[j]
        step = min(graph[i][j] for i, j in path)
        for i, j in path:
            graph[i][j] -= step
            graph[j][i] += step


def circle(a, b):
    u, v = a
    x, y = b
    s = math.sin((v - y) / 2) ** 2 + math.cos(v) * math.cos(y) * math.sin((u - x) / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(s))


def county(rows):
    n = len(rows)
    ids = [r["tract"] for r in rows]
    points = [(math.radians(float(r["lon"])), math.radians(float(r["lat"]))) for r in rows]
    adults = [int(r["adults"]) for r in rows]
    rates = [round(10 * float(r["transport_pct"])) for r in rows]
    w = [a * p for a, p in zip(adults, rates, strict=True)]
    first = set(sorted(range(n), key=lambda i: (-rates[i], -w[i], ids[i]))[: math.ceil(n / 4)])
    group = [int(i not in first) for i in range(n)]
    reach = {
        d: [{k for k, y in enumerate(points) if d * circle(x, y) <= 2.5} for x in points]
        for d in (1, 1.25, 1.5)
    }

    def score(pair, weights, verify=False):
        den = [sum(v for k, v in enumerate(weights) if group[k] == g) / 1000 for g in range(2)]
        cache = {}
        for detour, sets in reach.items():
            left, right = [sets[j] for j in pair]
            shapes = Counter()
            for k in left | right:
                mask = int(k in left) + 2 * int(k in right)
                shapes[group[k], mask] += weights[k]
            # Mass reachable by site A alone, B alone and both, by group.
            cache[detour] = [[shapes[g, m] / 1000 for m in (1, 2, 3)] for g in (0, 1)]
        base = [sum(q) for q in cache[1]]
        total = sum(base) / sum(den)
        priority = base[0] / den[0]
        balanced = min(priority, base[1] / den[1])
        floors = []
        for d, cap, (p, q) in SETTINGS:
            (a, b, c), (x, y, z) = cache[d]
            # Cut constraints for each group and for both groups together.
            pmax = min(p * (a + b + c), p * (a + c) + cap, p * (b + c) + cap, 2 * cap)
            qmax = min(q * (x + y + z), q * (x + z) + cap, q * (y + z) + cap, 2 * cap)
            joint = min(
                p * (a + b + c) + q * (x + y + z),
                p * (a + c) + q * (x + z) + cap,
                p * (b + c) + q * (y + z) + cap,
                2 * cap,
            )
            u, v = p * den[0], q * den[1]
            floor = min(pmax / u, qmax / v, joint / (u + v))
            if verify:
                masses = Counter()
                left, right = (reach[d][i] for i in pair)
                for k, value in enumerate(weights):
                    mask = int(k in left) + 2 * int(k in right)
                    masses[group[k], mask] += value * (p, q)[group[k]] / 1000
                assert fits(masses, (u, v), cap, floor)
                assert not fits(masses, (u, v), cap, floor + 1e-6)
            floors.append(floor)
        return [
            (total, priority),
            (priority, total),
            (balanced, total),
            (min(floors), sum(floors) / len(floors), total),
        ]

    best = [None] * 4
    plans = [None] * 4
    for pair in itertools.combinations(range(n), 2):
        for j, measures in enumerate(score(pair, w)):
            rank = tuple(round(v, 12) for v in measures)
            if best[j] is None or best[j] < rank:
                best[j] = rank
                plans[j] = pair
    # Expose second outcome only after fixing every policy's choice.
    second = [a * round(10 * float(r["mobility_pct"])) for a, r in zip(adults, rows, strict=True)]
    results = []
    for pair in plans:
        base = score(pair, w, True)
        alt = score(pair, second, True)
        results.append(
            dict(
                sites=[ids[i] for i in pair],
                total=round(100 * base[0][0], 8),
                transport=round(100 * base[3][0], 8),
                mobility=round(100 * alt[3][0], 8),
                mobility_total=round(100 * alt[0][0], 8),
            )
        )
    return dict(tracts=n, priority=len(first), pairs=math.comb(n, 2), plans=results)


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--root", type=Path, required=True)
    args.add_argument("--source", type=Path)
    args.add_argument("--check", action="store_true")
    opts = args.parse_args()
    raw = (HERE / "massachusetts.csv").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == DIGEST
    if opts.source:
        assert project(opts.source) == raw
    data = list(csv.DictReader(io.StringIO(raw.decode())))
    ids = [r["tract"] for r in data]
    assert len(data) == 1597 and sorted(set(ids)) == ids
    by_county = defaultdict(list)
    for r in data:
        assert r["tract"].startswith("25") and len(r["tract"]) == 11 and int(r["adults"]) > 0
        by_county[r["county"]].append(r)
    assert len(by_county) == 14
    by_name = {name: county(group) for name, group in by_county.items()}
    anchor = json.loads((opts.root / "product/validation/results.json").read_text())
    for x, y in zip(anchor["plans"], by_name["Suffolk"]["plans"], strict=True):
        assert x["sites"] == y["sites"] and x["worst_floor"] == round(y["transport"], 3)
    ext = [k for k in by_name if k != "Suffolk"]

    def summary(m):
        return [round(mean(by_name[k]["plans"][i][m] for k in ext), 6) for i in range(4)]

    def diff(k):
        row = by_name[k]["plans"]
        return row[3]["mobility"] - row[0]["mobility"]

    contrasts = [diff(k) for k in ext]
    margins = [mean(diff(k) for k in ext if k != c) for c in ext]
    details = dict(
        counties=by_name,
        order=NAMES,
        external_pairs=sum(by_name[k]["pairs"] for k in ext),
        transport=summary("transport"),
        mobility=summary("mobility"),
        total=summary("total"),
        mobility_total=summary("mobility_total"),
        wins=sum(x > 1e-7 for x in contrasts),
        losses=sum(x < -1e-7 for x in contrasts),
        leave_one_out_pp=[round(min(margins), 5), round(max(margins), 5)],
    )
    print({k: v for k, v in details.items() if k != "counties"})
    print({k: round(diff(k), 3) for k in ext})
    write_result(details, opts.check)


def write_result(details, check):
    scores = details["mobility"]
    total = details["mobility_total"]
    wins = details["wins"]
    ties = len(details["counties"]) - 1 - wins - details["losses"]
    result = {
        "title": "Do two sites still protect both groups under a new measure?",
        "answer": (
            f"Across 13 new counties, robust siting lifted the mean worst-case group coverage "
            f"from {scores[0]:.2f}% to {scores[3]:.2f}% for mobility difficulty. "
            f"It beat total-first in {wins} counties and tied in {ties}. "
            f"Uncapped overall coverage fell from {total[0]:.2f}% to {total[3]:.2f}%."
        ),
        "metric": "Mean coverage floor for mobility difficulty (%)",
        "unit": "%",
        "digits": 2,
        "rows": [
            [name, scores[i], f"{total[i]:.2f}% overall without caps or extra travel"]
            for i, name in enumerate(NAMES)
        ],
        "method": (
            f"Using CDC PLACES, each policy chose two sites per county from "
            f"{details['external_pairs']:,} pairs in total, using transportation hardship. "
            "We kept the sites and priority groups fixed, switched demand weights to mobility "
            "difficulty and averaged each county's lowest group coverage across 18 scenarios. "
            "Suffolk served only as a replication check."
        ),
        "boundary": (
            "Both measures are modeled estimates from the same release. The exercise "
            "tests a change of proxy and geography. It cannot establish actual trips, "
            "parcel feasibility or service use."
        ),
        "source": "CDC PLACES, 2025 census tract estimates, Massachusetts",
        "sourceUrl": LANDING,
        "details": details,
    }
    output = HERE / "results.json"
    if check:
        if result != json.loads(output.read_bytes()):
            raise ValueError("Recomputed results differ from results.json")
    else:
        output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
