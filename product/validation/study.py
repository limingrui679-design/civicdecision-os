"""Exact two-site group coverage with shared capacity and adjustable assignments."""

import argparse
import hashlib
import itertools
import json
import math
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGEST = "87a9fe2de5314b1d71c3a5996f226b2fa3189af64eafddce6bca1df3725d1434"
RADIUS = 2.5


def verify_flow(sites, reach, demand, group, quota, cap):
    # Independent tract-by-tract augmenting paths. Group quotas sum to target service.
    graph = defaultdict(dict)

    def edge(a, b, x):
        graph[a][b] = x
        graph[b][a] = 0

    for j in range(2):
        edge("source", f"group{j}", quota[j])
        edge(f"site{j}", "sink", cap)
    for i, w in enumerate(demand):
        edge(f"group{int(group[i])}", i, w)
        for j, s in enumerate(sites):
            if i in reach[s]:
                edge(i, f"site{j}", w)
    achieved = 0
    while True:
        came = {"source": None}
        todo = deque(["source"])
        while todo and "sink" not in came:
            u = todo.popleft()
            for v, w in graph[u].items():
                if v not in came and w > 1e-8:
                    todo.append(v)
                    came[v] = u
        if "sink" not in came:
            break
        path = []
        node = "sink"
        while came[node] is not None:
            path.append((came[node], node))
            node = came[node]
        augment = min(graph[u][v] for u, v in path)
        for u, v in path:
            graph[u][v] -= augment
            graph[v][u] += augment
        achieved += augment
    assert abs(achieved - sum(quota)) < 1e-5


def study(root):
    folder = root / "examples/suffolk-county-transfer"
    payload = (folder / "cdc-places.json").read_bytes()
    assert (
        hashlib.sha256(payload).hexdigest()
        == DIGEST
        == json.loads((folder / "source.json").read_text())["sha256"]
    )
    data = json.loads(payload)
    n = len(data)
    ids = [r["tractfips"] for r in data]
    assert sorted(set(ids)) == ids and n == 222
    pairs = list(itertools.combinations(range(n), 2))
    rates = [round(10 * float(r["lacktrpt_crudeprev"])) for r in data]
    base = [int(r["totalpop18plus"]) * rates[i] for i, r in enumerate(data)]
    chosen = set(sorted(range(n), key=lambda i: (-rates[i], -base[i], ids[i]))[: math.ceil(n / 4)])
    group = [i in chosen for i in range(n)]
    points = [tuple(map(math.radians, r["geolocation"]["coordinates"])) for r in data]

    def distance(a, b):
        lon, lat = a
        x, y = b
        term = (
            math.sin((lat - y) / 2) ** 2
            + math.cos(lat) * math.cos(y) * math.sin((lon - x) / 2) ** 2
        )
        return 2 * 6371.0088 * math.asin(math.sqrt(term))

    distances = [[distance(a, b) for b in points] for a in points]
    settings = [
        (1, None, "base"),
        *itertools.product((1, 1.25, 1.5), (12000, 18000), ("base", "priority", "other")),
    ]
    reach = {}
    inputs = {}
    for detour in (1, 1.25, 1.5):
        catchments = [{j for j, d in enumerate(row) if d * detour <= RADIUS} for row in distances]
        reach[detour] = catchments

        def mass(indices):
            return sum(base[k] for k in indices if group[k]) / 1000, sum(
                base[k] for k in indices if not group[k]
            ) / 1000

        single = [mass(tracts) for tracts in catchments]
        inputs[detour] = [
            (single[i], single[j], mass(catchments[i] | catchments[j])) for i, j in pairs
        ]
    pd0 = sum(w for i, w in enumerate(base) if group[i]) / 1000
    od0 = sum(base) / 1000 - pd0

    def factors(shock):
        return (1.25 if shock == "priority" else 1, 1.25 if shock == "other" else 1)

    def metrics(i, setting):
        detour, cap, shock = setting
        pa, pb = factors(shock)
        pd, od = pa * pd0, pb * od0
        capacity = pd + od if cap is None else cap
        (x, y), (u, v), (p, o) = inputs[detour][i]
        # For each group subset, bound the flow by four possible cuts at the two sites.
        pmax = min(pa * p, capacity + pa * x, capacity + pa * u, 2 * capacity)
        omax = min(pb * o, capacity + pb * y, capacity + pb * v, 2 * capacity)
        total = min(
            pa * p + pb * o, capacity + pa * x + pb * y, capacity + pa * u + pb * v, 2 * capacity
        )
        # With maximal throughput, clamp the proportional solution into the feasible interval.
        priority = min(pmax, max(total - omax, total * pd / (pd + od)))
        other = total - priority
        floor = min(priority / pd, other / od)
        assert abs(floor - min(pmax / pd, omax / od, total / (pd + od))) < 1e-9
        assert min(priority, other) >= -1e-7
        return total / (pd + od), priority / pd, other / od, floor, (other, priority), capacity

    assert len(settings) == 19 and len(pairs) == 24531
    # Resolve ties at twelve decimal places by source tract ID order.
    best = [0.0] * len(settings)
    plans = {}
    ranks = {}
    for i in range(len(pairs)):
        cells = [metrics(i, setting) for setting in settings]
        best = [max(best[j], r[3]) for j, r in enumerate(cells)]
        total, priority, _, floor = cells[0][:4]
        floors = [s[3] for s in cells[1:]]
        objectives = {
            "total": (total, priority),
            "priority": (priority, total),
            "balanced": (floor, total),
            "robust": (min(floors), sum(floors) / len(floors), total),
        }
        for name, values in objectives.items():
            rank = tuple(round(x, 12) for x in values)
            if name not in ranks or rank > ranks[name]:
                ranks[name] = rank
                plans[name] = i

    def pct(value):
        return round(100 * value, 3)

    results = []
    for name, i in plans.items():
        sites = pairs[i]
        rows = []
        floors = []
        for j, setting in enumerate(settings):
            detour, cap, shock = setting
            total, priority, other, floor, quota, capacity = metrics(i, setting)
            floors.append(floor)
            pa, pb = factors(shock)
            demand = [w * (pa if group[j] else pb) / 1000 for j, w in enumerate(base)]
            verify_flow(sites, reach[detour], demand, group, quota, capacity)
            rows.append(
                dict(
                    detour=detour,
                    capacity=cap,
                    shock=shock,
                    overall=pct(total),
                    priority=pct(priority),
                    other=pct(other),
                    floor=pct(floor),
                    best_floor=pct(best[j]),
                )
            )
        results.append(
            dict(
                plan=name,
                sites=[ids[j] for j in sites],
                worst_floor=pct(min(floors[1:])),
                mean_floor=pct(sum(floors[1:]) / (len(floors) - 1)),
                baseline=rows[0],
                scenarios=rows[1:],
            )
        )
    assert (
        results[0]["baseline"]["overall"] == 49.939 and results[1]["baseline"]["priority"] == 77.214
    )
    return dict(
        source_sha256=DIGEST,
        tracts=n,
        priority_tracts=sum(group),
        radius_km=RADIUS,
        pairs=len(pairs),
        scenarios=len(settings) - 1,
        proxy=round(sum(base) / 1000, 3),
        plans=results,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path.cwd())
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    result = study(args.root.resolve())
    file = HERE / "results.json"
    if args.check:
        if result != json.loads(file.read_text()):
            raise SystemExit("Results changed")
        print("All site pairs and 76 tract-level flow checks passed.")
    else:
        file.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
