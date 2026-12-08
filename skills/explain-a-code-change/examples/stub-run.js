// Synthetic stub run for retry-with-backoff.html. Run: node stub-run.js
// It runs the old code and the new code from layer 5 with a stub fetch and a
// recording setTimeout. No network. No real waiting. It measures calls and the
// wait values that were asked for, not real latency.
const src_old = `async function fetchJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error("HTTP " + res.status);
  return res.json();
}`;
const src_new = `const RETRY_STATUS = new Set([429, 500, 502, 503, 504]);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function fetchJson(url, { retries = 3, baseMs = 200 } = {}) {
  for (let attempt = 0; ; attempt++) {
    const res = await fetch(url);
    if (res.ok) return res.json();
    if (!RETRY_STATUS.has(res.status) || attempt >= retries) {
      throw new Error("HTTP " + res.status);
    }
    await sleep(baseMs * 2 ** attempt);
  }
}`;
async function run(src, statuses) {
  const waits = []; let calls = 0;
  globalThis.setTimeout = (fn, ms) => { waits.push(ms); fn(); };
  globalThis.fetch = async () => { const s = statuses[calls++]; return { ok: s === 200, status: s, json: async () => ({ summary: "ok" }) }; };
  const fetchJson = new Function(src + "; return fetchJson;")();
  let out;
  try { await fetchJson("x"); out = "summary shown"; } catch (e) { out = "error: " + e.message; }
  return { calls, waits, out };
}
(async () => {
  for (const [name, src] of [["old", src_old], ["new", src_new]]) {
    for (const st of [[503,503,503,200],[404],[200]]) console.log(name, JSON.stringify(st), JSON.stringify(await run(src, st)));
  }
  console.log("new all-503", JSON.stringify(await run(src_new,[503,503,503,503])));
})();
