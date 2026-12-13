"""Generate the public comparison module directly from the verified results."""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build(data):
    core = {k: v for k, v in data.items() if k not in ("details", "rows")}
    d = data["details"]
    views = []
    labels = [r[0] for r in data["rows"]]

    def add(title, caption, rows=None, metric=None, unit=None, digits=None):
        active = rows if rows is not None else data["rows"]
        if len({r[0] for r in active}) != len(active) or len(active) < 2:
            raise ValueError(title)
        for r in active:
            if len(r) == 4 and not r[3][0] <= r[1] <= r[3][1]:
                raise ValueError(r)
        views.append(
            {
                "name": title,
                "note": caption,
                "rows": active,
                "metric": metric or data["metric"],
                "unit": data["unit"] if unit is None else unit,
                "digits": data["digits"] if digits is None else digits,
            }
        )

    tag, teaser, button = (
        "222 tracts",
        "Moving two sites raised 30-minute walking coverage from 35.74% to 39.59%.",
        "Trace walks",
    )
    add(
        "30 min · 5 km/h",
        "The first two estimates use the same sites. Routes © OpenStreetMap contributors.",
    )
    keys = ["radius", "frozen", "rerouted", "fixed"]
    for speed in [3, 4, 5]:
        block = d["scenario"][str(speed * 500)]
        for field, title in [
            ("coverage", "Overall"),
            ("priority", "Priority group"),
            ("other", "Other tracts"),
        ]:
            if speed == 5 and field == "coverage":
                continue
            names = [*labels, "Original sites"]
            rows = [
                [name, block[k][field], f"Site tracts {' and '.join(block[k]['pair'])}."]
                for k, name in zip(keys[: 3 if speed == 5 else 4], names, strict=False)
            ]
            add(
                f"{title} · {speed} km/h",
                "Walk for 30 minutes to sites chosen by radius or by street distance."
                + (" The last row keeps the original 5 km/h radius sites." if speed != 5 else "")
                + " Routes © OpenStreetMap contributors.",
                rows,
                f"{title} coverage at {speed} km/h",
                "%",
                2,
            )
    core.update(
        {
            "key": "civic",
            "tag": tag,
            "teaser": teaser,
            "action": button,
            "filter": "Measure",
            "code": "https://github.com/limingrui679-design/civicdecision-os/tree/main/product/validation/extension",
            "views": views,
        }
    )
    return core


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument(
        "--public", type=Path, default=(HERE / "../../../web-demo/public").resolve()
    )
    a = parser.parse_args()
    src = HERE / "results.json"
    module = build(json.loads(src.read_text(encoding="utf-8")))
    text = (
        "// Generated from product/validation/extension/results.json by views.py.\nexport default "
        + json.dumps(module, ensure_ascii=False, indent=2, allow_nan=False)
        + ";\n"
    )
    js = a.public / "extension.js"
    raw = a.public / "extension.json"
    if a.check:
        if js.read_text(encoding="utf-8") != text or raw.read_bytes() != src.read_bytes():
            raise SystemExit("The public views or the machine-readable results changed")
    else:
        js.write_text(text, encoding="utf-8")
        raw.write_bytes(src.read_bytes())
    print(len(module["views"]), "public views checked" if a.check else "public views generated")


if __name__ == "__main__":
    main()
