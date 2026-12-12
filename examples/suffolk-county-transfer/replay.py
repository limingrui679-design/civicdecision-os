"""Compare a frozen ten-tract design with county-wide plans on CDC PLACES records."""

import argparse
import csv
import hashlib
import json
import math
from itertools import combinations
from pathlib import Path

from civicdecision.analysis.spatial import haversine_km

HERE = Path(__file__).resolve().parent
SITE = HERE.parent.parent / "docs" / "county-access.json"


def load():
    payload = (HERE / "cdc-places.json").read_bytes()
    source = json.loads((HERE / "source.json").read_text())
    assert hashlib.sha256(payload).hexdigest() == source["sha256"]
    rows = json.loads(payload)
    assert len({r["tractfips"] for r in rows}) == len(rows) == source["records"]
    with (HERE.parent / "suffolk-radius-frontier/frontier.csv").open() as f:
        archived = {
            int(r["max_sites"]): tuple(r["sites"].split("|"))
            for r in csv.DictReader(f)
            if float(r["overall_target"]) == 0.75 and float(r["priority_target"]) == 0.6
        }
    sample = json.loads((HERE.parent / "data/cdc-places/cdc-places-7ccf6e7d6dc3.json").read_text())
    known = {r["tractfips"] for r in sample}
    assert len(known) == 10 and known == {r["tractfips"] for r in rows[:10]}
    for a, b in zip(sample, rows[:10], strict=True):
        assert all(a[k] == b[k] for k in b)
    return rows, archived, known


def run():
    rows, archived, known = load()
    # Each unit is one-thousandth of the adult prevalence-weighted population proxy.
    ids = [r["tractfips"] for r in rows]
    weights = [int(r["totalpop18plus"]) * round(10 * float(r["lacktrpt_crudeprev"])) for r in rows]
    priority = set(
        sorted(
            range(len(rows)),
            key=lambda i: (-float(rows[i]["lacktrpt_crudeprev"]), -weights[i], ids[i]),
        )[: math.ceil(len(rows) / 4)]
    )
    coords = [r["geolocation"]["coordinates"][::-1] for r in rows]
    distance = [[haversine_km(*a, *b) for b in coords] for a in coords]
    new_tracts = {i for i, tract in enumerate(ids) if tract not in known}
    records = []
    for radius in (1.25, 2.5, 5):
        masks = [{j for j, d in enumerate(row) if d <= radius} for row in distance]
        for count, fixed in sorted(archived.items()):

            def metrics(sites, masks=masks):
                reached = set.union(*(masks[i] for i in sites))
                total = sum(weights[i] for i in reached)
                group = sum(weights[i] for i in reached & priority)
                return total, group

            options = list(combinations(range(len(rows)), count))
            scored = [(metrics(s), s) for s in options]
            # Site ties follow the tract IDs from the sorted source.
            best = max(scored, key=lambda item: (item[0][0], item[0][1]))[1]
            equitable = max(scored, key=lambda item: (item[0][1], item[0][0]))[1]
            for method, sites in [
                ("Frozen sample plan", tuple(ids.index(x) for x in fixed)),
                ("County total first", best),
                ("County priority first", equitable),
            ]:
                reached = set.union(*(masks[i] for i in sites))
                # Forward independent verification based on nearest site, including ties.
                distances = [min(distance[i][j] for i in sites) for j in range(len(rows))]
                assert reached == {j for j, d in enumerate(distances) if d <= radius}

                def share(group, reached=reached):
                    return round(
                        100
                        * sum(weights[i] for i in reached & group)
                        / sum(weights[i] for i in group),
                        3,
                    )

                records.append(
                    dict(
                        radius=radius,
                        site_count=count,
                        method=method,
                        sites=[ids[i] for i in sites],
                        alternatives=len(options),
                        overall=share(set(range(len(rows)))),
                        priority=share(priority),
                        new_tracts=share(new_tracts),
                        covered_tracts=len(reached),
                    )
                )
    return dict(
        tracts=len(rows), new_tracts=len(new_tracts), priority_tracts=len(priority), rows=records
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    check = p.parse_args().check
    text = json.dumps(run(), indent=2, allow_nan=False) + "\n"
    if check:
        if SITE.read_text() != text:
            raise SystemExit("County replay changed")
    else:
        SITE.write_text(text)
