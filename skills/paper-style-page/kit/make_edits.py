#!/usr/bin/env python3
"""Turn "live source -> new source" into a few region edits for EditCanvas ($file: paths).

usage: make_edits.py LIVE.tsx NEW.tsx OUTDIR [--gap 120] [--ctx 2]
LIVE.tsx = the Page source taken from ReadCanvas (from `import {` to the last `}`), NEW.tsx = your tested build.
Writes OUTDIR/rN_old.txt and rN_new.txt, checks that applying them in order to LIVE gives NEW, and prints the call plan.
Rules for the calls (learned the hard way):
  * EditCanvas allows 4 `$file:` args per call, so send 2 regions per call, one call at a time.
  * EditCanvas TYPE-CHECKS after every call. If a region only compiles together with a later one (for example a dead-code
    region that deletes what the top still uses), the call fails and the tool keeps your source as a draft with id
    `draft-<canvas_id>`. Send the next regions to that draft id; it publishes as soon as the whole thing type-checks.
  * Upload new images with WriteCanvasAsset BEFORE the edits (limit 20 assets per canvas, old ones count).
"""
import argparse, difflib, os
ap = argparse.ArgumentParser(); ap.add_argument("live"); ap.add_argument("new"); ap.add_argument("out")
ap.add_argument("--gap", type=int, default=120); ap.add_argument("--ctx", type=int, default=2)
a = ap.parse_args()
A = open(a.live).read().rstrip("\n"); B = open(a.new).read().rstrip("\n")
al = A.split("\n"); bl = B.split("\n")
ops = [o for o in difflib.SequenceMatcher(None, al, bl, autojunk=False).get_opcodes() if o[0] != "equal"]
if not ops: raise SystemExit("no differences")
groups = []; cur = [ops[0]]
for o in ops[1:]:
    if o[1] - cur[-1][2] <= a.gap: cur.append(o)
    else: groups.append(cur); cur = [o]
groups.append(cur)
os.makedirs(a.out, exist_ok=True)
sim = A
for gi, g in enumerate(groups, 1):
    a0 = max(0, g[0][1] - a.ctx); a1 = min(len(al), g[-1][2] + a.ctx)
    b0 = g[0][3] - (g[0][1] - a0); b1 = g[-1][4] + (a1 - g[-1][2])
    old = "\n".join(al[a0:a1]); new = "\n".join(bl[b0:b1])
    assert sim.count(old) == 1, "region %d is not unique in the live source; raise --ctx" % gi
    sim = sim.replace(old, new)
    open(os.path.join(a.out, "r%d_old.txt" % gi), "w").write(old); open(os.path.join(a.out, "r%d_new.txt" % gi), "w").write(new)
    print("region %d: live lines %d-%d, %d -> %d chars" % (gi, a0 + 1, a1, len(old), len(new)))
assert sim == B, "simulated result differs from NEW"
print("OK: %d regions reproduce NEW exactly. Send %d EditCalls with 2 regions each." % (len(groups), (len(groups) + 1) // 2))
