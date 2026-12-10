#!/usr/bin/env python3
"""Readable screenshots of a Page source in the local harness (check_page.py only saves tiny full-page shots).

usage: snap_page.py SOURCE.canvas.tsx --out DIR [--assets DIR]... [--name KEY] [--height 1300] [--scale 1.4]
Writes: top.png, tab-<id>.png (one per role=tab, viewport-sized crop of the top of that tab),
        ard.png (the mind map, first level opened), carousel.png (first screenshot carousel, element only).
Self-contained like check_page.py (vendored esbuild and harness/).
"""
import argparse, functools, glob, http.server, os, shutil, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_page as cp

ap = argparse.ArgumentParser()
ap.add_argument("source"); ap.add_argument("--out", required=True); ap.add_argument("--assets", action="append", default=[])
ap.add_argument("--name", default="snap"); ap.add_argument("--height", type=int, default=1300); ap.add_argument("--scale", type=float, default=1.4)
a = ap.parse_args()
cp.ensure_harness()
for d in a.assets:
    for f in glob.glob(os.path.join(d, "*.png")) + glob.glob(os.path.join(d, "*.jpg")) + glob.glob(os.path.join(d, "*.svg")):
        shutil.copy(f, os.path.join(cp.HARNESS, "assets"))
cp.build(a.source, a.name)
os.makedirs(a.out, exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *x, **k): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=cp.HARNESS)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=cp.CHROME, args=["--no-sandbox"]) if cp.CHROME else p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": a.height}, device_scale_factor=a.scale)
    pg.goto("http://127.0.0.1:%d/index.html?p=%s" % (port, a.name)); pg.wait_for_timeout(2500)
    pg.screenshot(path=os.path.join(a.out, "top.png"))
    tabs = pg.locator("[role=tab]")
    for i in range(tabs.count()):
        tid = (tabs.nth(i).get_attribute("id") or str(i)).replace("ptab-", "")
        tabs.nth(i).click(); pg.wait_for_timeout(700); pg.evaluate("window.scrollTo(0,0)")
        pg.screenshot(path=os.path.join(a.out, "tab-%s.png" % tid))
    mm = pg.locator("[data-mindmap]").first
    if mm.count():
        mm.scroll_into_view_if_needed(); pg.wait_for_timeout(300); mm.screenshot(path=os.path.join(a.out, "ard.png"))
    car = pg.locator("[data-carousel]").first
    if car.count():
        car.scroll_into_view_if_needed(); pg.wait_for_timeout(300); car.screenshot(path=os.path.join(a.out, "carousel.png"))
    b.close()
print("wrote shots to", a.out)
