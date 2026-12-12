"use client";

import { useState, useSyncExternalStore } from "react";
import data from "./tracts.json";
import plans from "./coverage.json";
import frontier from "./frontier.json";

const areas = data.areas;
const geo = new Map(areas.map((t, i) => [t.id, i]));
const names = ["Original plan", "Total need first", "Priority first"];
const goals = ["All 222 tracts", "Priority 56", "Added 212"];
const fields = ["overall", "priority", "new_tracts"] as const;
const pct = (value: number) => value.toFixed(2) + "%";
const label = (id: string) => (Number(id.slice(-6)) / 100).toFixed(2).replace(/\.00$/, "");
const repo =
  "https://github.com/limingrui679-design/civicdecision-os/tree/d0eccdbeb263881713d36d9e0a3500d901bfe0fa/examples/";
function Choice({
  title,
  values,
  active,
  select,
  km = false,
}: {
  title: string;
  values: number[];
  active: number;
  select: (x: number) => void;
  km?: boolean;
}) {
  return (
    <div className="cd-choice" role="group" aria-label={title}>
      <span>{title}</span>
      <div>
        {values.map((v) => (
          <button key={v} aria-pressed={v === active} onClick={() => select(v)}>
            {v}
            {km ? " km" : ""}
          </button>
        ))}
      </div>
    </div>
  );
}

// The map and stress test use different models. A share link stores both sets
// of controls without applying the chart's threshold to the map.
const readPlan = () => new URL(location.href).searchParams.get("plan") || "";
const watchPlan = (notify: () => void) => {
  window.addEventListener("popstate", notify);
  return () => window.removeEventListener("popstate", notify);
};
const defaults = {
  budget: 2,
  radius: 2.5,
  method: 1,
  lens: 0,
  selected: null as number | null,
  priority: false,
  trace: false,
  overall: 75,
  target: 60,
};

function decodePlan(text: string) {
  // v1 stores a tract's public GEOID so that reordering the data cannot move the marker.
  const v =
    /^v1-(1|2)-(1\.25|2\.5|5)-([012])-([012])-(auto|[0-9]{11})-([01])-([01])-(0|50|75|90)-(50|60|75|90|100)$/.exec(
      text,
    );
  if (!v) return defaults;
  const selected = v[5] === "auto" ? null : geo.get(v[5]);
  if (selected === undefined) return defaults;
  return {
    budget: +v[1],
    radius: +v[2],
    method: +v[3],
    lens: +v[4],
    selected,
    priority: v[6] === "1",
    trace: v[7] === "1",
    overall: +v[8],
    target: +v[9],
  };
}

export function County() {
  const plan = useSyncExternalStore(watchPlan, readPlan, () => "");
  return <CountyMap key={plan} restored={decodePlan(plan)} />;
}

function CountyMap({ restored }: { restored: typeof defaults }) {
  const [radius, setRadius] = useState(restored.radius);
  const [budget, setBudget] = useState(restored.budget);
  const [method, setMethod] = useState(restored.method);
  const [selected, select] = useState(restored.selected);
  const [priority, showPriority] = useState(restored.priority);
  const [overall, setOverall] = useState(restored.overall);
  const [target, setTarget] = useState(restored.target);
  const [lens, setLens] = useState(restored.lens);
  const [trace, setTrace] = useState(restored.trace);
  const view = [
    "v1",
    budget,
    radius,
    method,
    lens,
    selected === null ? "auto" : areas[selected].id,
    Number(priority),
    Number(trace),
    overall,
    target,
  ].join("-");
  const rows = plans.filter((v) => v.radius === radius && v.site_count === budget);
  const active = rows[method],
    covered = new Set(active.reached),
    sites = active.sites.map((id) => geo.get(id)!);
  const focus = selected ?? sites[0],
    point = areas[focus];
  const selectors: [string, number[], number, (n: number) => void][] = [
    ["Overall target", [0, 50, 75, 90], overall, setOverall],
    ["Priority target", [50, 60, 75, 90, 100], target, setTarget],
  ];
  const thresholds = frontier.filter((x) => x.all === overall && x.priority === target);
  const initial = new Set(rows[1].reached),
    revised = new Set(rows[2].reached);
  const transitions = areas.map((_, j) =>
    initial.has(j) ? (revised.has(j) ? 0 : 2) : revised.has(j) ? 1 : 3,
  );
  const groups = ["Both plans", "Gained", "Lost", "Neither"];
  const fills = ["#21615d", "#006ba6", "#ad411d", "#c6dbd5"];
  const counts = groups.map((_, j) => transitions.filter((t) => t === j).length);
  const change = active[fields[lens]] - rows[0][fields[lens]];
  return (
    <>
      <section id="county" className="cd-atlas" data-map-state={view}>
        <div className="cd-question">
          <div className="cd-head">
            <p className="cd-label">Suffolk County, Massachusetts</p>
            <h1>
              Where should we
              <br /> place <em>{budget === 1 ? "one site" : "two sites"}?</em>
            </h1>
            <p>
              Two plans compete for the same budget. Should sites cover the most need overall or
              reach more of the 56 tracts with the highest hardship rates?
            </p>
            <div className="cd-config">
              <Choice title="Sites" active={budget} values={[1, 2]} select={setBudget} />
              <Choice
                title="Service radius"
                active={radius}
                values={[1.25, 2.5, 5]}
                select={setRadius}
                km
              />
            </div>
          </div>
          <div className="cd-selectors">
            <div className="cd-measure">
              <b>Modeled need covered</b>
              <select
                aria-label="Compare coverage for"
                value={lens}
                onChange={(e) => setLens(Number(e.target.value))}
              >
                {goals.map((x, i) => (
                  <option key={x} value={i}>
                    {x}
                  </option>
                ))}
              </select>
            </div>
            <div className="cd-options" role="group" aria-label="Site plan">
              {rows.map((row, i) => (
                <button
                  data-plan={i}
                  key={row.method}
                  onClick={() => {
                    setMethod(i);
                    setTrace(false);
                  }}
                  aria-pressed={method === i}
                >
                  <span>{names[i]}</span>
                  <i aria-hidden="true">
                    <i style={{ width: pct(row[fields[lens]]) }} />
                  </i>
                  <strong>{pct(row[fields[lens]])}</strong>
                </button>
              ))}
            </div>
            <p className="cd-reading" aria-live="polite">
              {method === 0 ? (
                <>
                  The original plan keeps the locations from the ten-tract pilot.{" "}
                  <strong>{active.covered_tracts} of 222</strong> tract centers are in reach.
                </>
              ) : (
                <>
                  Compared with the original plan, coverage for{" "}
                  {["all tracts", "priority tracts", "the additional tracts"][lens]} is{" "}
                  <strong>
                    {Math.abs(change).toFixed(2)} percentage points{" "}
                    {change < 0 ? "lower" : "higher"}
                  </strong>
                  .
                </>
              )}
            </p>
            <div className="cd-trace">
              <button aria-pressed={trace} onClick={() => setTrace(!trace)}>
                {trace ? "Show selected plan" : "Trace changes"}
              </button>
              <a className="cd-text" href="#comparison">
                Compare all three plans
              </a>
            </div>
          </div>
        </div>
        <figure className="cd-map">
          <figcaption>
            <span>{trace ? "Total need first to priority first" : names[method]}</span>
            <button onClick={() => showPriority(!priority)} aria-pressed={priority}>
              Highlight priority tracts
            </button>
          </figcaption>
          <div className="cd-drawing">
            <svg
              viewBox="-13.9 -12.9 27.8 25.8"
              role="img"
              aria-label={
                trace
                  ? `Priority plan gains ${counts[1]} tract centers and loses ${counts[2]} compared with total need first`
                  : names[method] +
                    ", " +
                    active.covered_tracts +
                    " of 222 modeled tract centers in reach"
              }
            >
              <defs>
                <pattern
                  id="hatch"
                  width=".26"
                  height=".26"
                  patternUnits="userSpaceOnUse"
                  patternTransform="rotate(35)"
                >
                  <line y2=".26" stroke="#102b32" strokeWidth=".078" />
                </pattern>
              </defs>
              <g stroke="#f9fcfb" strokeWidth=".035" fillRule="evenodd">
                {data.context.map((path, i) => (
                  <path key={i} d={path} fill="#c5d1d0" />
                ))}
                {areas.map((a, i) => (
                  <path
                    key={a.id}
                    d={a.shape}
                    data-tract={a.id}
                    onClick={() => select(i)}
                    className="cd-tract"
                    data-change={trace ? groups[transitions[i]] : undefined}
                    fill={trace ? fills[transitions[i]] : covered.has(i) ? "#15776e" : "#a9c7bd"}
                  >
                    <title>
                      {"Tract " +
                        label(a.id) +
                        " · " +
                        (trace
                          ? groups[transitions[i]]
                          : covered.has(i)
                            ? "In reach"
                            : "Outside radius") +
                        " · " +
                        a.rate +
                        "% transport hardship"}
                    </title>
                  </path>
                ))}
              </g>
              <g pointerEvents="none">
                {priority &&
                  areas.map((a) =>
                    a.p ? <path key={a.id} fill="url(#hatch)" d={a.shape} /> : null,
                  )}
                {!trace &&
                  sites.map((i) => (
                    <circle
                      key={i}
                      cx={areas[i].xy[0]}
                      cy={areas[i].xy[1]}
                      r={radius}
                      fill="#ff885e12"
                      stroke="#ab391d"
                      strokeWidth=".072"
                      strokeDasharray=".21 .11"
                    />
                  ))}
                {!trace &&
                  areas.map((a, i) => (
                    <circle
                      key={a.id}
                      cx={a.xy[0]}
                      cy={a.xy[1]}
                      r=".053"
                      fill={covered.has(i) ? "#e3fff0" : "#567e7c"}
                    />
                  ))}
                <path fill="none" d={point.shape} stroke="#102b32" strokeWidth=".11" />
                {!trace &&
                  sites.map((i) => (
                    <g key={i} transform={"translate(" + areas[i].xy.join(" ") + ")"}>
                      <circle r=".44" fill="#102b32" stroke="#fff" strokeWidth=".085" />
                      <circle r=".235" fill="#ff8967" />
                    </g>
                  ))}
                <g
                  fill="#294952"
                  className="cd-map-scale"
                  fontSize=".67"
                  fontFamily="Arial,sans-serif"
                >
                  <text x="-12.7" y="-11.25" letterSpacing=".08">
                    SUFFOLK
                  </text>
                  <text x="-12.7" y="-10.41">
                    MA · 25025
                  </text>
                  <path
                    d="M11.5 -9.25L11.5 -10.8 M11.2 -10.3L11.5 -10.8L11.8 -10.3"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth=".085"
                  />
                  <text x="11.5" y="-11.17" textAnchor="middle">
                    N
                  </text>
                  <text x="8.45" y="10.65" textAnchor="middle">
                    5 km
                  </text>
                  <path d="M5.95 11v.3h5v-.3" stroke="currentColor" strokeWidth=".09" fill="none" />
                </g>
              </g>
            </svg>
          </div>
          {trace ? (
            <div className="cd-key">
              {groups.map((g, j) => (
                <span key={g}>
                  <i style={{ background: fills[j] }} />
                  {g} {counts[j]}
                </span>
              ))}
            </div>
          ) : (
            <div className="cd-legend">
              <span>In reach</span>
              <span>Outside</span>
              <span>Candidate site</span>
              {priority && <span>Priority</span>}
            </div>
          )}
          <div className="cd-inspect">
            <label>
              Tract
              <select
                aria-label="Inspect a tract"
                value={focus}
                onChange={(e) => select(Number(e.target.value))}
              >
                {areas.map((r, i) => (
                  <option key={r.id} value={i}>
                    {label(r.id)}
                  </option>
                ))}
              </select>
            </label>
            <p data-inspection={point.id} aria-live="polite">
              {trace
                ? groups[transitions[focus]]
                : covered.has(focus)
                  ? "In reach"
                  : "Outside radius"}{" "}
              · {point.adult.toLocaleString("en-US")} adults · {point.rate.toFixed(1)}% transport
              hardship{point.p ? " · Priority" : ""}
            </p>
          </div>
        </figure>
      </section>
      <section className="cd-notes" id="comparison">
        <div>
          <p className="cd-label">County comparison</p>
          <h2>Who gains access?</h2>
          <div className="cd-shift" aria-live="polite">
            <p>
              Switching from total need first to priority first brings{" "}
              <b>{counts[1]} tract centers</b> into range and takes <b>{counts[2]}</b> out, at the
              same budget and radius.
            </p>
            <div className="cd-stack" aria-hidden="true">
              {counts.map((c, j) => (
                <i key={j} style={{ width: `${(100 * c) / 222}%`, background: fills[j] }} />
              ))}
            </div>
            <div className="cd-key">
              {groups.map((g, j) => (
                <span key={g}>
                  <i style={{ background: fills[j] }} />
                  {g} <b data-move={j}>{counts[j]}</b>
                </span>
              ))}
            </div>
            <p>
              Each center counts once here. The percentages weight centers by estimated need.
              “Added” covers the 212 tracts outside the pilot.
            </p>
          </div>
          <p>
            Each county plan considers {active.alternatives.toLocaleString("en-US")} possible{" "}
            {budget === 1 ? "sites" : "pairs"} at {radius} km. Priority means the 56 tracts with the
            highest estimated rates of transportation hardship.
          </p>
        </div>
        <div>
          <div className="cd-table">
            <div>
              <span>Plan</span>
              <span>All</span>
              <span>Priority</span>
              <span>Added</span>
            </div>
            {rows.map((r, i) => (
              <div data-comparison={i} key={r.method} className={i === method ? "cd-on" : ""}>
                <b>{names[i]}</b>
                {fields.map((k) => (
                  <span key={k}>{pct(r[k])}</span>
                ))}
              </div>
            ))}
          </div>
          <p>
            Candidate tract IDs for <strong>{names[method]}</strong> &nbsp;{" "}
            {active.sites.join(" · ")}. The “Added” column covers only the 212 tracts outside the
            pilot.
          </p>
        </div>
      </section>
      <details className="cd-source">
        <summary>Map sources, assumptions and downloads</summary>
        <p>
          We weight each tract by its adult population multiplied by the CDC PLACES estimate of
          transportation hardship. A tract counts as covered if its center falls within the selected
          straight-line radius of any candidate. Shading marks the status of that center. Local
          streets, transport capacity and facility availability would need separate assessment.
        </p>
        <p>
          The pilot uses the first ten geographic IDs. Its locations were chosen for 75% overall and
          60% priority coverage, then fixed for the county comparison. The county plans use the full
          geography. Outlines come from the U.S. Census Bureau’s 2023 cartographic boundaries. The
          12 grey areas without matching study points do not enter the calculation.
        </p>
        <div>
          <a
            data-repo="guide"
            href="https://github.com/limingrui679-design/civicdecision-os/tree/main/product"
            target="_blank"
            rel="noopener noreferrer"
          >
            Architecture and checks
          </a>
          <a data-repo="manifest" href="/studies/release.json" download>
            Release checksums
          </a>
          <a href="/studies/county-access.json" download>
            18 comparisons
          </a>
          <a href="/studies/cdc-places.json" download>
            222 records
          </a>
          <a href="https://data.cdc.gov/d/yjkw-uj5s">CDC PLACES 2025</a>
          <a href="https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_25_tract_500k.zip">
            Census geometry (ZIP)
          </a>
          <a href={repo + "suffolk-county-transfer/"}>Reproduce results</a>
        </div>
      </details>
      <section id="pilot" className="cd-notes cd-pilot">
        <div>
          <p className="cd-label">Original ten tracts</p>
          <h2>What does a second site buy?</h2>
          <p>
            Return to the pilot and set two coverage targets. The shortest feasible radius changes
            with the budget. A wider catchment changes the model’s definition of access.
          </p>
        </div>
        <div>
          <div className="cd-settings">
            {selectors.map(([name, levels, selectedValue, update]) => (
              <label key={name}>
                {name}
                <select value={selectedValue} onChange={(e) => update(Number(e.target.value))}>
                  {levels.map((v) => (
                    <option value={v} key={v}>
                      {v}%
                    </option>
                  ))}
                </select>
              </label>
            ))}
          </div>
          <div className="cd-threshold" aria-live="polite">
            {thresholds.map((r) => (
              <div key={r.count}>
                <span>{r.count === 1 ? "One site" : "Up to two sites"}</span>
                <strong>{r.radius.toFixed(3)} km</strong>
              </div>
            ))}
          </div>
          <p>
            At a 1.25 km limit,{" "}
            {thresholds[0].radius <= 1.25
              ? "both budgets work."
              : thresholds[1].radius <= 1.25
                ? "only the two-site budget works."
                : "neither budget meets these targets."}
          </p>
          <div className="cd-files">
            <a href="/studies/frontier.csv" download>
              All 40 pilot scenarios
            </a>
            <a href={repo + "suffolk-radius-frontier/"}>Check the model</a>
          </div>
        </div>
      </section>
    </>
  );
}
