import checkStudy, { coldStart } from "./validation/browser.mjs";
import { chromium } from "playwright";
import fs from "node:fs";
import crypto from "node:crypto";
import assert from "node:assert/strict";
import { fileURLToPath } from "node:url";

process.chdir(fileURLToPath(new URL(".", import.meta.url)));
fs.mkdirSync(".artifacts", { recursive: true });
const root = fileURLToPath(new URL("../web-demo/", import.meta.url));
const site = {
  slug: "civicdecision-os",
  live: "https://civicdecision-os.limingrui2.chatgpt.site",
  code: "https://github.com/limingrui679-design/civicdecision-os/tree/main/web-demo",
  guide: "https://github.com/limingrui679-design/civicdecision-os/tree/main/product",
};
const base = (process.env.PRODUCT_URL || "http://127.0.0.1:4812").replace(/\/$/, "");
const live = base === site.live;
const read = (f) => JSON.parse(fs.readFileSync(root + "app/" + f + ".json", "utf8"));
const sha = (b) => crypto.createHash("sha256").update(b).digest("hex");
const result = { site: site.slug, origin: base, viewports: {}, files: {}, errors: [] };
const errors = result.errors;
const viewports = [320, 390, 768, 1024, 1440];
const render = (p) =>
  p.evaluate(
    () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r()))),
  );
const seen = async (p, w, where) => {
  const width = await p.evaluate(() =>
    Math.max(document.documentElement.scrollWidth, document.body.scrollWidth),
  );
  assert(width <= w + 1, where + " overflow " + w + " -> " + width);
};
const indexChoice = async (p, name, v) => {
  await p
    .getByRole("group", { name, exact: true })
    .getByRole("button", { name: String(v), exact: true })
    .evaluate((el) => el.click());
};

async function files(p) {
  const manifest = JSON.parse(fs.readFileSync(root + "public/studies/release.json", "utf8"));
  const names = Object.keys(manifest.assets).map((x) => x.slice("public".length));
  names.unshift("/studies/release.json");
  for (let k = 0; k < names.length; k += 4)
    await Promise.all(
      names.slice(k, k + 4).map(async (name) => {
        const r = await p.request.get(base + name, { timeout: 45000, maxRetries: 2 });
        assert.equal(r.status(), 200, name);
        const digest = sha(await r.body());
        assert.equal(digest, sha(fs.readFileSync(root + "public" + name)), name);
        result.files[name] = digest;
        await r.dispose();
      }),
    );
}
// Capture the copy action without reading or writing a user's clipboard.
async function sharedView(p, m) {
  await p.getByRole("button", { name: "Trace changes", exact: true }).click();
  const map = p.locator("#county");
  const before = await map.getAttribute("data-map-state");
  const tract = read("tracts").areas[221].id;
  assert.equal(before, `v1-2-5-2-2-${tract}-1-1-90-100`);
  await p.evaluate(() => {
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: {
        writeText: async (s) => {
          window.lastLink = s;
        },
      },
    });
    const u = new URL(location.href);
    u.searchParams.set("unrelated", "ignore");
    history.replaceState(history.state, "", u);
  });
  await p.locator("[data-study-open=head]").click();
  await p.locator("[data-sheet]").last().click();
  const cut = p.locator("#trial-cut");
  await cut.press("End");
  const reference = await cut.inputValue();
  const sheet = await p.locator("[data-sheet][aria-pressed=true]").getAttribute("data-sheet");
  await p.locator("[data-set=copy]").click();
  await p.waitForFunction(() => Boolean(window.lastLink));
  const link = new URL(await p.evaluate(() => window.lastLink));
  assert.equal(link.origin, new URL(base).origin);
  assert.deepEqual([...link.searchParams.keys()].sort(), ["plan", "study", "target"]);
  assert.equal(link.searchParams.get("plan"), before);
  await p.goto(link.href, { waitUntil: "domcontentloaded" });
  await p.locator("#validation-study").waitFor();
  assert.equal(
    await p.locator("[data-sheet][aria-pressed=true]").getAttribute("data-sheet"),
    sheet,
  );
  assert.equal(await cut.inputValue(), reference);
  await p.keyboard.press("Escape");
  await p.locator("#validation-study").waitFor({ state: "detached" });
  assert.equal(await map.getAttribute("data-map-state"), before);
  assert.equal(await p.locator("[data-inspection]").getAttribute("data-inspection"), tract);
  assert.equal(await p.locator('path[fill="url(#hatch)"]').count(), 56);
  assert.equal(await p.getByLabel("Compare coverage for").inputValue(), "2");
  for (const faulty of [before.replace(tract, "00000000000"), "v1-9", before + "-extra"]) {
    await p.evaluate((value) => {
      const u = new URL(location.href);
      u.searchParams.set("plan", value);
      history.replaceState(history.state, "", u);
      window.dispatchEvent(new PopStateEvent("popstate"));
    }, faulty);
    await render(p);
    assert.equal(await map.getAttribute("data-map-state"), "v1-2-2.5-1-0-auto-0-0-75-60");
  }
  for (const [sel, prop] of [
    [".case-note > span", "color"],
    [".boundary-ribbon > span", "backgroundColor"],
  ]) {
    assert.equal(
      await p
        .locator(sel)
        .first()
        .evaluate((e, k) => getComputedStyle(e)[k], prop),
      "rgb(171, 64, 43)",
    );
  }
  m.sharedView = { sheet, reference, plan: before, invalidInputs: 3 };
}

async function civic(p, w, m) {
  const rows = read("coverage"),
    fr = read("frontier"),
    geo = read("tracts");
  assert.equal(await p.locator(".cd-tract").count(), 222);
  m.tracts = 222;
  const lens = p.getByLabel("Compare coverage for");
  let choices = 0;
  for (const sites of [1, 2]) {
    await indexChoice(p, "Sites", sites);
    for (const radius of [1.25, 2.5, 5]) {
      await indexChoice(p, "Service radius", radius + " km");
      const r = rows.filter((x) => x.site_count === sites && x.radius === radius);
      for (const [j, key] of ["overall", "priority", "new_tracts"].entries()) {
        await lens.selectOption(String(j));
        await render(p);
        assert.deepEqual(
          await p.locator(".cd-options strong").allTextContents(),
          r.map((x) => x[key].toFixed(2) + "%"),
        );
        choices += 3;
      }
      const trace = p.getByRole("button", { name: "Trace changes", exact: true });
      await trace.click();
      await render(p);
      const moves = geo.areas.map((v, c) =>
        r[1].reached.includes(c)
          ? r[2].reached.includes(c)
            ? "Both plans"
            : "Lost"
          : r[2].reached.includes(c)
            ? "Gained"
            : "Neither",
      );
      assert.deepEqual(
        await p.locator(".cd-tract").evaluateAll((a) => a.map((x) => x.dataset.change)),
        moves,
      );
      assert.deepEqual(
        await p.locator("[data-move]").allTextContents(),
        ["Both plans", "Gained", "Lost", "Neither"].map((k) =>
          String(moves.filter((m) => m === k).length),
        ),
      );
      await p.getByRole("button", { name: "Show selected plan" }).click();
      m.transitionChecks = (m.transitionChecks || 0) + moves.length;
      for (let k = 0; k < 3; k++) {
        await p.locator('[data-plan="' + k + '"]').evaluate((el) => el.click());
        await render(p);
        assert.equal(await p.locator('.cd-tract[fill="#15776e"]').count(), r[k].covered_tracts);
        assert.deepEqual(
          await p
            .locator('.cd-tract[fill="#15776e"]')
            .evaluateAll((a) => a.map((x) => x.dataset.tract).sort()),
          r[k].reached.map((z) => geo.areas[z].id).sort(),
        );
      }
    }
  }
  m.measures = choices;
  m.plans = rows.length;
  await p.getByRole("button", { name: "Highlight priority tracts" }).click();
  assert.equal(await p.locator('path[fill="url(#hatch)"]').count(), 56);
  const select = p.getByLabel("Inspect a tract");
  assert.equal(await select.locator("option").count(), 222);
  await select.selectOption("221");
  await render(p);
  assert.equal(
    await p.locator("[data-inspection]").getAttribute("data-inspection"),
    geo.areas[221].id,
  );
  const dropdown = p.locator(".cd-settings select");
  for (const a of [0, 50, 75, 90]) {
    await dropdown.first().selectOption(String(a));
    for (const b of [50, 60, 75, 90, 100]) {
      await dropdown.last().selectOption(String(b));
      await render(p);
      assert.deepEqual(
        await p.locator(".cd-threshold strong").allTextContents(),
        fr.filter((e) => e.all === a && e.priority === b).map((x) => x.radius.toFixed(3) + " km"),
      );
    }
  }
  m.pilot = fr.length;
  await p.locator(".case-tabs button").last().click();
  await p.getByText("Recommendation withheld", { exact: true }).first().waitFor();
  await seen(p, w, "pilot");
  await sharedView(p, m);
}
(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    await Promise.all(
      viewports.map(async (w) => {
        const p = await browser.newPage({
          viewport: { width: w, height: w < 500 ? 860 : 960 },
          acceptDownloads: true,
        });
        p.setDefaultTimeout(30000);
        p.on("pageerror", (e) => errors.push([w, "exception", e.message.slice(0, 130)]));
        p.on("response", (r) => {
          if (r.url().startsWith(base) && r.status() >= 400)
            errors.push([w, r.status(), r.url().slice(0, 140)]);
        });
        try {
          const nav = await p.goto(base + "/", { waitUntil: "networkidle", timeout: 40000 });
          assert.equal(nav.status(), 200);
          await p.locator("h1:visible").first().waitFor();
          const m = (result.viewports[w] = {
            heading: await p.locator("h1:visible").first().innerText(),
          });
          await seen(p, w, "home");
          for (const name of ["Evidence layers in the reference case", "Installation commands"]) {
            assert.equal(await p.getByRole("group", { name, exact: true }).count(), 1);
          }
          const source = p.locator('[data-repo="code"]');
          assert(await source.isVisible(), "Source link is hidden");
          for (const [id, url] of Object.entries({
            code: site.code,
            guide: site.guide,
            manifest: "/studies/release.json",
          })) {
            assert.equal(await p.locator('[data-repo="' + id + '"]').getAttribute("href"), url);
          }
          m.links = 3;
          if (w === 390 || w === 1440) {
            await p.evaluate(() => document.fonts.ready);
            await render(p);
            await p.screenshot({
              path: ".artifacts/" + (live ? "live" : "local") + "-" + w + ".png",
              animations: "disabled",
            });
          }
          if (w === 1024) await files(p);
          if (w === 390 || w === 1440) {
            m.validation = await checkStudy(p, true);
            await p.evaluate(() => window.scrollTo(0, 0));
          }
          if (w === 390 || w === 1440) await civic(p, w, m);
        } catch (e) {
          errors.push([w, e.stack.slice(0, 670)]);
        } finally {
          await p.close();
        }
      }),
    );
    if (!live) result.coldStart = await coldStart(browser, base);
  } finally {
    await browser.close();
  }
  result.verified = !errors.length;
  fs.writeFileSync(
    ".artifacts/" + (live ? "live" : "local") + ".json",
    JSON.stringify(result, null, 2),
  );
  console.log(
    site.slug,
    result.verified,
    Object.keys(result.files).length,
    "hashes",
    Object.keys(result.viewports),
    JSON.stringify(errors).slice(0, 1500),
  );
  process.exitCode = errors.length ? 1 : 0;
})();
