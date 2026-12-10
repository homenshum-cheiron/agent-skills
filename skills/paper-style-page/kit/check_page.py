#!/usr/bin/env python3
"""check_page.py: render a canvas source locally in headless Chrome and fail on layout problems.

usage: check_page.py SOURCE.canvas.tsx [--budget 7000] [--width 1280] [--assets DIR ...] [--shots DIR] [--max-words 60]
                                       [--max-fig-px 260] [--json] [--name KEY]

Checks, run in the DEFAULT state (folds closed) and once per tab if the Page has role=tab buttons:
  1 height      page height at --width must be <= --budget px
  2 size        every visible image or chart is <= 1/2 of the column wide and <= --max-fig-px tall
  3 words       no visible text block over --max-words words (put long text in a collapsed <Section>)
  4 console     no page errors, console errors or failed requests
  5 captions    every visible <figure> has a caption; every visible image or chart sits in a <figure>
  6 svg-text    no invisible SVG text (fill too close to its background, or fully transparent)
Escape hatches (use sparingly, they show up in review): data-allow-long on an element, data-allow-nofig on an image.
Needs: node + esbuild and react (run `npm install` in the kit folder), python playwright and a Chrome or Chromium browser.
The render harness (harness/canvas-shim.mjs) is an open stand-in for the Grok Bot canvas runtime; see README.md.
"""
import argparse, glob, http.server, json, os, shutil, subprocess, sys, threading, functools

HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS = os.path.join(HERE, "harness")
def find_esbuild():
    """ESBUILD env var, then the kit's own node_modules (npm install), then esbuild on PATH."""
    cands = [os.environ.get("ESBUILD"), os.path.join(HERE, "node_modules", ".bin", "esbuild"), shutil.which("esbuild")]
    for c in cands:
        if c and os.path.exists(c):
            return c
    sys.exit("esbuild not found. Run `npm install` in %s, or set ESBUILD=/path/to/esbuild." % HERE)

def find_chrome():
    """CHROME env var, then common Chrome/Chromium locations, then Playwright's own Chromium."""
    c = os.environ.get("CHROME")
    if c:
        return c
    for name in ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"]:
        p = shutil.which(name)
        if p:
            return p
    for p in ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium"]:
        if os.path.exists(p):
            return p
    return None  # let Playwright use its bundled Chromium

ESBUILD = find_esbuild()
CHROME = find_chrome()

def ensure_harness():
    os.makedirs(os.path.join(HARNESS, "assets"), exist_ok=True)
    for f in ["index.html", "canvas-shim.mjs"]:
        if not os.path.exists(os.path.join(HARNESS, f)):
            sys.exit("missing harness file %s" % f)

def _esbuild(args):
    try:
        r = subprocess.run([ESBUILD] + args + ["--bundle", "--format=esm", "--log-level=error", '--define:process.env.NODE_ENV="production"'],
                           cwd=HERE, capture_output=True, text=True)
    except OSError as e:
        sys.exit("esbuild did not run (%s). Its npm package ships a placeholder until its install script runs; "
                 "run `npm install-scripts approve esbuild && npm rebuild esbuild`, or set ESBUILD=/path/to/esbuild." % e)
    if r.returncode != 0:
        print("BUILD FAILED\n" + r.stderr); sys.exit(2)

def build(src, key):
    """Bundle the Page (grok/canvas -> open stand-in, react from node_modules) and the harness entry."""
    entry = os.path.join(HARNESS, "app-entry.mjs")
    with open(entry, "w") as f:
        f.write('import { mount } from "./canvas-shim.mjs";\nimport App from %s;\nmount(App);\n' % json.dumps(os.path.abspath(src)))
    try:
        _esbuild([entry, "--jsx=automatic", "--outfile=" + os.path.join(HARNESS, key + ".app.js"),
                  "--alias:grok/canvas=" + os.path.join(HARNESS, "canvas-shim.mjs"), "--loader:.tsx=tsx"])
    finally:
        os.remove(entry)

JS_CHECK = r"""
() => {
  const out = { height: document.documentElement.scrollHeight, size: [], words: [], captions: [], svgtext: [] };
  const h1 = document.querySelector('h1');
  const tl = document.querySelector('[role=tablist]');
  const colW = tl ? tl.getBoundingClientRect().width : (h1 && h1.parentElement ? h1.parentElement.getBoundingClientRect().width : 560);
  out.colW = Math.round(colW);
  const vis = (el) => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return r.width > 2 && r.height > 2 && cs.visibility !== 'hidden' && cs.display !== 'none' && !el.closest('[role=dialog]'); };
  const label = (el) => (el.getAttribute('alt') || el.getAttribute('aria-label') || el.textContent || el.tagName).slice(0, 60);
  const sized = [...document.querySelectorAll('img, svg[role=img], [data-minichart]')].filter(vis);
  const seen = new Set();
  for (const el of sized) {
    if (el.closest('[data-minichart]') && el.tagName.toLowerCase() === 'svg') continue;
    const r = el.getBoundingClientRect();
    if (r.width < 24) continue;
    if (r.width > colW * 0.5 + 4 || r.height > OVERH) out.size.push(el.tagName.toLowerCase() + ' ' + Math.round(r.width) + 'x' + Math.round(r.height) + ' (limit ' + Math.round(colW * 0.5) + 'x' + OVERH + '): ' + label(el));
    const inFig = el.closest('figure');
    if (!inFig && !el.closest('[data-allow-nofig]') && !el.hasAttribute('data-allow-nofig')) out.captions.push('no <figure> caption around ' + el.tagName.toLowerCase() + ': ' + label(el));
  }
  for (const f of [...document.querySelectorAll('figure')].filter(vis)) {
    const c = f.querySelector('figcaption');
    if (!c || c.innerText.trim().split(/\s+/).length < 3) out.captions.push('figure without caption: ' + (f.getAttribute('data-fig') || '?'));
  }
  const count = (s) => (s.trim().match(/\S+/g) || []).length;
  const inlineWords = (el) => { let n = 0; for (const c of el.childNodes) { if (c.nodeType === 3) n += count(c.textContent || ''); else if (c.nodeType === 1 && !['svg', 'SCRIPT', 'STYLE', 'BUTTON', 'PRE'].includes(c.tagName)) { const d = getComputedStyle(c).display; if (d.startsWith('inline') && d !== 'inline-flex' && d !== 'inline-grid') n += inlineWords(c); } } return n; };
  for (const el of document.body.querySelectorAll('*')) {
    if (['SCRIPT', 'STYLE', 'PRE', 'CODE', 'svg', 'BUTTON'].includes(el.tagName) || el.closest('svg, pre, [data-allow-long]')) continue;
    const d = getComputedStyle(el).display; if (d.startsWith('inline') && d !== 'inline-flex' && d !== 'inline-grid') continue;
    if (!vis(el)) continue;
    const w = inlineWords(el);
    if (w > MAXW) out.words.push(w + ' words: ' + (el.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 70));
  }
  const parse = (c) => { const m = /rgba?\(([^)]+)\)/.exec(c); if (!m) return null; const v = m[1].split(',').map((x) => parseFloat(x)); return { r: v[0], g: v[1], b: v[2], a: v.length > 3 ? v[3] : 1 }; };
  const lum = (c) => { const f = (x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const bgOf = (el) => { for (let e = el; e; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor); if (c && c.a > 0.5) return c; } return { r: 252, g: 252, b: 252, a: 1 }; };
  for (const t of document.querySelectorAll('svg text, svg tspan')) {
    if (!(t.textContent || '').trim() || !vis(t.closest('svg'))) continue;
    const cs = getComputedStyle(t); const fill = parse(cs.fill);
    if (!fill) { out.svgtext.push('no fill: ' + t.textContent.slice(0, 30)); continue; }
    const bg = bgOf(t); const a = fill.a * parseFloat(cs.opacity || '1');
    const mix = { r: fill.r * a + bg.r * (1 - a), g: fill.g * a + bg.g * (1 - a), b: fill.b * a + bg.b * (1 - a) };
    const l1 = lum(mix), l2 = lum(bg); const cr = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    if (cr < 2.0) out.svgtext.push('contrast ' + cr.toFixed(2) + ' fill ' + cs.fill + ' on rgb(' + Math.round(bg.r) + ',' + Math.round(bg.g) + ',' + Math.round(bg.b) + '): "' + t.textContent.slice(0, 30) + '"');
  }
  return out;
}
"""

def dead_code(src):
    """Names declared once and never used again (top-level const/function/type and grok/canvas imports). Warn only: the template keeps unused kit parts."""
    import re
    s = open(src).read()
    names = set(re.findall(r"^(?:const|function|type) ([A-Za-z_][A-Za-z0-9_]*)", s, re.M))
    m = re.search(r'^import \{([^}]*)\} from "grok/canvas";', s, re.M)
    for m in re.finditer(r'^import \{([^}]*)\} from "grok/canvas";', s, re.M):
        names |= {x.strip().split(" as ")[-1] for x in m.group(1).split(",") if x.strip() and not x.strip().startswith("type ")}
    return sorted(n for n in names if len(re.findall(r"\b" + re.escape(n) + r"\b", s)) <= 1)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source"); ap.add_argument("--budget", type=int, default=7000); ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--assets", action="append", default=[]); ap.add_argument("--shots"); ap.add_argument("--max-words", type=int, default=60)
    ap.add_argument("--max-fig-px", type=int, default=260); ap.add_argument("--json", action="store_true"); ap.add_argument("--name", default="checkpage")
    a = ap.parse_args()
    ensure_harness()
    for d in a.assets:
        for f in glob.glob(os.path.join(d, "*.png")) + glob.glob(os.path.join(d, "*.jpg")) + glob.glob(os.path.join(d, "*.svg")):
            shutil.copy(f, os.path.join(HARNESS, "assets"))
    build(a.source, a.name)
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *x, **k): pass
    handler = functools.partial(Quiet, directory=HARNESS)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler); port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    from playwright.sync_api import sync_playwright
    results = []; errors = []
    js = JS_CHECK.replace("OVERH", str(a.max_fig_px)).replace("MAXW", str(a.max_words))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"]) if CHROME else p.chromium.launch()
        pg = b.new_page(viewport={"width": a.width, "height": 1000})
        pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)[:200]))
        pg.on("console", lambda m: errors.append("console.error: " + m.text[:200]) if m.type == "error" and "favicon" not in m.text and "404" not in m.text else None)
        pg.on("response", lambda r: errors.append("HTTP %d %s" % (r.status, r.url)) if r.status >= 400 and "favicon" not in r.url else None)
        pg.on("requestfailed", lambda r: errors.append("request failed " + r.url))
        pg.goto("http://127.0.0.1:%d/index.html?p=%s" % (port, a.name)); pg.wait_for_timeout(2500)
        tabs = pg.locator("[role=tab]"); n = tabs.count()
        states = [("default", None)] + [(("tab:" + (tabs.nth(i).get_attribute("id") or str(i))), i) for i in range(n)] if n else [("default", None)]
        if n: states = [(s, i) for s, i in states if i is not None]
        for name, i in states:
            if i is not None: tabs.nth(i).click(); pg.wait_for_timeout(800); pg.evaluate("window.scrollTo(0,0)")
            r = pg.evaluate(js); r["state"] = name; results.append(r)
            if a.shots:
                os.makedirs(a.shots, exist_ok=True)
                pg.screenshot(path=os.path.join(a.shots, "check-" + name.replace(":", "-") + ".png"), full_page=True)
        b.close()
    srv.shutdown()
    fails = []
    for r in results:
        s = r["state"]
        if r["height"] > a.budget: fails.append(("height", s, "%d px > budget %d" % (r["height"], a.budget)))
        for k in ("size", "words", "captions", "svgtext"):
            for m in r[k][:6]: fails.append((k if k != "svgtext" else "svg-text", s, m))
    for e in sorted(set(errors))[:8]: fails.append(("console", "all", e))
    summary = {"dead_code": dead_code(a.source), "column_px": results[0]["colW"], "budget": a.budget, "heights": {r["state"]: r["height"] for r in results}, "failures": [{"check": c, "state": s, "detail": m} for c, s, m in fails]}
    if a.json: print(json.dumps(summary, indent=1))
    else:
        print("column %d px, budget %d px" % (summary["column_px"], a.budget))
        for k, v in summary["heights"].items(): print("  height %-18s %6d px %s" % (k, v, "OK" if v <= a.budget else "OVER"))
        checks = ["height", "size", "words", "console", "captions", "svg-text"]
        for c in checks:
            f = [x for x in fails if x[0] == c]
            print(("PASS " if not f else "FAIL ") + c + ("" if not f else " (%d)" % len(f)))
            for _, s, m in f: print("     [%s] %s" % (s, m))
    dead = dead_code(a.source)
    if dead and not a.json: print("WARN dead-code (declared, never used; delete before publishing unless the kit keeps it): " + ", ".join(dead))
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
