"""Bounded Python-only author controls. No receipts are issued."""
from dataclasses import replace
import hashlib
import json
import unittest
from unittest.mock import patch

import calls
import resolution_capture as rc


def pack(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":")).encode() + b"\n"


def fixture():
    return dict(batch="B4", start="sample", context=dict(
        admission="A", admission_map="M", build="B", program="P", export="b",
        scope="serial-root", schedule="no-external-interruption",
        descriptors=dict(canonical="K", hash="H", profile="a2-pair")),
        pool={"n": 5, "unused": 7}, admissions={"h": "unused"}, offered=["h"],
        grant={"W": 20, "C": 10}, declarations={}, selection=["d", "s", 1],
        program=dict(entry="d", definitions=dict(
            z=dict(parameters=["p"], root="w", sites=dict(w=["literal", "n"])),
            d=dict(parameters=["p"], root="s", sites=dict(
                s=["let", "i", "b"], b=["call", "f", ["a", "l"]],
                l=["literal", "n"], a=["local", "d.s"], i=["literal", "n"])),
            f=dict(parameters=["q", "r"], root="x", sites=dict(x=["local", "f.r"])))))


EXPECTED = [0, [
    [1, "d", ["p"], 4, [[4, "i", ["literal", "n"]], [3, "a", ["local", "let", 4]],
                         [2, "l", ["literal", "n"]], [1, "b", ["call", 1, [1, 2]]],
                         [0, "s", ["let", 0, 3]]]],
    [2, "f", ["q", "r"], 0, [[0, "x", ["local", "param", 1]]]],
    [0, "z", ["p"], 0, [[0, "w", ["literal", "n"]]]],
]]


def run(raw, sink):
    # Isolate the unrelated E1 filesystem read. No test output is a build.
    with patch.object(calls, "edition", return_value="desk-only"):
        return calls.emit_with_capture(raw, "development", sink)


def capture(raw):
    events = []
    run(raw, events.append)
    result, = events
    return result


def written_projection(data):
    """Only for the five-site d witness. Input contains numeric references already."""
    rows = data[1][0][4]
    pos = [r[0] for r in rows]
    result = [None] * 5
    for k, name, form in rows:
        op = form[0]
        if op == "let":
            form = [op, pos[form[1]], pos[form[2]]]
        elif op == "call":
            form = [op, data[1][form[1]][0], [pos[v] for v in form[2]]]
        elif op == "local":
            form = [op, "let", pos[form[2]]]
        result[k] = [name, form]
    return [pos[data[1][0][3]], result]


def same_link(link, wire):
    # Necessary exact-byte predicate only. No claim of validation.
    return link == dict(role="resolution", path="resolution.json", bytes=len(wire),
                        sha256=hashlib.sha256(wire).hexdigest())


class CaptureTests(unittest.TestCase):
    def test_lower_identity_and_order(self):
        start = pack(fixture())
        with patch.object(calls, "lower", wraps=calls.lower) as lower, \
                patch.object(calls, "_resolve", wraps=calls._resolve) as resolve:
            frozen = capture(start)
        self.assertEqual(resolve.call_count, 1)
        self.assertEqual(lower.call_count, 1)
        self.assertIs(lower.call_args.args[0], frozen.definitions)
        self.assertIs(lower.call_args.args[1], frozen.nodes)
        self.assertIs(frozen.start, start)
        self.assertEqual(frozen.resolution, pack(EXPECTED))
        self.assertEqual(frozen.nodes[1].literal, "n")
        self.assertEqual(frozen.nodes[2].binder_site, 5)
        self.assertEqual(frozen.nodes[4].args, (2, 3))

    def test_original_offsets(self):
        d = fixture()
        d["start"] = ":λ"
        d["program"]["definitions"]["z"]["sites"] = {"i": ["literal", "n"]}
        d["program"]["definitions"]["z"]["root"] = "i"
        raw = b" \t" + pack(d)
        result = capture(raw)
        spans = []
        for (fn, sites), row in zip(result.coordinates, json.loads(result.resolution)[1], strict=True):
            self.assertEqual(raw[slice(*fn)], pack(row[1]).strip())
            for span, site in zip(sites, row[4], strict=True):
                self.assertEqual(raw[slice(*span)], pack(site[1]).strip())
                if site[1] == "i":
                    spans.append(span)
        self.assertGreater(spans[0][0], spans[1][0])
        # Quoted UTF-8 key spans in written order, including the leading space and tab.
        z, zi = (414, 417), (458, 461)
        d_key = (480, 483)  # The entry value at [395, 398) also spells "d".
        ds, db, dl, da, di = (524, 527), (544, 547), (571, 574), (591, 594), (611, 614)
        f, fx = (633, 636), (681, 684)
        # Internal definitions d,f,z and d's postorder i,a,l,b,s.
        self.assertEqual(result.coordinates, (
            (d_key, (di, da, dl, db, ds)),
            (f, (fx,)),
            (z, (zi,)),
        ))

    def test_disabled_products(self):
        raw = pack(fixture())
        with patch.object(calls, "edition", return_value="desk-only"), \
                patch.object(rc, "Trace", side_effect=AssertionError("unexpected capture")):
            product = calls.emit(raw, "development")
        events = []
        self.assertEqual(product, run(raw, events.append))
        self.assertEqual(len(events), 1)

    def test_reindexed(self):
        original = capture(pack(fixture()))
        other = json.loads(original.resolution)
        rows = other[1][0][4]
        rows[0], rows[2] = rows[2], rows[0]
        rows[4][2][1] = 2
        rows[3][2][2][1] = 0
        self.assertEqual(written_projection(other), written_projection(EXPECTED))
        self.assertEqual(other[1][1:], EXPECTED[1][1:])
        self.assertEqual(len(pack(other)), len(original.resolution))
        self.assertFalse(same_link(original.resolution_link(), pack(other)))

    def test_link_controls(self):
        result = capture(pack(fixture()))
        link = result.resolution_link()
        wire = result.resolution
        self.assertTrue(same_link(link, wire))
        self.assertFalse(same_link(None, wire))
        self.assertFalse(same_link(dict(link, path="start.json"), wire))
        changed = wire[:-1] + b" "
        self.assertEqual(json.loads(changed), json.loads(wire))
        self.assertFalse(same_link(link, changed))
        self.assertNotEqual(replace(result, resolution=changed).resolution_link(), link)

    def test_missing_or_wrong_input(self):
        with self.assertRaisesRegex(ValueError, "capture sink"):
            run(pack(fixture()), None)
        d = fixture()
        d["subject"] = "offered"
        with self.assertRaisesRegex(ValueError, "E2 members"):
            capture(pack(d))
        d = fixture()
        del d["program"]["definitions"]["z"], d["program"]["definitions"]["f"]
        d["program"]["definitions"]["d"] = dict(parameters=["p"], root="s", sites={"s": ["local", "d.p"]})
        with self.assertRaisesRegex(ValueError, "multi-definition"):
            capture(pack(d))

    def test_no_partial_event(self):
        events = []
        d = fixture()
        d["program"]["definitions"]["d"]["sites"]["i"] = ["local", "d.s"]
        with self.assertRaisesRegex(ValueError, "Subject binder of a local"):
            run(pack(d), events.append)
        d = fixture()
        d["program"]["definitions"]["d"]["sites"]["b"][2].pop()
        del d["program"]["definitions"]["d"]["sites"]["l"]
        with self.assertRaisesRegex(ValueError, "call arity"):
            run(pack(d), events.append)
        with patch.object(calls, "lower", side_effect=ValueError("stop")):
            with self.assertRaisesRegex(ValueError, "stop"):
                run(pack(fixture()), events.append)
        self.assertEqual(events, [])

    def test_producer_gap(self):
        for field, value, reason in (("sites", {"w": ["tuple", []]}, "Read form"),
                                     ("parameters", [], "Read zero arity")):
            d = fixture()
            d["program"]["definitions"]["z"][field] = value
            d["context"]["descriptors"]["profile"] = "b3-pair"
            with self.assertRaisesRegex(ValueError, reason):
                calls.read(d)
            # Edition E2 has both forms, so there the producer has no gap. The capture changes nothing.
            d["context"]["descriptors"]["profile"] = "a2-pair"
            events = []
            with patch.object(calls, "edition", return_value="desk-only"):
                product = calls.emit(pack(d), "development")
            self.assertEqual(run(pack(d), events.append), product)
            self.assertEqual(len(events), 1)

    def test_graph_edges(self):
        for profile in ("a2-pair", "a2-tuple-pair"):
            d = fixture()
            d["context"]["descriptors"]["profile"] = profile
            z = d["program"]["definitions"]["z"]
            z["sites"]["w"] = ["tuple", []]
            graph = calls.capture_graph(pack(d))
            self.assertEqual(json.loads(graph.resolution)[1][2][4], [[0, "w", ["tuple", []]]])
            self.assertEqual(graph.nodes[-1].args, ())
            with self.assertRaisesRegex(ValueError, "Lower tuple"):
                calls.lower(graph.definitions, graph.nodes)
            z["sites"]["w"] = ["literal", "n"]
            z["parameters"] = []
            dead = calls.capture_graph(pack(d))
            self.assertEqual(json.loads(dead.resolution)[1][2],
                             [0, "z", [], 0, [[0, "w", ["literal", "n"]]]])
            self.assertEqual(dead.nodes[-1].args, ())
            with self.assertRaisesRegex(ValueError, "Lower zero arity"):
                calls.lower(dead.definitions, dead.nodes)
            z["sites"]["w"] = ["tuple", ["w"]]
            with self.assertRaisesRegex(ValueError, "Read P2 empty tuple"):
                calls.capture_graph(pack(d))

    def test_called_zero(self):
        d = fixture()
        defs = d["program"]["definitions"]
        defs["z"]["parameters"] = []
        defs["d"]["sites"] = {"s": ["call", "z", []]}
        with self.assertRaisesRegex(ValueError, "Read zero call"):
            calls.capture_graph(pack(d))
        defs["d"]["sites"] = {"s": ["call", "z", ["v"]], "v": ["local", "d.p"]}
        with self.assertRaisesRegex(ValueError, "Name call arity"):
            calls.capture_graph(pack(d))

    def test_detached_sites(self):
        d = fixture()
        defs = d["program"]["definitions"]
        defs["z"]["sites"]["w"] = ["tuple", []]
        written = calls.read(d, p2_graph=True)
        defs["z"]["sites"]["w"][1].append("w")
        defs["d"]["sites"]["b"][2].reverse()
        defs["d"]["sites"]["i"][1] = "changed"
        defs["d"]["sites"]["s"] = ["local", "d.p"]
        with self.assertRaises(TypeError):
            written[0].sites["s"] = ["tuple", []]
        with self.assertRaises(TypeError):
            written[0].sites["b"][2][0] = "l"
        _, nodes, _ = calls.resolve(written)
        self.assertEqual((nodes[1].literal, nodes[4].args, nodes[-1].op), ("n", (2, 3), "tuple"))

    def test_live_read_boundary(self):
        original = calls._read

        def perturb(data, graph, trace):
            result = original(data, graph, trace)
            sites = data["program"]["definitions"]["d"]["sites"]
            sites["b"][2].reverse()
            sites["i"][1] = "changed"
            return result

        with patch.object(calls, "_read", side_effect=perturb):
            frozen = calls.capture_graph(pack(fixture()))
        self.assertEqual(frozen.resolution, pack(EXPECTED))

    def test_source_only(self):
        raw = pack(fixture())
        x = calls.capture_graph(raw)
        y = calls.capture_graph(raw[:-1] + b" ")
        self.assertNotEqual(x.start, y.start)
        self.assertEqual(x.nodes, y.nodes)
        self.assertEqual(x.resolution, y.resolution)
        d = fixture()
        d["pool"]["n"] = 6
        z = calls.capture_graph(pack(d))
        self.assertEqual(z.resolution, x.resolution)
        self.assertNotEqual(z.start, x.start)

    def test_e3_by_hand(self):
        """An analysis with an arm and an else, its binder, a primitive, a filled tuple and a length. The answer is written from the program."""
        d = fixture()
        del d["program"]["definitions"]["z"], d["program"]["definitions"]["f"]
        d.update(declarations=[["a", 2]], builtin_pool=["n"])
        d["context"]["descriptors"]["profile"] = "a3b-pair"
        d["program"]["definitions"] = dict(
            d=dict(parameters=["p"], root="s", sites=dict(
                s=["case_of", "q", "a", [[1, "x"]], "e"], q=["call", "f", ["i"]], i=["local", "d.p"],
                x=["prim", "add", ["l", "m"]], l=["local", "d.s.b0"], m=["literal", "n"], e=["tuple", ["t"]], t=["literal", "n"])),
            f=dict(parameters=["r"], root="w", sites=dict(w=["length", "u"], u=["local", "f.r"])))
        want = [0, [
            [0, "d", ["p"], 7, [[2, "i", ["local", "param", 0]], [1, "q", ["call", 1, [0]]], [4, "l", ["local", "arm", 7, 0]],
                                [5, "m", ["literal", "n"]], [3, "x", ["add", 2, 3]], [7, "t", ["literal", "n"]], [6, "e", ["tuple", [5]]],
                                [0, "s", ["case_of", 1, "a", [[1, 4]], [6]]]]],
            [1, "f", ["r"], 1, [[1, "u", ["local", "param", 0]], [0, "w", ["length", 0]]]]]]
        self.assertEqual(capture(pack(d)).resolution, pack(want))
        self.assertEqual(calls.capture_graph(pack(d)).resolution, pack(want))
        # The sites are frozen to the last level: a later change of the start reaches no arm.
        written = calls.read(d, p2_graph=True)
        d["program"]["definitions"]["d"]["sites"]["s"][3][0][0] = 0
        self.assertEqual(written[0].sites["s"][3], ((1, "x"),))
        # a3a-pair has no analysis, and a program with a ground is only reported. Neither is captured.
        for profile, reason in (("a3a-pair", "capture of a program that its image only reports"), ("a4-pair", "")):
            d["context"]["descriptors"]["profile"] = profile
            with self.assertRaisesRegex((ValueError, KeyError), reason):
                capture(pack(d))

    def test_a_definition_by_rules(self):
        """The record has no form for one, and the gate sends no start with one. So the capture says so, also where the compiler makes an image."""
        d = fixture()
        d.update(declarations=[["a", 2]], builtin_pool=["n"])
        d["context"]["descriptors"]["profile"] = "a3b-pair"
        d["program"]["definitions"] = dict(d=dict(parameters=["p"], root="s", sites=dict(s=["call", "f", ["i"]], i=["local", "d.p"])),
                                           f=dict(parameters=["r"], rules=[dict(patterns=[["var", "x"]], body="w")], sites=dict(w=["local", "f.r0.x"])))
        for ask in (capture, calls.capture_graph, lambda raw: calls.read(json.loads(raw), p2_graph=True)):
            with self.assertRaisesRegex(ValueError, "^capture of a definition by rules$"):
                ask(pack(d))
        with patch.object(calls, "edition", return_value="desk-only"):
            self.assertIn(b"a1_match", calls.emit(pack(d), "production")[0])
        # The same program with a root instead of the one rule is captured.
        f = d["program"]["definitions"]["f"]
        del f["rules"]
        f.update(root="w", sites=dict(w=["local", "f.r"]))
        self.assertEqual(len(json.loads(capture(pack(d)).resolution)[1]), 2)

    def test_the_capture_changes_nothing_in_e3(self):
        """On each frozen start of E3 with more than one definition: the image's text is the same with the capture, byte for byte."""
        from pathlib import Path
        folder, seen = Path(calls.__file__).resolve().parents[1] / "frozen/A1/addenda", 0
        if not any((folder / suite).exists() for suite in ("E3-A3A", "E3-A3B")):
            self.skipTest("NOT RUN: there is no frozen table of E3 in this tree")
        for suite in ("E3-A3A", "E3-A3B"):
            rows = json.loads((folder / suite / "CONTROLS.json").read_bytes())["rows"]
            for row in rows[::4]:
                raw = (folder / suite / row["source"]["path"]).read_bytes()
                if "sha256" not in row["emitted_offer"] or row.get("only_reports") or len(json.loads(raw)["program"]["definitions"]) < 2:
                    continue
                events = []
                with patch.object(calls, "edition", return_value="desk-only"):
                    self.assertEqual(run(raw, events.append), calls.emit(raw, "development"), row["control"])
                self.assertEqual(len(json.loads(events[0].resolution)[1]), len(events[0].definitions))
                seen += 1
        self.assertGreater(seen, 100)

    def test_written_swap(self):
        d = fixture()
        before = calls.capture_graph(pack(d))
        fn = d["program"]["definitions"]["d"]
        fn["sites"] = {k: fn["sites"][k] for k in ("s", "b", "i", "a", "l")}
        after = calls.capture_graph(pack(d))
        self.assertEqual(before.nodes, after.nodes)
        self.assertEqual(before.definitions, after.definitions)
        self.assertNotEqual(before.resolution, after.resolution)
        self.assertEqual(before.resolution, pack(EXPECTED))
        # In written s,b,i,a,l only i and l exchange ordinals.
        swapped = json.loads(pack(EXPECTED))
        rows = swapped[1][0][4]
        rows[0][0], rows[2][0] = 2, 4
        self.assertEqual(after.resolution, pack(swapped))


if __name__ == "__main__":
    unittest.main()
