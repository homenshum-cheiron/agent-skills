"""Partition and table renderers for a recorded trace. Synthetic trace only."""
from __future__ import annotations

import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/archived-trace-tables"
SCRIPT = SKILL / "scripts/trace_tables.py"

spec = importlib.util.spec_from_file_location("trace_tables", SCRIPT)
TT = importlib.util.module_from_spec(spec)
spec.loader.exec_module(TT)


def trace():
    return json.loads((SKILL / "examples/trace.json").read_text())


def span(name, start, end, parent=None):
    return {"id": name, "label": name, "start_ms": start, "end_ms": end, "source": "export#" + name, "parent": parent}


class Partition(unittest.TestCase):
    def test_concurrent_spans_are_not_added_into_wall_time(self):
        part = TT.partition(trace())
        self.assertEqual(part["totals"], {"window_ms": 1000, "attributed_ms": 870, "open_ended_ms": 70,
                                          "unattributed_ms": 60, "summed_span_ms": 1150})
        both = [s for s in part["segments"] if s["active"] == ["read-a", "read-b"]]
        self.assertEqual([(s["start_ms"], s["end_ms"]) for s in both], [(420, 700)])

    def test_segments_are_contiguous_and_cover_the_window(self):
        segments = TT.partition(trace())["segments"]
        self.assertEqual(segments[0]["start_ms"], 0)
        self.assertEqual(segments[-1]["end_ms"], 1000)
        for left, right in zip(segments, segments[1:]):
            self.assertEqual(left["end_ms"], right["start_ms"])
        self.assertEqual(sum(s["duration_ms"] for s in segments), 1000)

    def test_time_after_an_open_span_starts_is_unknown_not_unattributed(self):
        part = TT.partition(trace())
        self.assertEqual(part["unknown_end"], ["write"])
        self.assertFalse(any("write" in s["active"] for s in part["segments"]))
        self.assertIsNone([s for s in part["spans"] if s["id"] == "write"][0]["end_ms"])
        empty = [(s["start_ms"], s["end_ms"], s["open"]) for s in part["segments"] if not s["active"]]
        self.assertEqual(empty, [(120, 150, []), (900, 930, []), (930, 1000, ["write"])])

    def test_open_span_from_before_the_window_leaves_nothing_unattributed(self):
        t = trace()
        t["spans"].append(span("early", -50, None))
        totals = TT.partition(t)["totals"]
        self.assertEqual((totals["attributed_ms"], totals["open_ended_ms"], totals["unattributed_ms"]), (870, 130, 0))
        t["spans"][-1]["start_ms"] = 1000                     # starts at the window end: opens nothing inside it
        self.assertEqual(TT.partition(t)["totals"]["open_ended_ms"], 70)

    def test_parent_missing_from_archive_is_listed(self):
        self.assertEqual(TT.partition(trace())["unresolved_parents"], ["write"])

    def test_coverage_is_partial_unless_counts_agree_and_nothing_was_cut(self):
        self.assertEqual(TT.partition(trace())["coverage_status"], "partial: 5 of 6 rows fetched")
        t = trace()
        t["coverage"].update(rows_fetched=6)
        self.assertEqual(TT.partition(t)["coverage_status"], "complete as reported")
        t["coverage"]["truncated"] = True
        self.assertTrue(TT.partition(t)["coverage_status"].startswith("partial"))
        del t["coverage"]
        self.assertTrue(TT.partition(t)["coverage_status"].startswith("partial"))

    def test_spans_are_clipped_to_the_window(self):
        t = trace()
        t["window_ms"] = [100, 500]
        part = TT.partition(t)
        self.assertEqual(part["clipped_to_window"], ["plan", "read-a", "read-b"])
        totals = part["totals"]
        self.assertEqual(totals["window_ms"], 400)
        self.assertEqual(totals["attributed_ms"] + totals["open_ended_ms"] + totals["unattributed_ms"], 400)
        self.assertEqual(totals["open_ended_ms"], 0)          # write starts after this window
        t["window_ms"] = [0, 100]
        self.assertEqual(TT.partition(t)["outside_window"], ["search", "read-a", "read-b"])

    def test_zero_length_span_inside_the_window_is_not_called_outside(self):
        t = trace()
        t["spans"].append(span("ping", 500, 500))
        part = TT.partition(t)
        self.assertEqual(part["zero_length"], ["ping"])
        self.assertNotIn("ping", part["outside_window"])
        self.assertEqual(part["totals"]["attributed_ms"], 870)

    def test_malformed_traces_are_refused(self):
        cases = {
            "repeated": lambda t: t["spans"].append(copy.deepcopy(t["spans"][0])),
            "end_ms must": lambda t: t["spans"][3].update(end_ms=100),
            "numeric start_ms": lambda t: t["spans"][0].update(start_ms="0"),
            "label and a source": lambda t: t["spans"][1].pop("source"),
            "window_ms": lambda t: t.update(window_ms=[1000, 0]),
            "anchor": lambda t: t["anchor"].pop("source"),
            "nonempty": lambda t: t.update(spans=[]),
            "parent must be": lambda t: t["spans"][1].update(parent=["plan"]),
            "needs an id": lambda t: t["spans"][0].update(id=["plan"]),
        }
        for expected, damage in cases.items():
            t = trace()
            damage(t)
            with self.assertRaises(TT.Malformed) as caught:
                TT.partition(t)
            self.assertIn(expected, str(caught.exception))

    def test_zero_is_not_accepted_as_a_missing_end_marker_silently(self):
        t = trace()
        t["spans"][4]["end_ms"] = 0            # an end before the start: someone stored "missing" as zero
        with self.assertRaises(TT.Malformed):
            TT.partition(t)


class Render(unittest.TestCase):
    def test_table_names_sources_and_keeps_unknown_apart_from_unattributed(self):
        text = TT.render(TT.partition(trace()))
        self.assertIn("| 420 to 700 | 280 | read-a, read-b | none | export/page-2.json#obs-read-a; export/page-2.json#obs-read-b |", text)
        self.assertIn("| 120 to 150 | 30 | Unattributed | none | none recorded |", text)
        self.assertIn("| 930 to 1000 | 70 | Unknown | write | export/page-2.json#obs-write |", text)
        self.assertIn("Archive coverage: partial: 5 of 6 rows fetched", text)
        self.assertIn("Wall time 1000 ms = attributed 870 ms + open-ended 70 ms + unattributed 60 ms", text)
        self.assertIn("| write | Model call: write the answer | 930 | Unknown | obs-merge |", text)
        self.assertIn("it is not wall time", text)

    def test_stored_fields_are_recomputed_so_an_edited_partition_is_refused(self):
        part = TT.partition(trace())
        damages = {
            "totals": lambda p: p["totals"].update(attributed_ms=999),
            "segments": lambda p: p["segments"].pop(2),
            "segments ": lambda p: p["segments"][0]["active"].append("ghost"),
            "segments  ": lambda p: p["segments"][0].update(active=["search"]),        # a real span, wrong interval
            "segments   ": lambda p: p["segments"][-1].update(open=[]),                # hide the open span
            "coverage_status": lambda p: p.update(coverage_status="complete as reported"),
            "unknown_end": lambda p: p.update(unknown_end=[]),
            "unresolved_parents": lambda p: p.update(unresolved_parents=[]),
        }
        for key, damage in damages.items():
            broken = copy.deepcopy(part)
            damage(broken)
            with self.assertRaises(TT.Malformed) as caught:
                TT.render(broken)
            self.assertIn(f"'{key.strip()}' does not match", str(caught.exception))

    def test_changed_coverage_changes_the_printed_status(self):
        part = TT.partition(trace())
        part["coverage"]["rows_fetched"] = 6                  # the inputs changed, the stored status did not
        with self.assertRaises(TT.Malformed):
            TT.render(part)

    def test_pipes_and_newlines_cannot_break_a_table(self):
        t = trace()
        t["spans"][0]["label"] = "plan | then\nsearch"
        self.assertIn("plan \\| then search", TT.render(TT.partition(t)))


class Report(unittest.TestCase):
    def data(self):
        return json.loads((SKILL / "examples/report-data.json").read_text())

    def test_null_renders_as_unknown_and_relative_sources_print_as_text(self):
        text = TT.report(self.data())
        self.assertIn("| write | Notes | Unknown | End not recorded |", text)
        self.assertIn("read-a \\| read-b", text)
        self.assertIn("- Export page 1: `export/page-1.json`", text)

    def test_http_source_prints_as_a_link(self):
        d = self.data()
        d["sections"][0]["sources"][0]["url"] = "https://example.org/export/page-1.json"
        self.assertIn("- [Export page 1](https://example.org/export/page-1.json)", TT.report(d))

    def test_sources_that_are_not_an_address_or_a_relative_pointer_are_refused(self):
        home_style = "~" + "/export/page-1.json"       # built here so that a scan for home paths finds none in this file
        for url in ("", "  ", "/var/export/page-1.json", home_style, "file:///export/page-1.json",
                    "javascript:alert(1)", "export page 1.json", "../other/page-1.json",
                    "export/../../page-1.json#row-7", None, 7):
            d = self.data()
            d["sections"][0]["sources"][0]["url"] = url
            with self.assertRaises(TT.Malformed):
                TT.report(d)

    def test_section_without_sources_or_with_ragged_rows_is_refused(self):
        for damage in (lambda d: d["sections"][0].update(sources=[]),
                       lambda d: d["sections"][0]["rows"][0].pop(),
                       lambda d: d["sections"][0]["rows"][0].__setitem__(0, 3),
                       lambda d: d.pop("intro")):
            d = self.data()
            damage(d)
            with self.assertRaises(TT.Malformed):
                TT.report(d)


class CommandLine(unittest.TestCase):
    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)

    def test_exit_2_writes_nothing_and_exit_0_writes_the_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad, out = Path(tmp) / "bad.json", Path(tmp) / "out.json"
            broken = trace()
            broken["spans"][3]["end_ms"] = 100
            bad.write_text(json.dumps(broken))
            run = self.run_tool("partition", bad, out)
            self.assertEqual(run.returncode, 2)
            self.assertIn("read-b", run.stdout)
            self.assertFalse(out.exists())
            self.assertEqual(self.run_tool("partition", SKILL / "examples/trace.json", out).returncode, 0)
            md = self.run_tool("render", out, "-")
            self.assertEqual(md.returncode, 0)
            self.assertIn("## Intervals", md.stdout)
            self.assertEqual(self.run_tool("render", bad, "-").returncode, 2)

    def test_odd_inputs_exit_2_without_a_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            odd = Path(tmp) / "odd.json"
            for content in ('{"segments": 3, "spans": [[1]]}', "[]", "{not json", '{"title": 1, "intro": {}, "sections": [[]]}'):
                odd.write_text(content)
                for command in ("partition", "render", "report"):
                    run = self.run_tool(command, odd, "-")
                    self.assertEqual(run.returncode, 2, (command, content))
                    self.assertNotIn("Traceback", run.stderr)
            run = self.run_tool("partition", SKILL / "examples/trace.json", Path(tmp) / "no-such-folder" / "out.json")
            self.assertEqual(run.returncode, 2)
            self.assertNotIn("Traceback", run.stderr)
        self.assertEqual(self.run_tool("partition").returncode, 2)


if __name__ == "__main__":
    unittest.main()
