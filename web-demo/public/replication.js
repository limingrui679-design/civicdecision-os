// Read-only study. A link encodes only a slice and a reference row.
// Public study data is independent of any notes or live workspace inputs.
const spec = {
  title: "Do two sites still protect both groups under a new measure?",
  answer:
    "Across 13 new counties, robust siting lifted the mean worst-case group coverage from 7.78% to 12.17% for mobility difficulty. It beat total-first in 11 counties and tied in 2. Uncapped overall coverage fell from 27.89% to 22.24%.",
  metric: "Mean coverage floor for mobility difficulty (%)",
  unit: "%",
  digits: 2,
  method:
    "Using CDC PLACES, each policy chose two sites per county from 129,975 pairs in total, using transportation hardship. We kept the sites and priority groups fixed, switched demand weights to mobility difficulty and averaged each county's lowest group coverage across 18 scenarios. Suffolk served only as a replication check.",
  boundary:
    "Both measures are modeled estimates from the same release. The exercise tests a change of proxy and geography. It cannot establish actual trips, parcel feasibility or service use.",
  source: "CDC PLACES, 2025 census tract estimates, Massachusetts",
  sourceUrl: "https://data.cdc.gov/d/yjkw-uj5s",
  tag: "MA · 13 counties",
  teaser: "A two-site plan protected more of the least covered group in 11 counties.",
  action: "Compare counties",
  filter: "County",
  accent: "#105e57",
  tint: "#e1f1ec",
  reading:
    "The floor is the lower coverage rate of the two groups under the toughest scenario. Each county counts once. Higher means stronger protection.",
  key: "civic",
  code: "https://github.com/limingrui679-design/civicdecision-os/tree/main/product/validation/replication",
  views: [
    {
      name: "13 counties · mean",
      rows: [
        ["Total first", 7.784448, "27.89% overall without caps or extra travel"],
        ["Priority first", 6.630452, "26.65% overall without caps or extra travel"],
        ["Balanced", 10.342452, "23.57% overall without caps or extra travel"],
        ["Robust", 12.166248, "22.24% overall without caps or extra travel"],
      ],
      note: "",
    },
    {
      name: "Barnstable",
      rows: [
        ["Total first", 2.43960996, "13.92% overall · sites 25001012602 / 25001014600"],
        ["Priority first", 0.0, "9.97% overall · sites 25001012602 / 25001013700"],
        ["Balanced", 2.43960996, "13.92% overall · sites 25001012602 / 25001014600"],
        ["Robust", 6.37743831, "8.21% overall · sites 25001012001 / 25001012800"],
      ],
      note: "56 tracts · 14 priority tracts · 1,540 possible pairs. The rows identify the two selected census tracts. Overall coverage uses baseline travel without capacity caps.",
    },
    {
      name: "Berkshire",
      rows: [
        ["Total first", 0.0, "24.48% overall · sites 25003900900 / 25003922100"],
        ["Priority first", 0.0, "21.91% overall · sites 25003900900 / 25003921300"],
        ["Balanced", 11.3604489, "20.55% overall · sites 25003900300 / 25003912100"],
        ["Robust", 11.3604489, "20.55% overall · sites 25003900300 / 25003912100"],
      ],
      note: "40 tracts · 10 priority tracts · 780 possible pairs. The rows identify the two selected census tracts. Overall coverage uses baseline travel without capacity caps.",
    },
    {
      name: "Bristol",
      rows: [
        ["Total first", 3.90098411, "27.19% overall · sites 25005640600 / 25005651400"],
        ["Priority first", 3.90098411, "27.19% overall · sites 25005640600 / 25005651400"],
        ["Balanced", 7.02629209, "21.54% overall · sites 25005640201 / 25005650800"],
        ["Robust", 8.68635624, "16.15% overall · sites 25005640201 / 25005650300"],
      ],
      note: "130 tracts · 33 priority tracts · 8,385 possible pairs. The rows identify the two selected census tracts. Overall coverage uses baseline travel without capacity caps.",
    },
    {
      name: "Dukes",
      rows: [
        ["Total first", 37.51925044, "52.95% overall · sites 25007200100 / 25007200200"],
        ["Priority first", 37.51925044, "52.95% overall · sites 25007200100 / 25007200200"],
        ["Balanced", 37.51925044, "52.95% overall · sites 25007200100 / 25007200200"],
        ["Robust", 37.51925044, "52.95% overall · sites 25007200100 / 25007200200"],
      ],
      note: "4 tracts · 1 priority tracts · 6 possible pairs. The rows identify the two selected census tracts. Overall coverage uses baseline travel without capacity caps.",
    },
    {
      name: "Essex",
      rows: [
        ["Total first", 0.0, "27.56% overall · sites 25009205500 / 25009250100"],
        ["Priority first", 0.0, "27.56% overall · sites 25009205500 / 25009250100"],
        ["Balanced", 3.31714553, "13.13% overall · sites 25009204600 / 25009205100"],
        ["Robust", 5.46108264, "14.50% overall · sites 25009206300 / 25009217401"],
      ],
      note: "173 tracts · 44 priority tracts · 14,878 possible pairs. The rows identify the two selected census tracts. Overall coverage uses baseline travel without capacity caps.",
    },
    {
      name: "Franklin",
      rows: [
        ["Total first", 5.22242282, "23.10% overall · sites 25011040501 / 25011041301"],
        ["Priority first", 5.22242282, "23.10% overall · sites 25011040501 / 25011041301"],
        ["Balanced", 13.31031498, "22.95% overall · sites 25011040800 / 25011041200"],
        ["Robust", 13.31031498, "22.66% overall · sites 25011040800 / 25011041301"],
      ],
      note: "19 tracts · 5 priority tracts · 171 possible pairs. The rows identify the two selected census tracts. Overall coverage uses baseline travel without capacity caps.",
    },
    {
      name: "Hampden",
      rows: [
        ["Total first", 6.32723767, "26.48% overall · sites 25013800500 / 25013802300"],
        ["Priority first", 1.83845502, "24.39% overall · sites 25013801902 / 25013811500"],
        ["Balanced", 2.29058311, "20.64% overall · sites 25013802400 / 25013810800"],
        ["Robust", 8.24837832, "18.35% overall · sites 25013800500 / 25013810700"],
      ],
      note: "104 tracts · 26 priority tracts · 5,356 possible pairs. The rows identify the two selected census tracts. Overall coverage uses baseline travel without capacity caps.",
    },
    {
      name: "Hampshire",
      rows: [
        ["Total first", 2.20915839, "20.48% overall · sites 25015820600 / 25015821903"],
        ["Priority first", 0.0, "14.18% overall · sites 25015820300 / 25015820600"],
        ["Balanced", 7.32927783, "18.35% overall · sites 25015821903 / 25015822300"],
        ["Robust", 10.51219966, "14.42% overall · sites 25015820101 / 25015821901"],
      ],
      note: "35 tracts · 9 priority tracts · 595 possible pairs. The rows identify the two selected census tracts. Overall coverage uses baseline travel without capacity caps.",
    },
    {
      name: "Middlesex",
      rows: [
        ["Total first", 2.67081347, "15.43% overall · sites 25017341400 / 25017351203"],
        ["Priority first", 0.18497697, "16.33% overall · sites 25017311900 / 25017341400"],
        ["Balanced", 5.54613157, "11.43% overall · sites 25017350701 / 25017351203"],
        ["Robust", 6.08919444, "9.99% overall · sites 25017350900 / 25017352500"],
      ],
      note: "354 tracts · 89 priority tracts · 62,481 possible pairs. The rows identify the two selected census tracts. Overall coverage uses baseline travel without capacity caps.",
    },
    {
      name: "Nantucket",
      rows: [
        ["Total first", 35.15340648, "78.13% overall · sites 25019950201 / 25019950400"],
        ["Priority first", 35.15340648, "78.13% overall · sites 25019950201 / 25019950400"],
        ["Balanced", 35.15340648, "78.13% overall · sites 25019950201 / 25019950400"],
        ["Robust", 35.15340648, "78.13% overall · sites 25019950201 / 25019950400"],
      ],
      note: "6 tracts · 2 priority tracts · 15 possible pairs. The rows identify the two selected census tracts. Overall coverage uses baseline travel without capacity caps.",
    },
    {
      name: "Norfolk",
      rows: [
        ["Total first", 4.88162698, "14.33% overall · sites 25021400401 / 25021417704"],
        ["Priority first", 2.37637646, "13.56% overall · sites 25021417704 / 25021420302"],
        ["Balanced", 7.66734746, "14.38% overall · sites 25021400401 / 25021418002"],
        ["Robust", 8.55078411, "11.96% overall · sites 25021400401 / 25021417202"],
      ],
      note: "153 tracts · 39 priority tracts · 11,628 possible pairs. The rows identify the two selected census tracts. Overall coverage uses baseline travel without capacity caps.",
    },
    {
      name: "Plymouth",
      rows: [
        ["Total first", 0.0, "21.45% overall · sites 25023510400 / 25023511301"],
        ["Priority first", 0.0, "21.45% overall · sites 25023510400 / 25023511301"],
        ["Balanced", 1.49207362, "10.71% overall · sites 25023502101 / 25023511200"],
        ["Robust", 2.78595733, "9.06% overall · sites 25023511302 / 25023521102"],
      ],
      note: "110 tracts · 28 priority tracts · 5,995 possible pairs. The rows identify the two selected census tracts. Overall coverage uses baseline travel without capacity caps.",
    },
    {
      name: "Worcester",
      rows: [
        ["Total first", 0.87331846, "17.03% overall · sites 25027730401 / 25027732500"],
        ["Priority first", 0.0, "15.76% overall · sites 25027731900 / 25027732600"],
        ["Balanced", 0.0, "7.67% overall · sites 25027730100 / 25027730801"],
        ["Robust", 4.10640758, "12.15% overall · sites 25027710400 / 25027730901"],
      ],
      note: "191 tracts · 48 priority tracts · 18,145 possible pairs. The rows identify the two selected census tracts. Overall coverage uses baseline travel without capacity caps.",
    },
  ],
};
const host = document.querySelector("#follow-up");
const enc = (s) =>
  String(s).replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );
const num = (v, d = spec.digits) =>
  v
    .toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d })
    .replace(/^-/, "−");
const signed = (x) => (x > 0 ? "+" : "") + num(x) + (spec.unit === "%" ? " pp" : spec.unit);
const value = (v) => num(v) + spec.unit;
const dom = (root, q) => root.querySelector(q);
const viewUrl = (a, b) => {
  const u = new URL(location.pathname, location.origin);
  u.searchParams.set("replica", a + "." + b);
  return u;
};
function chart(rows, reference, width, standalone = false, slice = "") {
  const narrow = width < 600,
    left = narrow ? 9 : Math.max(182, Math.min(245, width * 0.26));
  const right = narrow ? width - 10 : width - 108;
  const W = right - left;
  const spans = rows.some((r) => r[3]);
  const values = rows.flatMap((r) => [r[1], ...(r[3] || [])]);
  const lo = Math.min(0, ...values),
    hi = Math.max(0, ...values);
  const x = (v) => left + (W * (v - lo)) / (hi - lo || 1);
  const zero = x(0);
  const step = narrow ? 78 : 59,
    header = standalone ? 115 : 0;
  const H = header + step * rows.length + 29 + (standalone ? 70 : 0);
  const ink = "#122635",
    accent = spec.accent;
  const text = (x, y, s, sz, weight = 500, anchor = "start", color = ink) =>
    `<text x="${x}" y="${y}" font-size="${sz}" font-weight="${weight}" text-anchor="${anchor}" fill="${color}">${enc(s)}</text>`;
  const line = (a, b, c, d, color, stroke = 1, dash = "") =>
    `<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" stroke="${color}" stroke-width="${stroke}" stroke-dasharray="${dash}"/>`;
  const pieces = [
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${H}" width="${width}" height="${H}" role="img" aria-label="${enc(spec.metric + ". " + slice + ". " + rows.map((r) => r[0] + " " + value(r[1]) + (r[3] ? " interval " + r[3].map((v) => num(v)).join(" to ") : "")).join(". "))}" font-family="Arial, sans-serif"><rect width="100%" height="100%" fill="white"/>`,
  ];
  if (standalone)
    pieces.push(
      text(12, 32, spec.title, 23, 700),
      text(12, 63, spec.metric + "   /   " + slice, 17, 600),
      text(
        12,
        90,
        (spans ? "Whiskers show 95% intervals. " : "") +
          "Diamond marks the reference. Bars start at zero.",
        15,
      ),
    );
  rows.forEach((row, i) => {
    const [name, v, , ci] = row;
    const top = header + i * step,
      y = top + (narrow ? 47 : 29),
      at = x(v);
    const col = i === reference ? ink : accent;
    if (i === reference)
      pieces.push(
        `<rect x="0" y="${top + 2}" width="100%" height="${step - 4}" rx="6" fill="#edf3f6"/>`,
      );
    const ty = narrow ? top + 23 : y + 5;
    pieces.push(
      text(9, ty, name, narrow ? 13 : 14, i === reference ? 700 : 500),
      text(width - 9, ty, value(v), narrow ? 13 : 15, 700, "end", col),
      line(left, y, right, y, "#ced9dd", 2),
      line(zero, y - 15, zero, y + 15, "#5d6c76", 1.1),
      line(zero, y, at, y, col, ci ? 7 : 11),
    );
    if (ci)
      pieces.push(
        line(x(ci[0]), y, x(ci[1]), y, ink, 1.7),
        ...ci.map((v) => line(x(v), y - 7, x(v), y + 7, ink, 1.8)),
      );
    pieces.push(
      i === reference
        ? `<path d="M${at} ${y - 8} l8 8 -8 8 -8 -8Z" stroke="white" stroke-width="1.5" fill="${col}"/>`
        : `<circle cx="${at}" cy="${y}" r="5.8" stroke="white" stroke-width="1.6" fill="${col}"/>`,
    );
  });
  const lowEnd = H - (standalone ? 70 : 0);
  const ticks = [
    [lo, left, "start"],
    [hi, right, "end"],
  ];
  if (lo < 0 && hi > 0 && Math.min(zero - left, right - zero) > 58) ticks.push([0, zero, "middle"]);
  for (const [v, at, a] of ticks)
    pieces.push(text(at, lowEnd - 8, num(v, v === 0 ? 0 : spec.digits), 12, 600, a, "#485866"));
  if (standalone)
    pieces.push(text(12, lowEnd + 24, spec.source, 15), text(12, lowEnd + 49, spec.code, 14));
  return pieces.join("") + "</svg>";
}
function download(name, type, data) {
  const u = URL.createObjectURL(new Blob([data], { type })),
    a = document.createElement("a");
  a.href = u;
  a.download = spec.key + "-" + name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(u), 2000);
}
function mount(origin, idx = 0, ref = 0) {
  if (document.querySelector("dialog[open]")) return;
  const d = document.createElement("dialog");
  d.id = "replica";
  d.setAttribute("aria-labelledby", "replica-title");
  d.style.setProperty("--rp", spec.accent);
  document.body.append(d);
  const options = (labels) =>
    labels.map((v, i) => `<option value="${i}">${enc(v)}</option>`).join("");
  d.innerHTML = `<div class="rp-head"><span>${enc(spec.tag)}</span><button type="button" data-rp="close" autofocus>Close <span aria-hidden="true">×</span></button></div>
 <div class="rp-body">
 <h2 id="replica-title">${enc(spec.title)}</h2><p class="rp-find">${enc(spec.answer)}</p>
 <div class="rp-tools">
 <label ${spec.views.length < 2 ? "hidden" : ""}>${enc(spec.filter)}<select data-rp="slice">${options(spec.views.map((v) => v.name))}</select></label>
 <label>Compare against<select data-rp="ref"></select></label>
 <button data-rp="reset" type="button">Reset comparison</button>
 </div>
 <div class="rp-results">
 <section aria-labelledby="rp-caption"><h3 id="rp-caption">${enc(spec.metric)}</h3>
 <p class="rp-key"></p>
 <div data-rp="plot"></div><p class="rp-reading"></p></section>
 <section aria-labelledby="rp-caption2"><h3 id="rp-caption2">Difference from <span data-rp="base"></span></h3>
 <div data-rp="list"></div></section></div>
 <div class="rp-controls">
 <button type="button" data-rp="share">Copy comparison link</button>
 <button type="button" data-rp="image">Save chart (SVG)</button>
 <button type="button" data-rp="csv">Download CSV</button></div>
 <p role="status" class="rp-msg"></p>
 <div class="rp-context"><div><h3>How we tested it</h3><p>${enc(spec.method)}</p></div>
 <div><h3>Reading the result</h3><p>${enc(spec.boundary)}</p></div></div>
 <div class="rp-links"><a target="_blank" rel="noopener noreferrer" href="${enc(spec.sourceUrl)}">${enc(spec.source)} ↗</a>
 <a target="_blank" rel="noopener noreferrer" href="${enc(spec.code)}">Reproduce on GitHub ↗</a>
 <a href="${enc(new URL("replication.json", import.meta.url).href)}" download="${spec.key}-results.json">Full results (JSON)</a></div></div>`;
  const el = (n) => dom(d, '[data-rp="' + n + '"]');
  const select = el("slice"),
    pick = el("ref"),
    plot = el("plot"),
    note = dom(d, ".rp-msg");
  let cur, rows;
  const draw = () => {
    if (plot.clientWidth > 0) plot.innerHTML = chart(rows, ref, plot.clientWidth, false, cur.name);
  };
  function update(index, choice) {
    idx = index;
    cur = spec.views[idx];
    rows = cur.rows;
    ref = choice >= 0 && choice < rows.length ? choice : 0;
    select.value = String(idx);
    pick.innerHTML = options(rows.map((r) => r[0]));
    pick.value = String(ref);
    const [label, base] = rows[ref];
    el("base").textContent = label;
    el("list").innerHTML = rows
      .map(
        ([name, v, hint], i) =>
          `<div class="rp-pair"><div><strong>${enc(name)}</strong><b>${i === ref ? "Reference" : enc(signed(v - base))}</b></div><span>${enc(hint)}</span></div>`,
      )
      .join("");
    dom(d, ".rp-key").textContent =
      cur.name +
      " · ◆ Reference" +
      (rows.some((r) => r[3]) ? " · Whiskers show 95% intervals" : "");
    dom(d, ".rp-reading").textContent = cur.note || spec.reading;
    note.textContent = "";
    draw();
    const u = new URL(location.href);
    u.searchParams.set("replica", idx + "." + ref);
    history.replaceState(history.state, "", u);
    if (idx || ref) note.textContent = "Showing " + cur.name + " compared with " + label + ".";
  }
  function exportRows() {
    const csv = [
      [
        "Slice",
        "Measure",
        "Group",
        "Value",
        "Low 95%",
        "High 95%",
        "Reference",
        "Difference",
        "Difference unit",
        "Details",
        "Source",
      ],
      ...rows.map(([name, v, detail, ci]) => [
        cur.name,
        spec.metric,
        name,
        v,
        ci?.[0],
        ci?.[1],
        rows[ref][0],
        +(v - rows[ref][1]).toFixed(9),
        spec.unit === "%" ? "pp" : spec.unit,
        detail,
        spec.sourceUrl,
      ]),
    ];
    return (
      csv
        .map((row) => row.map((v) => '"' + String(v ?? "").replaceAll('"', '""') + '"').join(","))
        .join("\r\n") + "\r\n"
    );
  }
  const prior = document.body.style.overflow;
  document.body.style.overflow = "hidden";
  d.showModal();
  update(idx, ref);
  const observer = new ResizeObserver(draw);
  observer.observe(plot);
  select.onchange = () => update(Number(select.value), ref);
  pick.onchange = () => update(idx, Number(pick.value));
  el("reset").onclick = () => {
    update(0, 0);
    note.textContent = "Original comparison restored.";
  };
  el("close").onclick = () => d.close();
  d.onclose = () => {
    observer.disconnect();
    d.remove();
    document.body.style.overflow = prior;
    const u = new URL(location.href);
    u.searchParams.delete("replica");
    history.replaceState(history.state, "", u);
    if (origin?.isConnected) origin.focus({ preventScroll: true });
  };
  el("share").onclick = async () => {
    const link = viewUrl(idx, ref).href;
    try {
      await navigator.clipboard.writeText(link);
      note.textContent = "Comparison link copied. Includes only this slice and reference.";
    } catch {
      note.textContent = "Copy this link · " + link;
    }
  };
  el("csv").onclick = () => {
    download("comparison.csv", "text/csv;charset=utf-8", exportRows());
    note.textContent = "Saved the comparison and its source.";
  };
  el("image").onclick = () => {
    download(
      "comparison.svg",
      "image/svg+xml;charset=utf-8",
      chart(rows, ref, 1160, true, cur.name),
    );
    note.textContent = "Saved the chart with labels and source.";
  };
}
function start() {
  if (!host || host.childElementCount) return;
  host.style.setProperty("--rp", spec.accent);
  host.style.setProperty("--rp-bg", spec.tint);
  const link = document.createElement("button");
  link.type = "button";
  link.setAttribute("aria-haspopup", "dialog");
  link.dataset.rp = "open";
  link.innerHTML = `<span class="rp-tag"><svg width="22" height="20" viewBox="0 0 22 20" aria-hidden="true"><path d="M2 4h10m-10 6h17M2 16h7" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="15" cy="4" r="2" fill="currentColor"/><circle cx="12" cy="16" r="2" fill="currentColor"/></svg>${enc(spec.tag)}</span><span class="rp-topic">${enc(spec.teaser)}</span><span class="rp-go">${enc(spec.action)} <b aria-hidden="true">↗</b></span>`;
  link.onclick = () => mount(link);
  host.append(link);
  function enter() {
    const u = new URL(location.href);
    if (u.searchParams.has("study")) return;
    const m = u.searchParams.get("replica")?.match(/^(\d{1,3})\.(\d{1,3})$/);
    if (!m) return;
    const slice = spec.views[Number(m[1])];
    if (slice?.rows[Number(m[2])]) mount(link, Number(m[1]), Number(m[2]));
  }
  if (document.readyState === "complete") enter();
  else window.addEventListener("load", enter, { once: true });
}
start();
