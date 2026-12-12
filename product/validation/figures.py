"""Translate checked study outputs into public comparison views."""

import json
import math
import sys
from pathlib import Path


def row(name, val, note, ci=None):
    return [name, val, *(ci or [None, None]), note]


def chart(
    label,
    axis,
    unit,
    note,
    question,
    read,
    rows,
    goal=0,
    step=0.1,
    precision=2,
    lower=False,
):
    assert rows and len({r[0] for r in rows}) == len(rows)
    assert all(math.isfinite(r[1]) and (r[2] is None or r[3] >= r[2]) for r in rows)
    return dict(
        id=label.lower().replace(" ", "-"),
        label=label,
        axis=axis,
        unit=unit,
        note=note,
        question=question,
        read=read,
        rows=rows,
        goal=goal,
        step=step,
        precision=precision,
        direction="le" if lower else "ge",
    )


def story(tag, title, lead, source, method, scope, views):
    return dict(
        tag=tag,
        title=title,
        lead=lead,
        source=source,
        method=method,
        scope=scope,
        views=views,
    )


def build(x):
    names = {
        "total": "Total need",
        "priority": "Priority first",
        "balanced": "Balanced",
        "robust": "Robust",
    }
    plans = x["plans"]
    best = next(t for t in plans if t["plan"] == "robust")
    assert abs(best["worst_floor"] - 22.653) < 0.001 and x["pairs"] == 24531

    def panel(key):
        return [row(names[t["plan"]], key(t), "Tracts " + " and ".join(t["sites"])) for t in plans]

    return story(
        "Suffolk County · 24,531 possible pairs",
        "Which two sites hold up under pressure?",
        (
            "A plan chosen for the toughest conditions raises the weaker "
            "group\u2019s worst coverage from 16.02% to 22.65%. Under ideal "
            "conditions, total coverage falls from 49.94% to 40.29%."
        ),
        "CDC PLACES · 222 census tracts · Suffolk County, Massachusetts",
        (
            "Enumerate every pair of tract centres. In each of 18 cases "
            "change the detour factor, capacity per site and which group "
            "has 25% higher demand. Allocate divisible demand to maximize"
            " the lower of the two group coverage rates. Pick the pair "
            "with the best worst case."
        ),
        (
            "The 56 priority tracts and the other 166 are evaluated "
            "separately. The 2.5 km radius and detour factors approximate"
            " access. Capacity and demand shocks are scenarios. Local "
            "travel evidence would be needed to choose actual sites."
        ),
        [
            chart(
                "Worst case",
                "Minimum group coverage across 18 cases",
                "percent covered",
                ("For each pair, take the lower group coverage and then its worst scenario."),
                "Which plan clears a 20% floor?",
                (
                    "The robust pair is the only one that can reach the target in"
                    " every case. The table lists the two tract identifiers for "
                    "each objective."
                ),
                panel(lambda t: t["worst_floor"]),
                20,
                1,
                2,
            ),
            chart(
                "Total reach",
                "Overall coverage with unrestricted capacity",
                "percent covered",
                ("Baseline demand and no detour penalty. This view counts total modelled need."),
                "How much coverage would you trade?",
                (
                    "Maximizing the floor protects one group at a cost to total "
                    "reach. Set a minimum overall requirement first, then check "
                    "which remaining plans satisfy the worst-case target."
                ),
                panel(lambda t: t["baseline"]["overall"]),
                45,
                1,
                2,
            ),
            chart(
                "Each plan",
                "Mean of the two-group floor across cases",
                "percent covered",
                (
                    "Each of 18 stress cases receives equal weight. No "
                    "probability is assigned to a scenario."
                ),
                "Which result depends on pessimism?",
                (
                    "Compare a plan\u2019s typical floor with its worst floor. The two"
                    " metrics express different planning preferences."
                ),
                panel(lambda t: t["mean_floor"]),
                25,
                1,
                2,
            ),
            chart(
                "Detour",
                "Worst floor for the robust plan",
                "percent covered",
                ("At each detour factor, take the minimum across six capacity and demand cases."),
                "What happens if journeys get longer?",
                (
                    "The robust sites stay fixed while the effective reach "
                    "shrinks. These factors are stress assumptions, not measured "
                    "street travel times."
                ),
                [
                    row(
                        f"{d:g} \xd7 direct",
                        min(s["floor"] for s in best["scenarios"] if s["detour"] == d),
                        "Two capacities · three demand profiles",
                    )
                    for d in sorted(set(s["detour"] for s in best["scenarios"]))
                ],
                20,
                1,
                2,
            ),
        ],
    )


HERE = Path(__file__).resolve().parent
MODEL = {
    "name": "CivicDecision OS",
    "key": "civic",
    "ink": "#155852",
    "pale": "#e6f2ee",
    "bg": "#10353b",
    "accent": "#ffb194",
    "headline": "Two sites. Eighteen stress tests.",
    "context": "Suffolk County  /  222 tracts",
    "cap": "Lowest group coverage across scenarios",
    "nav": "Access under stress",
    "repo": "https://github.com/limingrui679-design/civicdecision-os/tree/main/product/validation",
}


def payload():
    base = json.loads((HERE / "results.json").read_text())
    return dict(**MODEL, **build(base))


if __name__ == "__main__":
    data = payload()
    out = HERE / "evidence.json"
    if "--check" in sys.argv:
        if data != json.loads(out.read_text()):
            raise SystemExit("Public view differs from the study")
    else:
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    print(data["key"], len(data["views"]), "comparisons")
