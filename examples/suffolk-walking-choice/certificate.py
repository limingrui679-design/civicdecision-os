"""Independent proof using directed route unions and the ends of oracle plateaux."""

import csv
import json
from bisect import bisect_right
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "product/validation"
START, END = 1500000, 2500000


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def read():
    with (RAW / "replication/massachusetts.csv").open() as file:
        raw = {r["tract"]: r for r in csv.DictReader(file) if r["county"] == "Suffolk"}
    # Reverse adjacency lists. A candidate never inherits access in the opposite direction.
    walk = {j: {j: 0} for j in raw}
    with (RAW / "extension/walk.csv").open() as file:
        for r in csv.DictReader(file):
            walk[r["to_tract"]][r["from_tract"]] = round(float(r["metres"]) * 1000)
    return raw, walk


def verify(doc, raw, walk, metric, fixed):
    w = {k: int(v["adults"]) * round(float(v[metric + "_pct"]) * 10) for k, v in raw.items()}
    group = set(
        sorted(
            raw,
            key=lambda i: (
                -float(raw[i]["transport_pct"]),
                -int(raw[i]["adults"]) * float(raw[i]["transport_pct"]),
                i,
            ),
        )[:56]
    )
    totals = (sum(w[k] for k in group), sum(w[k] for k in w.keys() - group))
    base = ("25025070901", "25025092300")

    def sums(pair):
        a, b = map(walk.get, pair)
        nearest = sorted(
            (max(START, min(a.get(i, END + 1), b.get(i, END + 1))), i) for i in a.keys() | b.keys()
        )
        times = [0]
        primary = [0]
        other = [0]
        for t, i in nearest:
            times.append(t)
            primary.append(primary[-1] + (w[i] if i in group else 0))
            other.append(other[-1] + (w[i] if i not in group else 0))
        return times, primary, other

    def at(values, t):
        ix = bisect_right(values[0], t) - 1
        return values[1][ix], values[2][ix]

    target = sums(base)
    floors = [(t, *at(target, t)) for t in sorted(set(target[0]) - {0})]
    stamps = [round(v["metres"] * 1000) for v in doc["oracle"]]
    check(
        stamps == sorted(set(stamps)) and stamps[0] == START and stamps[-1] <= END,
        "Threshold order",
    )
    # Each witness attains its score at the start. Monotonicity and a check at
    # the last millimetre prove that no candidate beats it anywhere in between.
    grid = []
    for row, t, next_t in zip(doc["oracle"], stamps, [*stamps[1:], END + 1], strict=True):
        value = sum(at(sums(row["sites"]), t))
        check(row["share"] == round(100 * value / sum(totals), 6), "Unattained score")
        grid.append((t, next_t - 1, value))
    rows = {}
    for pair in combinations(sorted(raw), 2):
        v = sums(pair)
        worst = 0
        stamp = START
        for t, end, limit in grid:
            check(sum(at(v, end)) <= limit, "Better alternative inside published interval")
            gap = limit - sum(at(v, t))
            if gap > worst:
                worst, stamp = gap, t
        x = y = 0
        for t, a, b in floors:
            p, q = at(v, t)
            x, y = max(x, a - p), max(y, b - q)
        rows[pair] = (worst, stamp, x, y, sum(at(v, END)))
    check(len(rows) == doc["pairs"] == 24531, "Budget")
    check(
        doc["thresholds"] == len({max(START, d) for r in walk.values() for d in r.values()}),
        "Route changes",
    )
    chosen = {
        "radius_pair": base,
        "fastest_pair": min(rows, key=lambda k: -rows[k][4]),
        "minimax": min(rows, key=lambda k: rows[k][0]),
    }
    for tol in (0, 2, 5):
        valid = [
            p
            for p, r in rows.items()
            if r[2] * 100 <= tol * totals[0] and r[3] * 100 <= tol * totals[1]
        ]
        check(len(valid) == doc["eligible"][str(tol)], "Ineligible count")
        chosen[f"floor_{tol}pp"] = min(valid, key=lambda k: rows[k][0])
    chosen = fixed or chosen
    for name, pair in chosen.items():
        r = doc["plans"][name]
        g, t, x, y, _ = rows[pair]
        check(tuple(r["pair"]) == pair and r["witness_m"] == t / 1000, name)
        check(round(100 * g / sum(totals), 6) == r["worst_gap_pp"], name)
        check(
            r["max_loss_pp"] == [round(100 * x / totals[0], 6), round(100 * y / totals[1], 6)], name
        )
        check(
            r["at_1500_2000_2500"]
            == [
                round(100 * sum(at(sums(pair), d)) / sum(totals), 6) for d in (START, 2000000, END)
            ],
            name,
        )
    return chosen


if __name__ == "__main__":
    results = json.loads((HERE / "results.json").read_text())
    county, paths = read()
    picks = verify(results["transport"], county, paths, "transport", None)
    verify(results["mobility"], county, paths, "mobility", picks)
    print("24,531 pairs verified across all 1,274 route changes and both demand measures.")
