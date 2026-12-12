"""Regenerate the browser inputs in memory. Pass --write to refresh the tracked data."""

import csv
import hashlib
import json
import math
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "web-demo"
parser = ArgumentParser(description=__doc__)
parser.add_argument(
    "--write", action="store_true", help="write checked assets instead of comparing them"
)
parser.add_argument("--shapes", type=Path, help="Optional pinned Census cartographic archive")
args = parser.parse_args()
if not __debug__:
    raise SystemExit("Use normal Python mode to run the numerical checks.")
snapshots = {}


def check(path, body):
    if args.write:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(body)
    assert path.read_bytes() == body, f"{path.name} differs from its research inputs"
    snapshots[path.name] = hashlib.sha256(body).hexdigest()


def take(path, name=None):
    path = ROOT / path
    data = path.read_bytes()
    check(APP / "public" / "studies" / (name or path.name), data)
    if path.suffix == ".csv":
        return list(csv.DictReader(data.decode().splitlines()))
    return json.loads(data)


def write(name, data):
    target = APP / "app" / (name + ".json")
    if args.write:
        target.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    assert json.loads(target.read_text()) == data, name + " differs from the computed result"


b = take("docs/county-access.json")
db = take("examples/suffolk-county-transfer/cdc-places.json")
src = take("examples/suffolk-county-transfer/source.json")
old = take("examples/suffolk-radius-frontier/frontier.csv")

write(
    "frontier",
    [
        dict(
            count=int(r["max_sites"]),
            all=int(100 * float(r["overall_target"])),
            priority=int(100 * float(r["priority_target"])),
            radius=float(r["min_radius_km"]),
            ids=r["sites"],
            used=int(r["sites_used"]),
        )
        for r in old
    ],
)
assert len(old) == 40


ids = [r["tractfips"] for r in db]
assert len(set(ids)) == 222
# Local equidistant approximation for illustration, great circle checks below for counts.
ox, oy = -71.069, 42.337
sx = math.cos(math.radians(oy)) * 111.19508
sy = 111.19508


def xy(lon, lat):
    return (round((lon - ox) * sx, 4), round((oy - lat) * sy, 4))


loc = [r["geolocation"]["coordinates"] for r in db]


def hav(i, j):
    lo, la = map(math.radians, loc[i])
    lu, lb = map(math.radians, loc[j])
    return 12742.0176 * math.asin(
        math.sqrt(
            math.sin((lb - la) / 2) ** 2
            + math.cos(la) * math.cos(lb) * math.sin((lu - lo) / 2) ** 2
        )
    )


w = [int(r["totalpop18plus"]) * round(10 * float(r["lacktrpt_crudeprev"])) for r in db]
priority = set(
    sorted(range(len(db)), key=lambda i: (-float(db[i]["lacktrpt_crudeprev"]), -w[i], ids[i]))[:56]
)

# Check each county objective independently by enumerating feasible site sets.
# Bit masks allow the same tract to count once even when both sites cover it.
dist = [[hav(i, j) for j in range(len(ids))] for i in range(len(ids))]


def total(mask, weight):
    value = 0
    while mask:
        bit = mask & -mask
        value += weight[bit.bit_length() - 1]
        mask -= bit
    return value


priority_weights = [x if j in priority else 0 for j, x in enumerate(w)]
tried = 0
for radius in [1.25, 2.5, 5]:
    hits = [sum(1 << j for j, distance in enumerate(row) if distance <= radius) for row in dist]
    for count in [1, 2]:
        value = {}
        for option in combinations(range(len(db)), count):
            covered = hits[option[0]] | hits[option[-1]]
            value[option] = (total(covered, w), total(covered, priority_weights))
        tried += len(value)
        group = [r for r in b["rows"] if r["radius"] == radius and r["site_count"] == count]
        assert len(group) == 3
        for row, direction in zip(group[1:], (1, -1), strict=True):
            best = max(value, key=lambda opt: value[opt][::direction])
            assert [ids[j] for j in best] == row["sites"]
        fixed = next(
            x
            for x in old
            if int(x["max_sites"]) == count
            and x["overall_target"] == "0.75"
            and x["priority_target"] == "0.6"
        )
        assert group[0]["sites"] == fixed["sites"].split("|")
for row in b["rows"]:
    covered = [
        i for i in range(222) if min(hav(i, ids.index(j)) for j in row["sites"]) <= row["radius"]
    ]
    assert len(covered) == row["covered_tracts"]
    for label, idx in [
        ("overall", set(range(222))),
        ("new_tracts", set(range(10, 222))),
        ("priority", priority),
    ]:
        assert (
            round(100 * sum(w[j] for j in idx.intersection(covered)) / sum(w[j] for j in idx), 3)
            == row[label]
        )
    row["reached"] = covered
write("coverage", b["rows"])

# Solve the small pilot directly by scanning distinct feasible radii.
pilot = range(10)
priority10 = set(
    sorted(pilot, key=lambda i: (-float(db[i]["lacktrpt_crudeprev"]), -w[i], ids[i]))[:3]
)
for row in old:
    candidates = []
    for count in range(1, int(row["max_sites"]) + 1):
        for sites in combinations(pilot, count):
            distances = [min(dist[i][j] for j in sites) for i in pilot]
            for radius in sorted(set(distances)):
                if all(
                    sum(w[j] for j in idx if distances[j] <= radius) * 100
                    >= round(100 * float(target)) * sum(w[j] for j in idx)
                    for idx, target in [
                        (pilot, row["overall_target"]),
                        (priority10, row["priority_target"]),
                    ]
                ):
                    candidates.append(
                        (
                            radius,
                            -sum(w[j] for j in pilot if distances[j] <= radius),
                            count,
                            sites,
                        )
                    )
                    break
    solution = min(candidates)
    assert abs(solution[0] - float(row["min_radius_km"])) < 1e-7, row
    assert [ids[i] for i in solution[-1]] == row["sites"].split("|"), row
print("Verified", tried, "county candidates, 18 plans and 40 minimum-radius targets.")
if args.shapes:
    import shapefile
    import shapely
    from shapely import affinity
    from shapely.geometry import shape

    assert (
        hashlib.sha256(args.shapes.read_bytes()).hexdigest()
        == "5c35a1200fd2c8cdc96f577b37d23e78ffb5615a0100b28ec770ab68deea3e59"
    )
    regions = {
        r.record.GEOID: shape(r.shape.__geo_interface__)
        for r in shapefile.Reader(str(args.shapes)).iterShapeRecords()
        if r.record.COUNTYFP == "025"
    }
    ids = [r["tractfips"] for r in db]
    assert set(ids) <= set(regions)

    def path(poly):
        p = affinity.affine_transform(poly, [sx, 0, 0, -sy, -ox * sx, oy * sy])
        return "".join(
            "M" + " ".join(f"{a:.3f},{b:.3f}" for a, b in ring.coords) + "Z"
            for g in shapely.get_parts(p)
            for ring in [g.exterior, *g.interiors]
        )

    pts = [
        dict(
            id=j,
            xy=list(xy(*loc[i])),
            p=i in priority,
            adult=int(db[i]["totalpop18plus"]),
            rate=float(db[i]["lacktrpt_crudeprev"]),
            shape=path(regions[j]),
        )
        for i, j in enumerate(ids)
    ]
    write(
        "tracts", {"areas": pts, "context": [path(p) for k, p in regions.items() if k not in ids]}
    )

else:
    pts = json.loads((APP / "app/tracts.json").read_text())["areas"]
    assert len(pts) == len(ids)
    for j, point in enumerate(pts):
        assert point["id"] == ids[j] and point["p"] == (j in priority)
        assert point["xy"] == list(xy(*loc[j])) and point["shape"].startswith("M")
        assert point["adult"] == int(db[j]["totalpop18plus"]) and point["rate"] == float(
            db[j]["lacktrpt_crudeprev"]
        )
