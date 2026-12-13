"""Convert an archived OSM extract to directed tract-to-tract walking distances."""

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

import numpy as np
import osmium
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree

PBF = "908984fb6c69d332d3cc83b82e0b350131a64a84167ab8285f24e12035fb1c40"
HIGHWAYS = set(
    [
        "footway",
        "pedestrian",
        "path",
        "steps",
        "living_street",
        "residential",
        "service",
        "unclassified",
        "road",
        "tertiary",
        "tertiary_link",
        "secondary",
        "secondary_link",
        "primary",
        "primary_link",
        "track",
    ]
)
PERMIT = {"designated", "yes", "permissive", "official"}
BLOCK = {"no", "private", "customers", "delivery", "military", "permit", "agricultural", "forestry"}
HERE = Path(__file__).resolve().parent


def graph(raw):
    with raw.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == PBF
    feed = (
        osmium.FileProcessor(raw)
        .with_locations()
        .with_filter(osmium.filter.KeyFilter("highway", "barrier", "foot", "access"))
    )
    banned = set()
    points = {}
    arcs = set()
    for item in feed:
        tags = item.tags
        foot = tags.get("foot")
        denied = foot in BLOCK or (foot not in PERMIT and tags.get("access") in BLOCK)
        if item.is_node():
            if denied or (
                foot not in PERMIT
                and tags.get("barrier") in {"fence", "wall", "retaining_wall", "hedge"}
            ):
                banned.add(item.id)
            continue
        if not item.is_way() or denied or tags.get("area") == "yes":
            continue
        if tags.get("highway") not in HIGHWAYS and not (
            tags.get("highway") == "cycleway" and foot in PERMIT
        ):
            continue
        direction = tags.get("oneway:foot", "no")
        last = None
        for node in item.nodes:
            if not node.location.valid() or node.ref in banned:
                last = None
                continue
            x, y = node.lon, node.lat
            if not (-71.25 < x < -70.90 and 42.18 < y < 42.50):
                last = None
                continue
            i = node.ref
            points[i] = (x, y)
            if last is not None and last != i:
                if direction != "-1":
                    arcs.add((last, i))
                if direction not in {"yes", "1", "true"}:
                    arcs.add((i, last))
            last = i
    keys = sorted(points)
    ids = {k: j for j, k in enumerate(keys)}
    xyz = unit([points[k] for k in keys])
    a, b = np.array([(ids[u], ids[v]) for u, v in arcs], dtype=np.int32).T
    lengths = metres(xyz[a], xyz[b])
    g = csr_matrix((lengths, (a, b)), shape=(len(keys), len(keys)))
    _, labels = connected_components(g, directed=True, connection="weak")
    core = np.flatnonzero(labels == np.bincount(labels).argmax())
    return g[core][:, core], xyz[core], len(keys)


def unit(points):
    x, y = np.radians(np.asarray(points)).T
    return np.stack((np.cos(x) * np.cos(y), np.sin(x) * np.cos(y), np.sin(y)), axis=1)


def metres(a, b):
    return 12742017.6 * np.arcsin(np.linalg.norm(a - b, axis=1) / 2)


def projection(root, raw):
    with (root / "product/validation/replication/massachusetts.csv").open() as f:
        data = [r for r in csv.DictReader(f) if r["county"] == "Suffolk"]
    origins = unit([(float(r["lon"]), float(r["lat"])) for r in data])
    g, xyz, all_nodes = graph(raw)
    print("Graph", g.shape, g.nnz, flush=True)
    _, near = cKDTree(xyz).query(origins)
    snap = metres(origins, xyz[near])
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["from_tract", "to_tract", "metres"])
    for i, point in enumerate(near):
        routes = dijkstra(g, directed=True, indices=point, limit=2500)[near]
        for j, length in enumerate(routes):
            total = length + snap[i] + snap[j]
            if i != j and total <= 2500:
                direct = 12742017.6 * math.asin(np.linalg.norm(origins[i] - origins[j]) / 2)
                assert direct <= total + 1e-5
                w.writerow([data[i]["tract"], data[j]["tract"], f"{total:.3f}"])
    metadata = {
        "osm_sha256": PBF,
        "nodes": len(xyz),
        "arcs": g.nnz,
        "all_nodes": all_nodes,
        "connectors_m": {r["tract"]: round(float(d), 3) for r, d in zip(data, snap, strict=True)},
    }
    return {
        "walk.csv": out.getvalue().encode(),
        "graph.json": (json.dumps(metadata, indent=2) + "\n").encode(),
    }


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--root", type=Path, required=True)
    args.add_argument("--pbf", type=Path, required=True)
    args.add_argument("--check", action="store_true")
    opts = args.parse_args()
    for name, raw in projection(opts.root, opts.pbf).items():
        path = HERE / name
        if opts.check:
            if path.read_bytes() != raw:
                raise ValueError(f"Source projection differs from {name}")
        else:
            path.write_bytes(raw)
        print(name, hashlib.sha256(raw).hexdigest())
