"""Graph producer controls; no native build, capture join, or execution."""

import argparse
from copy import deepcopy
from dataclasses import astuple, replace
from hashlib import sha256
import inspect
from pathlib import Path
import sys
import unittest


PROFILES = ("a2-pair", "a2-tuple-pair")
NAMES = ("empty-tuple", "dead-nullary")
EXPECTED = {
    "empty-tuple": (
        (("d", ("d.p",), 1, (1,)), ("z", ("z.p",), 2, (2,))),
        ((0, "entry", "entry", 0, (), 0, 0, 0, None, None, 0),
         (0, "s", "local", 1, (), 0, 0, 0, None, None, 0),
         (1, "w", "tuple", 1, (), 0, 0, 0, None, None, 0)),
        (1, 0),
    ),
    "dead-nullary": (
        (("d", ("d.p",), 1, (1,)), ("z", (), 2, (2,))),
        ((0, "entry", "entry", 0, (), 0, 0, 0, None, None, 0),
         (0, "s", "local", 1, (), 0, 0, 0, None, None, 0),
         (1, "w", "literal", 0, (), 0, 0, 0, "n", None, 0)),
        (1, 0),
    ),
}
WITNESS_SHA = {
    "empty-tuple": "40ea9f721fbb7dab157c7eddbe5ec0bda3531ccb3a7d7904cad5edc606812e87",
    "dead-nullary": "4ef499d0514cacfe03762160f15b944e6ac4fe3c2514286f6f80f2d3ae3c299f",
}


def fixture(name, profile="a2-pair"):
    # New self-contained contrast. Its expected graph above is derived from
    # the two written definitions, not from a run of either checkout.
    aux = ({"parameters": ["p"], "root": "w", "sites": {"w": ["tuple", []]}}
           if name == "empty-tuple" else
           {"parameters": [], "root": "w", "sites": {"w": ["literal", "n"]}})
    return {
        "context": {"descriptors": {"profile": profile}},
        "program": {
            "entry": "d",
            "definitions": {
                "z": aux,
                "d": {"parameters": ["p"], "root": "s", "sites": {"s": ["local", "d.p"]}},
            },
        },
    }


def candidate_read(data):
    # Replay exactly the old supported API for the two historical red tests.
    if "p2_graph" not in inspect.signature(c.read).parameters:
        return c.read(data)
    return c.read(data, p2_graph=True)


def graph(data):
    return c.resolve(candidate_read(data))


def sites(data, definition="d"):
    return data["program"]["definitions"][definition]["sites"]


class GraphControls(unittest.TestCase):
    def assertGraph(self, data, name):
        definitions, nodes, order = graph(data)
        self.assertEqual((tuple(map(astuple, definitions)), tuple(map(astuple, nodes)), order),
                         EXPECTED[name])

    def test_empty_tuple_graph(self):
        for profile in PROFILES:
            with self.subTest(profile=profile):
                self.assertGraph(fixture("empty-tuple", profile), "empty-tuple")

    def test_empty_tuple_is_an_ordered_let_child(self):
        data = fixture("empty-tuple")
        del data["program"]["definitions"]["z"]
        data["program"]["definitions"]["d"]["root"] = "b"
        sites(data).update(b=["let", "x", "s"], x=["tuple", []], s=["local", "d.b"])
        definitions, nodes, order = graph(data)
        self.assertEqual(tuple(map(astuple, definitions)), (("d", ("d.p",), 3, (1, 2, 3)),))
        self.assertEqual(tuple(map(astuple, nodes)), (
            (0, "entry", "entry", 0, (), 0, 0, 0, None, None, 0),
            (0, "x", "tuple", 2, (), 3, 1, 0, None, None, 0),
            (0, "s", "local", 3, (), 3, 2, 1, None, None, 3),
            (0, "b", "let", 3, (1, 2), 0, 0, 1, None, None, 0),
        ))
        self.assertEqual(order, (0,))

    def test_nullary_graph(self):
        for profile in PROFILES:
            with self.subTest(profile=profile):
                self.assertGraph(fixture("dead-nullary", profile), "dead-nullary")

    def test_historical_packets(self):
        if witness_dir is None:
            self.skipTest("private historical fixtures were not supplied")
        for name in NAMES:
            with self.subTest(name=name):
                data = (witness_dir / (name + ".json")).read_bytes()
                self.assertEqual(sha256(data).hexdigest(), WITNESS_SHA[name])
                self.assertGraph(c.decode(data), name)

    def test_default_routes_still_refuse(self):
        for name, diagnostic in (("empty-tuple", "Read form"),
                                 ("dead-nullary", "Read zero arity outside A-1")):
            for profile in (*PROFILES, "b3-pair", "b13-pair"):
                with self.subTest(name=name, profile=profile):
                    data = fixture(name, profile)
                    if profile == "b13-pair":
                        data["reading"] = "metered"
                    with self.assertRaisesRegex(ValueError, "^" + diagnostic + "$"):
                        c.read(data)
                    for operation in (lambda raw: c.emit(raw, "production"),
                                      lambda raw: a1_emit.emit(raw, "production"),
                                      a1_bundle.generated):
                        with self.assertRaisesRegex(ValueError, "^" + diagnostic + "$"):
                            operation(c.encode(data))

    def test_graph_prices_and_lowering_still_refuse(self):
        for name, price, lower in (
            ("empty-tuple", "Price definition and operation", "tuple outside A-1"),
            ("dead-nullary", "Price zero arity outside A-1", "zero arity outside A-1"),
        ):
            with self.subTest(name=name):
                definitions, nodes, _ = graph(fixture(name))
                with self.assertRaisesRegex(ValueError, "^" + price + "$"):
                    c.price(definitions, nodes, "a2-pair")
                for fn, pattern, args in (
                    (c.lower, "Lower", ()), (c.verify_order, "Lower", ((),)),
                    (c.form, "Form", ((), ())), (c.print_check, "Print", ((), (), (), ())),
                ):
                    with self.assertRaisesRegex(ValueError, "^" + pattern + " " + lower + "$"):
                        fn(definitions, nodes, *args)

    def test_profile_table_unchanged(self):
        for profile in PROFILES:
            with self.subTest(profile=profile):
                data = fixture("dead-nullary", profile)
                del data["program"]["definitions"]["z"]
                definitions, nodes, _ = graph(data)
                self.assertEqual(c.prices(profile), frozenset())
                self.assertEqual(c.price(definitions, nodes, profile), [1])

    def test_unsupported_profile_refused(self):
        with self.assertRaisesRegex(ValueError, "^Read P2 graph profile$"):
            graph(fixture("empty-tuple", "b3-pair"))

    def test_malformed_and_other_tuple_shapes_refused(self):
        for form in (["tuple", {}], ["tuple", None], ["tuple", [], "extra"],
                     ["tuple", ["p"]], ["tuple", ["x"]]):
            with self.subTest(form=form):
                data = fixture("empty-tuple")
                sites(data, "z")["w"] = form
                with self.assertRaisesRegex(ValueError, "^Read P2 empty tuple$"):
                    graph(data)
        data = fixture("empty-tuple")
        sites(data, "z")["w"] = ["get", "x", "y"]
        with self.assertRaisesRegex(ValueError, "^Read form$"):
            graph(data)

    def test_entry_stays_unary_and_aux_vector_is_a_list(self):
        for form in ([], ["p", "q"]):
            data = fixture("dead-nullary")
            data["program"]["definitions"]["d"]["parameters"] = form
            with self.assertRaisesRegex(ValueError, "^Read unary definition$"):
                graph(data)
        data = fixture("dead-nullary")
        data["program"]["definitions"]["z"]["parameters"] = None
        with self.assertRaisesRegex(ValueError, "^Read zero arity outside A-1$"):
            graph(data)

    def test_nullary_is_not_callable(self):
        data = fixture("dead-nullary")
        sites(data)["s"] = ["call", "z", []]
        with self.assertRaisesRegex(ValueError, "^Read zero call arity outside A-1$"):
            graph(data)
        sites(data)["s"] = ["call", "z", ["x"]]
        sites(data)["x"] = ["local", "d.p"]
        with self.assertRaisesRegex(ValueError, "^Name call arity$"):
            graph(data)
        # Even outside Read, a supplied zero-argument call must not resolve.
        written = candidate_read(fixture("dead-nullary"))
        changed = replace(written[0], sites={"s": ["call", "z", []]})
        with self.assertRaisesRegex(ValueError, "^Name call arity$"):
            c.resolve((changed, written[1]))

    def test_auxiliary_binders_still_checked(self):
        data = fixture("dead-nullary")
        sites(data, "z")["w"] = ["local", "z.p"]
        with self.assertRaisesRegex(ValueError, "^Name foreign binder$"):
            graph(data)


MUTATIONS = {
    # Plant a false alias to a literal: same node ID, zero edges either way.
    "tuple": ('require(len(item) == 2 and value == [], "Name P2 empty tuple")',
              'require(len(item) == 2 and value == [], "Name P2 empty tuple")\n'
              '                operation, value = "literal", "n"'),
    # Plant an unwritten formal even though the source vector was empty.
    "arity": ('        parameters = {formal: j for j, formal in enumerate(formals)}',
              '        formals = formals or (definition.name + ".unwritten",)\n'
              '        parameters = {formal: j for j, formal in enumerate(formals)}'),
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--witness-dir", type=Path)
    parser.add_argument("--mutate", choices=MUTATIONS)
    parser.add_argument("tests", nargs="*")
    arguments = parser.parse_args()
    witness_dir = arguments.witness_dir
    sys.path.insert(0, str((arguments.repo / "compiler/m2/machine").resolve()))
    import a1_bundle
    import a1_emit
    import calls as c

    if arguments.mutate:
        calls_file = Path(c.__file__)
        source = calls_file.read_text(encoding="utf-8")
        old, new = MUTATIONS[arguments.mutate]
        assert source.count(old) == 1
        exec(compile(source.replace(old, new), "calls.py (test-only mutation)", "exec"), c.__dict__)

    unittest.main(argv=[sys.argv[0], "-v", *arguments.tests])
