import assert from "node:assert/strict";
import test, { after, before } from "node:test";
import { fileURLToPath } from "node:url";
import { unstable_dev } from "wrangler";

let worker;
before(async () => {
  const build = new URL("../dist/server/", import.meta.url);
  worker = await unstable_dev(fileURLToPath(new URL("index.js", build)), {
    config: fileURLToPath(new URL("wrangler.json", build)),
    ip: "127.0.0.1",
    port: 0,
    local: true,
    logLevel: "error",
    experimental: { disableExperimentalWarning: true, disableDevRegistry: true },
  });
});
after(async () => {
  await worker?.stop();
});

function requestPath(path = "/") {
  return worker.fetch(path, { headers: { accept: "text/html" } });
}

test("renders the CivicDecision public walkthrough", async () => {
  const response = await requestPath();
  assert.equal(response.status, 200);
  const html = await response.text();
  assert.match(html, /CivicDecision OS · Auditable urban intervention analysis/);
  assert.match(html, /Urban decisions/);
  assert.match(html, /Suffolk heat access/);
  assert.match(html, /76 \/ 96/);
  assert.match(html, /20 withheld/);
  assert.match(html, /Simulation ≠ observed impact/);
  assert.doesNotMatch(html, /codex-preview|Your site is taking shape|react-loading-skeleton/i);
});

test("exposes bounded build identity without upgrading public evidence", async () => {
  const response = await requestPath("/build-info.json");
  assert.equal(response.status, 200);
  assert.equal(response.headers.get("cache-control"), "no-store");
  assert.equal(response.headers.get("x-content-type-options"), "nosniff");
  const payload = await response.json();
  assert.equal(payload.project, "CivicDecision OS");
  assert.equal(payload.packageVersion, "0.8.1");
  assert.equal(payload.repository, "limingrui679-design/civicdecision-os");
  assert.match(payload.evidenceBoundary, /not evidence of production deployment/);
});
