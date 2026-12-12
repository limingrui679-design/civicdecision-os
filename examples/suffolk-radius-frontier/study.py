"""Find the smallest centroid service radius that satisfies two coverage targets."""

from __future__ import annotations

import argparse
import csv
import io
from itertools import combinations
from math import ceil
from pathlib import Path

from civicdecision.analysis.spatial import haversine_km
from civicdecision.demos.heat_access import _demand_points, _load_inputs
from civicdecision.optimization.facility import (
    DemandPoint,
    FacilityPlanningConfig,
    enumerate_facility_plans,
)

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parent
DATA = EXAMPLES / "data/cdc-places"
SAMPLE = DATA / "cdc-places-7ccf6e7d6dc3.json"
MANIFEST = DATA / "cdc-places-7ccf6e7d6dc3.manifest.json"
SCENARIO = EXAMPLES / "scenarios/suffolk-heat-access-demo.yaml"


def radius_for_target(distances: list[tuple[float, float]], target: float) -> float:
    """The weighted quantile with coverage inclusive at each distance breakpoint."""
    if not 0 <= target <= 1:
        raise ValueError("coverage targets must be in [0, 1]")
    if not distances or target == 0 or not any(need for _, need in distances):
        return 0.0
    remaining = target * sum(need for _, need in distances)
    for distance, need in sorted(distances):
        remaining -= need
        if remaining <= 0:
            return distance
    return max(distance for distance, _ in distances)


def frontier(points: list[DemandPoint], max_sites: int, overall: float, priority: float):
    ids = {p.id for p in points}
    priority_ids = {
        p.id
        for p in sorted(points, key=lambda p: (-p.priority_rate, -p.estimated_need, p.id))[
            : ceil(0.25 * len(points))
        ]
    }
    distances = {
        (origin.id, site.id): haversine_km(
            origin.latitude, origin.longitude, site.latitude, site.longitude
        )
        for origin in points
        for site in points
    }
    options = []
    for count in range(1, max_sites + 1):
        for sites in combinations(sorted(ids), count):
            nearest = [(min(distances[p.id, site] for site in sites), p) for p in points]
            access_radius = max(
                radius_for_target([(d, p.estimated_need) for d, p in nearest], overall),
                radius_for_target(
                    [(d, p.estimated_need) for d, p in nearest if p.id in priority_ids], priority
                ),
            )
            covered = [p for d, p in nearest if d <= access_radius]
            reached = sum(p.estimated_need for p in covered)
            options.append((access_radius, -reached, count, sites))
    radius, _, count, sites = min(options)
    # Independently confirm feasibility through the original forward facility enumerator.
    # It requires a positive radius, including for co-located sites.
    conf = FacilityPlanningConfig(
        max_facilities=max_sites,
        budget=8000 * max_sites,
        service_radius_km=max(radius, 1e-12),
        minimum_priority_coverage=priority,
    )
    plans = enumerate_facility_plans(points, conf)
    plan = next(p for p in plans if p.selected_ids == sites)
    if not plan.feasible or plan.overall_coverage_rate + 1e-9 < overall:
        raise AssertionError("inverse frontier failed forward validation")
    below = max((d for d in distances.values() if d < radius), default=None)
    if below is not None:
        conf = conf.model_copy(update={"service_radius_km": max(below, 1e-12)})
        if any(
            p.feasible and p.overall_coverage_rate + 1e-9 >= overall
            for p in enumerate_facility_plans(points, conf)
        ):
            raise AssertionError("an earlier breakpoint satisfies both targets")
    return dict(
        max_sites=max_sites,
        overall_target=overall,
        priority_target=priority,
        min_radius_km=round(radius, 8),
        sites_used=count,
        sites="|".join(sites),
        overall_coverage=plan.overall_coverage_rate,
        priority_coverage=plan.priority_coverage_rate,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows, _, _ = _load_inputs(SAMPLE, MANIFEST, SCENARIO)
    points = _demand_points(rows)
    grid = [
        frontier(points, k, o, p)
        for k in (1, 2)
        for o in (0.0, 0.5, 0.75, 0.9)
        for p in (0.5, 0.6, 0.75, 0.9, 1.0)
    ]
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=grid[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(grid)
    path = HERE / "frontier.csv"
    if args.check:
        if path.read_text() != stream.getvalue():
            raise SystemExit("Frontier differs from committed results")
    else:
        path.write_text(stream.getvalue())


if __name__ == "__main__":
    main()
