#!/usr/bin/env python3
"""Render cumulative observed and modeled cost as offline HTML."""

import argparse
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from html import escape
from pathlib import Path
from urllib.parse import urlsplit


PALETTE = ("#1d6ed7", "#087253")
DASHES = ("6 4", "3 4")
INK = "#354052"


def object_at(value, path):
    if not isinstance(value, dict):
        raise ValueError(f"{path} must be an object")
    return value


def array_at(value, path, minimum=1):
    if not isinstance(value, list) or len(value) < minimum:
        raise ValueError(f"{path} must be an array with at least {minimum} items")
    return value


def text_at(value, path):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path} must be nonempty text")
    return value.strip()


def number_at(value, path):
    # Bound precision so additions and comparisons are exact in Decimal's
    # default context for ordinary report totals.
    if not isinstance(value, (str, int, Decimal)) or isinstance(value, bool):
        raise ValueError(f"{path} must be a nonnegative decimal")
    try:
        number = Decimal(value)
    except InvalidOperation:
        raise ValueError(f"{path} must be a nonnegative decimal") from None
    if (not number.is_finite() or not 0 <= number <= 10**12
            or number.as_tuple().exponent < -14):
        raise ValueError(f"{path} must be between zero and 10^12 with up to 14 decimal places")
    return number


def fields(row, keys, path, read):
    return {key: read(row.get(key), f"{path}.{key}") for key in keys}


def url_at(value):
    url = text_at(value, "source URL")
    parsed = urlsplit(url)
    if (any(char.isspace() or ord(char) < 32 or char == "\\" for char in url)
            or url.startswith(("/", "//")) or parsed.username or parsed.password
            or (parsed.scheme and (parsed.scheme != "https" or not parsed.hostname))):
        raise ValueError("source URL must be HTTPS or a relative path")
    return url


def notes_at(rows, depth=1):
    if depth > 8:
        raise ValueError("notes can use up to eight levels")
    notes = []
    for row in array_at(rows, "notes"):
        obj = object_at(row, "note")
        text = text_at(obj.get("text"), "note.text")
        if len(text.split()) > 7:
            raise ValueError("each nested note must use seven words or fewer")
        children = notes_at(obj["children"], depth + 1) if obj.get("children") != [] and "children" in obj else []
        notes.append((text, children))
    return notes


def parse_scenarios(raw):
    rows = array_at(raw, "scenarios")
    if len(rows) > 2:
        raise ValueError("show one or two scenarios")
    scenarios = {}
    for row in rows:
        row = object_at(row, "scenario")
        scenario = fields(row, ("id", "label", "catalyst", "assumption"), "scenario", text_at)
        key = scenario["id"]
        if not re.fullmatch(r"[a-z][a-z0-9_-]*", key) or key in scenarios:
            raise ValueError("scenario ID must be unique and use lowercase ASCII")
        start = number_at(row.get("start"), "scenario.start")
        parent = row.get("parent")
        if parent is not None and (not isinstance(parent, str) or parent not in scenarios
                                   or start <= scenarios[parent]["start"]):
            raise ValueError("scenario parent must appear earlier and have an earlier catalyst")
        scenarios[key] = dict(scenario, start=start, parent=parent)
    return scenarios


def parse_points(raw, scenarios):
    points = []
    for row in array_at(raw, "points", minimum=2):
        row = object_at(row, "point")
        point = fields(row, ("time", "observed"), "point", number_at)
        modeled = object_at(row.get("modeled"), "point.modeled")
        if modeled.keys() != scenarios.keys():
            raise ValueError("every point must include exactly the declared scenarios")
        point["modeled"] = fields(modeled, scenarios, "point.modeled", number_at)
        if points and (point["time"] <= points[-1]["time"] or point["observed"] < points[-1]["observed"]
                       or any(point["modeled"][key] < points[-1]["modeled"][key] for key in scenarios)):
            raise ValueError("point times must increase and cumulative cost must never decrease")
        points.append(point)
    first = points[0]
    if first["time"] or first["observed"] or any(first["modeled"].values()):
        raise ValueError("all series must start with zero spend at elapsed time zero")
    times = {point["time"] for point in points}
    for key, scenario in scenarios.items():
        start, parent = scenario["start"], scenario["parent"]
        if start not in times or start == points[-1]["time"]:
            raise ValueError(f"scenario {key} needs a catalyst at a point before the horizon")
        for point in points:
            if point["time"] > start:
                break
            reference = point["modeled"][parent] if parent else point["observed"]
            if reference != point["modeled"][key]:
                raise ValueError(f"scenario {key} must match its baseline through the catalyst")
    return points


def parse_bars(raw, last):
    bars = object_at(raw, "bars")
    key = text_at(bars.get("scenario"), "bars.scenario")
    if key not in last["modeled"]:
        raise ValueError("bars.scenario must name a chart scenario")
    categories = []
    labels = set()
    for row in array_at(bars.get("categories"), "bars.categories"):
        row = object_at(row, "bar category")
        label = text_at(row.get("label"), "bar category label")
        if label in labels:
            raise ValueError("bar categories must have unique labels")
        labels.add(label)
        categories.append(dict(fields(row, ("before", "after"), "bar category", number_at), label=label))
    if (sum(item["before"] for item in categories) != last["observed"]
            or sum(item["after"] for item in categories) != last["modeled"][key]):
        raise ValueError("cost category sums must equal the observed and modeled line endpoints")
    return key, categories


def validate(raw):
    data = object_at(raw, "input")
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        raise ValueError("schema_version must be 1")
    head = fields(data, ("title", "scope", "time_unit"), "input", text_at)
    if head["time_unit"] not in ("minutes", "hours", "days"):
        raise ValueError("time_unit must be minutes, hours, or days")
    scenarios = parse_scenarios(data.get("scenarios"))
    points = parse_points(data.get("points"), scenarios)
    key, categories = parse_bars(data.get("bars"), points[-1])
    sources = []
    for row in array_at(data.get("sources"), "sources"):
        row = object_at(row, "source")
        sources.append((text_at(row.get("label"), "source label"), url_at(row.get("url"))))
    return dict(head, points=points, scenarios=scenarios, bar_key=key, categories=categories,
                notes=notes_at(data.get("notes")), sources=sources)


def money(value):
    amount = format(abs(value), ",f")
    head, _, part = amount.partition(".")
    return ("−" if value < 0 else "") + "$" + head + "." + part.rstrip("0").ljust(2, "0")


def display_money(value):
    if not value or abs(value) >= 1:
        places = 2
    else:
        places = max(4, 2 - abs(value).adjusted())
    return money(round(value, places))


def money_label(value):
    return f'<span title="{money(value)}">{display_money(value)}</span>'


def elapsed(value):
    label = format(value, "f")
    return label.rstrip("0").rstrip(".") if "." in label else label


def catalyst_clock(value, unit):
    if unit == "hours" and 0 < value < 1:
        value, unit = value * 60, "minutes"
    if unit == "minutes" and 0 < value < 1:
        value, unit = value * 60, "seconds"
    shown = round(value, max(1, -value.adjusted()))
    precision = "about " if shown != value else ""
    label = unit[:-1] if shown == 1 else unit
    return f"{precision}{elapsed(shown)} {label}"


def axis_large(value):
    for scale, suffix in ((10**12, "T"), (10**9, "B"), (10**6, "M"), (10**3, "k")):
        if value >= scale:
            return elapsed(round(value / scale, 2)) + suffix
    return elapsed(value)


def axis_cost(value):
    if value >= 10**4:
        return "$" + axis_large(value)
    if 0 < value < Decimal(".0001"):
        return f"${value.normalize():.1E}".replace("E", "e")
    return money(value)


def scale_ticks(maximum):
    suggested = maximum / 4
    power = Decimal(1).scaleb(suggested.adjusted())
    for multiplier in (Decimal(1), Decimal(2), Decimal("2.5"), Decimal(5), Decimal(10)):
        step = power * multiplier
        if suggested <= step:
            return [step * tick for tick in range(5)]


def step_path(coords):
    first, *rest = coords
    return f"M{first[0]:.2f} {first[1]:.2f}" + "".join(f" H{x:.2f} V{y:.2f}" for x, y in rest)


def render_timeline(data):
    points, scenarios = data["points"], data["scenarios"]
    width, height = 430, 284
    left, right, top, bottom = 82, 398, 48, 221
    end = points[-1]["time"]
    max_cost = max(points[-1]["observed"], *points[-1]["modeled"].values())
    ticks = scale_ticks(max_cost or Decimal(1))
    x = lambda value: left + float(value / end) * (right - left)
    y = lambda value: bottom - float(value / ticks[-1]) * (bottom - top)
    horizontal = []
    for tick in ticks:
        pos = y(tick)
        horizontal.append(f'<path d="M{left} {pos:.2f} H{right}" /><text x="{left - 10}" y="{pos + 4:.2f}" text-anchor="end">{axis_cost(tick)}</text>')
    vertical = []
    precision = max(2, 1 - end.adjusted())
    for i in range(4):
        tick = end * i / 3
        pos = x(tick)
        tick_label = axis_large(tick) if end >= 10**4 else elapsed(round(tick, precision))
        vertical.append(f'<text x="{pos:.2f}" y="{bottom + 23}" text-anchor="middle">{tick_label}</text>')
    unit = data["time_unit"]
    observed = step_path([(x(point["time"]), y(point["observed"])) for point in points])
    marks, forecasts = [], []
    for index, (key, scenario) in enumerate(scenarios.items()):
        start = scenario["start"]
        pos = x(start)
        color, dash = PALETTE[index], DASHES[index]
        line = step_path([(x(point["time"]), y(point["modeled"][key])) for point in points if point["time"] >= start])
        letter = "AB"[index]
        marker_x = pos + (-9 if index == 0 else 9)
        marks.append(f'<path d="M{pos:.2f} {top} V{bottom}" stroke="{color}" stroke-dasharray="2 5" stroke-opacity=".55" />'
                     f'<text x="{marker_x:.2f}" y="{top - 10}" text-anchor="middle" fill="{color}" font-weight="700">{letter}</text>')
        forecasts.append(f'<path d="{line}" fill="none" stroke="{color}" stroke-width="2.7" stroke-dasharray="{dash}" />')
    label = f'Cumulative cost in USD over elapsed {unit}. The observed series is solid. Modeled scenarios use dashed lines.'
    return (
        f'<svg class="runway-plot" viewBox="0 0 {width} {height}" fill="#181e28" role="img" aria-label="{label}">'
        f'<text class="axis-title" x="10" y="21" font-weight="650">Cumulative cost (USD)</text>'
        f'<g class="runway-grid">{"".join(horizontal)}</g>{"".join(vertical)}'
        f'<path d="M{left} {top} V{bottom} H{right}" fill="none" stroke="#6b7585" />'
        f'<text class="axis-title" x="{(left + right) / 2}" y="{height - 10}" text-anchor="middle" font-weight="650">Elapsed time ({unit})</text>'
        f'{"".join(marks)}<path d="{observed}" fill="none" stroke="{INK}" stroke-width="2.5" />{"".join(forecasts)}</svg>'
    )


def render_legend(data):
    last = data["points"][-1]
    items = [f'<li><i class="runway-swatch" aria-hidden="true" style="--series:{INK}"></i>'
             f'<div><strong>Observed spend</strong> {money_label(last["observed"])}</div></li>']
    for index, (key, scenario) in enumerate(data["scenarios"].items()):
        label, catalyst = map(escape, (scenario["label"], scenario["catalyst"]))
        start = catalyst_clock(scenario["start"], data["time_unit"])
        value = money_label(last["modeled"][key])
        items.append(f'<li><i class="runway-swatch modeled" aria-hidden="true" style="--series:{PALETTE[index]}"></i>'
                     f'<div><strong>{"AB"[index]}. {label} · Modeled</strong> {value}'
                     f'<small>{catalyst} at {start}</small></div></li>')
    return '<ul class="runway-legend" aria-label="Line legend">' + "".join(items) + "</ul>"


def render_assumptions(scenarios):
    items = []
    for index, scenario in enumerate(scenarios.values()):
        parent = scenario["parent"]
        origin = scenarios[parent]["label"] if parent else "observed spend"
        items.append(f'<li><strong>{"AB"[index]}. {escape(scenario["label"])}</strong>'
                     f'<p>Starts from {escape(origin)}. {escape(scenario["assumption"])}</p></li>')
    return '<details><summary>Scenario assumptions</summary><ul>' + "".join(items) + "</ul></details>"


def render_bars(data):
    categories, key = data["categories"], data["bar_key"]
    maximum = max(max(item["before"], item["after"]) for item in categories) or 1
    baseline = sum(item["before"] for item in categories)
    modeled = sum(item["after"] for item in categories)
    difference = baseline - modeled
    label = escape(data["scenarios"][key]["label"])
    color = PALETTE[list(data["scenarios"]).index(key)]
    digits = max(len(display_money(item[side])) for item in categories for side in ("before", "after"))
    rows = []
    for item in categories:
        before, after = item["before"], item["after"]
        before_width, after_width = 100 * before / maximum, 100 * after / maximum
        rows.append(f'<li><strong>{escape(item["label"])}</strong><span class="runway-delta">Change {money_label(after - before)}</span>'
                    f'<div class="runway-bar-row"><span>Before</span><i aria-hidden="true" style="--width:{before_width:.5f}%"></i><b>{money_label(before)}</b></div>'
                    f'<div class="runway-bar-row after"><span>After</span><i aria-hidden="true" style="--width:{after_width:.5f}%;--series:{color}"></i><b>{money_label(after)}</b></div></li>')
    change = f"{money_label(difference)} less" if difference >= 0 else f"{money_label(-difference)} more"
    return (f'<h3>Cost by category</h3><p>{label} models {change} over the same window.</p>'
            '<p class="runway-bar-key"><span>Before observed</span><span>After modeled</span></p>'
            f'<ul class="runway-bars" style="--digits:{digits + 1}">{"".join(rows)}</ul>')


def render_notes(rows):
    return "<ul>" + "".join(f'<li>{escape(label)}{render_notes(children) if children else ""}</li>'
                             for label, children in rows) + "</ul>"


def render_data(data):
    labels = "".join(f'<th scope="col">{escape(scenario["label"])} (modeled)</th>'
                     for scenario in data["scenarios"].values())
    rows = []
    for point in data["points"]:
        cols = "".join(f"<td>{money(point['modeled'][key])}</td>" for key in data["scenarios"])
        rows.append(f'<tr><th scope="row">{elapsed(point["time"])}</th><td>{money(point["observed"])}</td>{cols}</tr>')
    bars = [
        f'<tr><th scope="row">{escape(item["label"])}</th><td>{money(item["before"])}</td>'
        f'<td>{money(item["after"])}</td><td>{money(item["after"] - item["before"])}</td></tr>'
        for item in data["categories"]
    ]
    return ('<details><summary>Show exact data</summary><div class="runway-tables" tabindex="0" aria-label="Scrollable data table">'
            '<table><caption>Cumulative charges in USD</caption><thead>'
            f'<tr><th scope="col">Elapsed {data["time_unit"]}</th><th scope="col">Observed</th>{labels}</tr>'
            f'</thead><tbody>{"".join(rows)}</tbody></table>'
            '<table><caption>Cost categories in USD</caption><thead><tr><th scope="col">Category</th>'
            '<th scope="col">Before observed</th><th scope="col">After modeled</th><th scope="col">Change</th></tr>'
            f'</thead><tbody>{"".join(bars)}</tbody></table></div></details>')


STYLE = """
 .cost-runway{--rule:#d7dde5;background:#f9f9f9;color:#181e28;border:1px solid var(--rule);border-radius:12px;padding:clamp(12px,3%,24px);font:15px/1.45 system-ui,sans-serif;min-width:0;text-align:left}
 .cost-runway h2,.cost-runway h3{color:inherit;margin:0 0 .35rem;line-height:1.2}
 .cost-runway h3{margin-top:1.2rem}
 .cost-runway p{margin:.3rem 0 .65rem}.cost-runway figure{margin:.4rem 0 0}
 .cost-runway svg.runway-plot{display:block;width:100%;height:auto;max-height:none;min-height:0;overflow:visible}
 .cost-runway .runway-plot text{font-size:16px;font-family:system-ui,sans-serif}
 .cost-runway .runway-plot .axis-title{font-size:17px}
 .cost-runway .runway-grid path{stroke:var(--rule);fill:none}
 .cost-runway .runway-legend,.cost-runway .runway-bars{list-style:none;padding:0;margin:.3rem 0 0}
 .cost-runway .runway-legend li{display:grid;grid-template-columns:23px minmax(0,1fr);gap:8px;align-items:start;margin:.45rem 0}
 .cost-runway .runway-swatch{display:inline-block;border-top:3px solid var(--series);margin-top:.65em}
 .cost-runway .runway-swatch.modeled{border-top-style:dashed}
 .cost-runway .runway-legend span{font-variant-numeric:tabular-nums;white-space:nowrap;margin-left:.35em}
 .cost-runway .runway-legend small{display:block;color:#455065;line-height:1.4}
 .cost-runway .runway-bar-key{display:flex;gap:.8rem;flex-wrap:wrap;font-size:.875em}
 .cost-runway .runway-bars li{border-top:1px solid var(--rule);padding:.55rem 0;list-style:none}
 .cost-runway .runway-delta{display:block;color:#455065;font-size:.875em}
 .cost-runway .runway-bar-row{display:grid;grid-template-columns:3em minmax(0,1fr) calc(var(--digits)*1ch);align-items:center;gap:.4em;font-size:.88em}
 .cost-runway .runway-bar-row i{height:.56em;width:var(--width);background:#5b6574;border-radius:2px}
 .cost-runway .runway-bar-row.after i{background:repeating-linear-gradient(130deg,var(--series) 0px,var(--series) 3px,#fff 3px,#fff 5px)}
 .cost-runway .runway-bar-row b{font-variant-numeric:tabular-nums}
 .cost-runway details{margin-top:.8rem}.cost-runway summary{font-weight:650;cursor:pointer}
 .cost-runway .runway-tables{overflow:auto;max-height:21rem}.cost-runway table{width:100%;border-collapse:collapse;font-size:.88em}
 .cost-runway td,.cost-runway th{padding:.3rem;text-align:right;white-space:nowrap;border-bottom:1px solid var(--rule)}
 .cost-runway a{color:#125ca8;overflow-wrap:anywhere}.cost-runway a:focus-visible,.cost-runway summary:focus-visible{outline:2px solid #1d6ed7}
 .cost-runway .runway-reading ul,.cost-runway .runway-sources{padding-left:1.3rem}
"""


def render(data, fragment=False):
    title = escape(data["title"])
    links = "".join(f'<li><a href="{escape(url, quote=True)}">{escape(label)}</a></li>' for label, url in data["sources"])
    panel = (f'<style>{STYLE}</style><section class="cost-runway" aria-label="{title}">'
             f'<h2>{title}</h2><p>{escape(data["scope"])}</p>'
             f'<figure>{render_timeline(data)}<figcaption>{render_legend(data)}</figcaption></figure>'
             f'{render_bars(data)}<div class="runway-reading"><h3>How to read this</h3>{render_notes(data["notes"])}</div>'
             f'{render_assumptions(data["scenarios"])}{render_data(data)}'
             f'<details><summary>Sources</summary><ul class="runway-sources">{links}</ul></details></section>\n')
    if fragment:
        return panel
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" '
            f'content="width=device-width, initial-scale=1"><title>{title}</title></head>'
            f'<body><main style="max-width:860px;margin:1rem auto">{panel}</main></body></html>\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--fragment", action="store_true", help="write a section to embed in an existing report")
    args = parser.parse_args()
    try:
        raw = json.loads(args.input.read_text(encoding="utf-8"), parse_float=Decimal)
        output = render(validate(raw), args.fragment)
    except (ValueError, ArithmeticError, RecursionError, OSError) as error:
        print(f"Cost runway input error: {error}", file=sys.stderr)
        return 2
    try:
        args.output.write_text(output, encoding="utf-8")
    except OSError as error:
        print(f"Cost runway output error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
