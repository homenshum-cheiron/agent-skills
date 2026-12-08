#!/usr/bin/env python3
"""Check the shape of a single-file HTML page that explains a code change.

Usage: check_artifact.py PAGE.html
Exit 0: every rule passed. Exit 1: findings, one per line as "rule: message".
Exit 2: the file could not be read.

It checks structure only. It cannot tell whether a number is right, whether a
box matches the code, or whether the page looks right.
"""
from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

LAYERS = ["story", "closer-look", "system-view", "evidence", "code-change"]
KINDS = {"measured", "calculated", "estimated"}
STATUSES = {"built", "proposed", "open"}
ACTORS = {"human", "code", "model"}
CONTROLS = {"play", "scrub", "back", "next", "restart"}
VOID = {"meta", "link", "input", "br", "hr", "img", "source", "area", "base", "col", "embed", "wbr"}
SVG_SHAPES = {"path", "rect", "circle", "line", "polygon", "polyline", "ellipse", "use", "stop", "tspan", "text"}
EXTERNAL = re.compile(r"^\s*(?:https?:)?//", re.I)


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []          # [(tag, attrs, layer)]
        self.layers = []         # (n, name)
        self.external = []       # (tag, attr, value)
        self.scripts = []        # script text blocks
        self.styles = []         # style text blocks
        self.nums = []           # attrs of class=num elements
        self.controls = []       # (data-ctl, tag, type)
        self.nodes = []          # (layer, classes)
        self.proposed = []       # (attrs, has_proposed_class_in_chain)
        self.svgs = []           # attrs of each svg
        self.steps = {}          # layer -> set of data-step values
        self.hunks = []          # attrs of elements in layer 5 with data-file or data-diff
        self.text = []
        self._in = None

    def layer(self):
        for _, _, layer in reversed(self.stack):
            if layer:
                return layer
        return None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = set((a.get("class") or "").split())
        layer = None
        if tag == "section" and "data-layer" in a:
            layer = a["data-layer"]
            self.layers.append((a["data-layer"], a.get("data-name", "")))
        current = layer or self.layer()
        for attr in ("src", "href"):
            if attr in a and EXTERNAL.match(a[attr] or ""):
                self.external.append((tag, attr, a[attr]))
        if tag == "svg":
            self.svgs.append(a)
        if "num" in classes:
            self.nums.append(a)
        if "data-ctl" in a:
            self.controls.append((a["data-ctl"], tag, a.get("type")))
        if current == "3" and "node" in classes:
            self.nodes.append(classes)
        if "data-step" in a and current:
            self.steps.setdefault(current, set()).add(a["data-step"])
        if current == "5" and ("data-file" in a or "data-diff" in a):
            self.hunks.append((tag, a))
        if a.get("data-status") == "proposed" or "proposed" in classes:
            chain = classes | {c for _, at, _ in self.stack for c in (at.get("class") or "").split()}
            self.proposed.append((a, any(c.startswith("prop") for c in chain)))
        if tag in ("script", "style"):
            self._in = tag
            (self.scripts if tag == "script" else self.styles).append("")
        if tag not in VOID and tag not in SVG_SHAPES:
            self.stack.append((tag, a, layer))

    def handle_startendtag(self, tag, attrs):
        # Void and self-closing tags do not enter the stack.
        saved = list(self.stack)
        self.handle_starttag(tag, attrs)
        self.stack = saved

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._in = None
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self._in == "script":
            self.scripts[-1] += data
        elif self._in == "style":
            self.styles[-1] += data
        else:
            self.text.append(data)


def check(html: str) -> list[str]:
    p = Page()
    p.feed(html)
    out = []
    script = "\n".join(p.scripts)
    style = "\n".join(p.styles)

    for tag, attr, value in p.external:
        out.append(f"self-contained: <{tag} {attr}=\"{value}\"> loads from the network")
    if re.search(r"@import|url\(\s*['\"]?(?:https?:)?//", style, re.I):
        out.append("self-contained: the CSS loads from the network")
    if re.search(r"\bimport\s*\(|\bimport\s+.+\s+from\s+['\"]|\bfetch\s*\(|XMLHttpRequest|new WebSocket", script):
        out.append("self-contained: the script fetches or imports from outside the file")

    names = [name for _, name in p.layers]
    numbers = [n for n, _ in p.layers]
    if numbers != ["1", "2", "3", "4", "5"] or names != LAYERS:
        out.append(f"layers: need sections data-layer 1 to 5 in order, named {', '.join(LAYERS)}; found {list(zip(numbers, names))}")

    raf = len(re.findall(r"requestAnimationFrame\s*\(", script))
    if raf != 1:
        out.append(f"clock: need exactly one requestAnimationFrame call site, found {raf}")
    if re.search(r"setInterval\s*\(|setTimeout\s*\(", script):
        out.append("clock: setInterval or setTimeout found; one clock must drive the page")
    if not re.search(r"function\s+draw\s*\(\s*t\s*\)|const\s+draw\s*=", script):
        out.append("clock: no draw(t) function found")

    found = {name for name, _, _ in p.controls}
    for missing in sorted(CONTROLS - found):
        out.append(f"controls: missing data-ctl=\"{missing}\"")
    for name, tag, kind in p.controls:
        if name == "scrub" and not (tag == "input" and kind == "range"):
            out.append("controls: data-ctl=\"scrub\" must be an input of type range")

    if "prefers-reduced-motion" not in html:
        out.append("reduced-motion: no prefers-reduced-motion rule or check")

    if not p.nums:
        out.append("number-tags: no element with class=\"num\"; tag each number on the page")
    for a in p.nums:
        if a.get("data-kind") not in KINDS:
            out.append(f"number-tags: data-kind must be one of {sorted(KINDS)}, found {a.get('data-kind')!r}")
        if not (a.get("data-source") or "").strip():
            out.append(f"number-tags: a {a.get('data-kind')} number has no data-source")

    if not re.search(r"not measured", " ".join(p.text), re.I):
        out.append("not-measured: add a visible line that starts with 'Not measured'")

    if not p.nodes:
        out.append("actors: layer 3 has no element with class=\"node\"")
    seen = set()
    for classes in p.nodes:
        actor = classes & ACTORS
        if len(actor) != 1:
            out.append(f"actors: a node needs exactly one of {sorted(ACTORS)} as a class, found {sorted(actor)}")
        seen |= actor
    if p.nodes and len(seen) < 2:
        out.append("actors: layer 3 should show at least two kinds of actor")

    for a, ok in p.proposed:
        if not ok:
            out.append("proposed-dashed: an element marked proposed needs a class that starts with 'prop'")
    if p.proposed and "dashed" not in style:
        out.append("proposed-dashed: no dashed style in the CSS for proposed work")

    for a in p.svgs:
        if a.get("role") != "img" or not (a.get("aria-label") or "").strip():
            out.append("svg-label: every svg needs role=\"img\" and a full-sentence aria-label")
            break

    story = p.steps.get("1", set())
    if not story:
        out.append("diff-steps: layer 1 has no data-step items")
    covered = set()
    for tag, a in p.hunks:
        step = a.get("data-step")
        if a.get("data-diff") == "none":
            covered.add(step)
            continue
        for key in ("data-step", "data-file", "data-lines", "data-commit"):
            if not a.get(key):
                out.append(f"diff-steps: a code snippet needs {key}")
        if a.get("data-status") not in STATUSES:
            out.append(f"diff-steps: data-status must be one of {sorted(STATUSES)}, found {a.get('data-status')!r}")
        covered.add(step)
    for step in sorted(story - covered):
        out.append(f"diff-steps: story step {step} has no snippet in layer 5 and no data-diff=\"none\"")
    return out


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    try:
        html = Path(argv[1]).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"cannot read {argv[1]}: {error}")
        return 2
    findings = check(html)
    for line in findings:
        print(line)
    if findings:
        return 1
    print("ok: shape checks passed; truth of the content and the look of the page were not checked")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
