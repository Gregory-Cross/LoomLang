"""The receiver of E3 on documents written by hand from editions/E3/EDITION.md, then on the edition's own byte cases."""

import json
from pathlib import Path
import sys
import unittest

import p2_receive_e3 as E
from p2_receive import Enter, OtherRoute, Refusal, Report, Several
from p2_resolve import Budget, resolve


M2 = Path(__file__).resolve().parents[1]
SUBJECT = b"0123456789abcdef" * 4
HEAD = (b'{"batch":"B","start":"S","context":{"admission":"A","admission_map":"M","build":"C","descriptors":{"canonical":"K0",'
        b'"hash":"H0","profile":"a3b-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},')
PROGRAM = b'"program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":"s","sites":{"s":["local","d.p"]}}}},'
REST = (b'"pool":{"c":["case","a",3,2,"t"],"t":["tuple",["n","b"]],"n":1,"b":["natural",3,"011"],"z":["natural",1,"0"]},'
        b'"admissions":{"h":"c","g":"n"},"offered":["h"],"grant":{"W":5,"C":0},"declarations":[["a",3],["b",1]],'
        b'"selection":["d","s",1],"builtin_pool":["z","n"]')
TAIL = b',"format":"M2-offer-1","subject":"' + SUBJECT + b'","observer":"ordinary"}\n'
GOOD = HEAD + REST + TAIL
STOP = b'{"selection":["d","s",1],"after":"hold","cause":"timer"}'
PLAIN = b'"no-external-interruption"'

# One change for each demand: what, old text, new text, reason, pointer. Every stage is "document".
DEMANDS = (
    ("no reserved roots", b',"builtin_pool":["z","n"]', b"", "a missing member", "/builtin_pool"),
    ("a mode", b'"grant":', b'"admission_mode":"x","grant":', "a member too many", "/admission_mode"),
    ("the program", b'"grant":', b'"program":{},"grant":', "a member too many", "/program"),
    ("reserved roots as an object", b'"builtin_pool":["z","n"]', b'"builtin_pool":{}', "an array", "/builtin_pool"),
    ("a reserved root that is a number", b'["z","n"]', b'["z",1]', "a string", "/builtin_pool/1"),
    ("a reserved root without an entry", b'["z","n"]', b'["z","gone"]', "a reserved label without an entry", "/builtin_pool/1"),
    ("a mapping without an entry", b'"g":"n"', b'"g":"gone"', "a mapping without an entry", "/admissions/g"),
    ("export", b'"export":"b"', b'"export":"c"', "a fixed value", "/context/export"),
    ("scope", b'serial-root', b'serial-tree', "a fixed value", "/context/scope"),
    ("another canonical", b'"canonical":"K0"', b'"canonical":"K"', "a fixed value", "/context/descriptors/canonical"),
    ("another hash", b'"hash":"H0"', b'"hash":"H"', "a fixed value", "/context/descriptors/hash"),
    ("format", b'M2-offer-1', b'M1-offer-1', "the format", "/format"),
    ("observer", b'"observer":"ordinary"', b'"observer":"both"', "the observer", "/observer"),
    ("subject in capitals", b'"subject":"0123456789abcdef', b'"subject":"0123456789ABCDEF', "the subject", "/subject"),
    ("two handles", b'"offered":["h"]', b'"offered":["h","g"]', "one offered handle", "/offered"),
    ("no handle", b'"offered":["h"]', b'"offered":[]', "one offered handle", "/offered"),
    ("another limit", b'"C":0', b'"C":0,"D":1', "a limit", "/grant/D"),
    ("a limit in quotes", b'"C":0', b'"C":"0"', "a natural", "/grant/C"),
    # The schedule, E3-e.
    ("another text", b"no-external-interruption", b"none", "a fixed value", "/context/schedule"),
    ("no cause", PLAIN, STOP.replace(b',"cause":"timer"', b""), "a missing member", "/context/schedule/cause"),
    ("a member more in the stop", PLAIN, STOP.replace(b'"after"', b'"x":1,"after"'), "a member too many", "/context/schedule/x"),
    ("a stop at two places", PLAIN, STOP.replace(b'"s",1', b'"s"'), "a triple", "/context/schedule/selection/2"),
    ("a stop at visit zero", PLAIN, STOP.replace(b'"s",1', b'"s",0'), "a stop at visit zero", "/context/schedule/selection/2"),
    ("a stop after nothing", PLAIN, STOP.replace(b'"hold"', b'"quote"'), "a boundary", "/context/schedule/after"),
    ("a cause that is a number", PLAIN, STOP.replace(b'"timer"', b'7'), "a string", "/context/schedule/cause"),
    # The declarations.
    ("a declaration alone", b'[["a",3],["b",1]]', b'"a"', "declarations", "/declarations"),
    ("a declaration of three", b'["b",1]', b'["b",1,1]', "a declaration", "/declarations/1"),
    ("a count in quotes", b'["b",1]', b'["b","1"]', "a natural", "/declarations/1"),
    ("a count in quotes, as an object", b'[["a",3],["b",1]]', b'{"a":3,"b":"1"}', "a natural", "/declarations/b"),
    ("a name with a dot", b'["b",1]', b'["b.c",1]', "a mark in the name of a choice", "/declarations/1"),
    ("a name with an angle", b'["b",1]', '["b⟩",1]'.encode(), "a mark in the name of a choice", "/declarations/1"),
    # The pool: naturals in binary, cases.
    ("a high zero", b'["natural",3,"011"]', b'["natural",4,"0110"]', "a high zero", "/pool/b/2"),
    ("two zeros", b'["natural",1,"0"]', b'["natural",2,"00"]', "a high zero", "/pool/z/2"),
    ("another width", b'["natural",3,"011"]', b'["natural",4,"011"]', "digits of that width", "/pool/b/2"),
    ("no digits", b'["natural",3,"011"]', b'["natural",0,""]', "digits of that width", "/pool/b/2"),
    ("a digit two", b'["natural",3,"011"]', b'["natural",3,"012"]', "digits of that width", "/pool/b/2"),
    ("a width in quotes", b'["natural",3,"011"]', b'["natural","3","011"]', "a natural entry", "/pool/b"),
    ("a natural without a width", b'["natural",3,"011"]', b'["natural","011"]', "a natural entry", "/pool/b"),
    ("one natural in two spellings", b'"n":1', b'"n":6', "two entries with one value", "/pool/b"),
    ("ten in two spellings", b'"n":1,"b":["natural",3,"011"]', b'"n":10,"b":["natural",4,"0101"]', "two entries with one value", "/pool/b"),
    ("one in two spellings", b'"n":1,"b":["natural",3,"011"]', b'"n":1,"b":["natural",1,"1"]', "two entries with one value", "/pool/b"),
    ("zero in two spellings", b'"n":1', b'"n":0', "two entries with one value", "/pool/z"),
    ("a case without a payload", b'["case","a",3,2,"t"]', b'["case","a",3,2]', "a case entry", "/pool/c"),
    ("a case with a number in quotes", b'["case","a",3,2,"t"]', b'["case","a",3,"2","t"]', "a case entry", "/pool/c"),
    ("a case whose payload is missing", b'["case","a",3,2,"t"]', b'["case","a",3,2,"gone"]', "a reference without an entry", "/pool/c/4"),
    ("a case in itself", b'["case","a",3,2,"t"]', b'["case","a",3,2,"c"]', "an entry that holds itself", "/pool/c/4"),
    ("two equal cases", b'"z":[', b'"y":["case","a",3,2,"t"],"z":[', "two entries with one value", "/pool/y"),
    ("a field without an entry", b'["n","b"]', b'["n","gone"]', "a reference without an entry", "/pool/t/1/1"),
    ("another word", b'"n":1', b'"n":["octal",1,"1"]', "an entry", "/pool/n"),
    ("two places", b'["d","s",1],"b', b'["d","s"],"b', "a triple", "/selection/2"),
    # The kind of each part.
    ("an array as the document", GOOD, b"[]\n", "an object", ""),
    ("the end in another order", b',"builtin_pool":["z","n"],"format":"M2-offer-1"', b',"format":"M2-offer-1","builtin_pool":["z","n"]', "the last three members", ""),
    ("the pool as an array", REST[REST.index(b'{'):REST.index(b',"admissions"')], b"[]", "an object", "/pool"),
    ("an entry without a word", b'"n":1', b'"n":[]', "an entry", "/pool/n"),
    ("an entry in quotes", b'"n":1', b'"n":"1"', "an entry", "/pool/n"),
    ("a number as the word of an entry", b'"n":1', b'"n":[7]', "an entry", "/pool/n"),
    ("fields as an object", b'["n","b"]', b'{"n":"b"}', "an array", "/pool/t/1"),
    ("admissions as an array", b'{"h":"c","g":"n"}', b'["h","c"]', "an object", "/admissions"),
    ("a handle outside an array", b'"offered":["h"]', b'"offered":"h"', "an array", "/offered"),
    ("a grant as an array", b'{"W":5,"C":0}', b"[5,0]", "an object", "/grant"),
    ("a selection as an object", b'["d","s",1],"b', b'{"d":1},"b', "an array", "/selection"),
    ("a visit in quotes", b'["d","s",1],"b', b'["d","s","1"],"b', "a natural", "/selection/2"),
)

# Changes that are no fault of the document.
RIGHT = (
    (b'[["a",3],["b",1]]', b'{"a":3,"b":1}'), (b'[["a",3],["b",1]]', b"[]"), (b'["b",1]', b'["a",1]'), (b'["b",1]', b'["option",9]'), (b'["b",1]', b'["b",0]'),
    (b'["z","n"]', b"[]"), (b'["z","n"]', b'["n","n"]'), (PLAIN, STOP), (b'"n":1', b'"n":2'),
    (b'["natural",3,"011"]', b'["natural",200,"' + b"0" * 199 + b'1"]'), (b'"W":5,', b""), (b'"offered":["h"]', b'"offered":["x"]'),
)


def answer(program=PROGRAM, rest=REST, observer=b"ordinary", head=HEAD):
    """The judge on a document of this program."""
    start = head + program + rest + b"}\n"
    offer = E.read(head + rest + TAIL.replace(b"ordinary", observer))
    assert type(offer) is E.Offer, offer
    found = resolve(start, "a3b-pair", Budget(10_000, 100_000))
    return E.judge(offer, found.entry, found.definitions)


def body(*sites, more=b""):
    """The program d(p) with these sites. The first one is the root."""
    named = b",".join(b'"%c":%s' % (97 + i, s) for i, s in enumerate(sites))
    return b'"program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":"a","sites":{' + named + b"}}" + more + b"}},"


P = b'["local","d.p"]'


def analysis(choice=b"a", second=b"2", otherwise=True):
    """An analysis at site a of the subject b, with two arms, and with or without an else."""
    sites = [b'["case_of","b","%s",[[0,"c"],[%s,"d"]],%s]' % (choice, second, b'"e"' if otherwise else b"null"), P, b'["local","d.a.b0"]', b'["local","d.a.b1"]']
    return body(*sites, *([P] if otherwise else []))


class ReceiveE3Tests(unittest.TestCase):
    def test_a_right_document(self):
        offer = E.read(GOOD)
        self.assertIs(type(offer), E.Offer)
        self.assertEqual((offer.batch, offer.start, offer.offered, offer.grant, offer.selection, offer.reserved, offer.stop),
                         ("B", "S", ("h",), (("W", "5"), ("C", "0")), ("d", "s", "1"), ("z", "n"), None))
        data = offer.validated.data
        self.assertEqual(data.declarations, (("a", "3"), ("b", "1")))
        self.assertEqual(dict(data.catalogue), dict(c=("case", "a", "3", "2", "t"), t=("tuple", ("n", "b")), n=("natural", "1"),
                                                    b=("binary", "011"), z=("binary", "0")))
        self.assertIs(offer.validated.frame, GOOD)
        self.assertEqual(E.read(GOOD.replace(PLAIN, STOP)).stop, (("d", "s", "1"), "hold", "timer"))

    def test_one_change_for_each_demand(self):
        for what, old, new, reason, place in DEMANDS:
            with self.subTest(what):
                self.assertEqual(GOOD.count(old), 1)
                got = E.read(GOOD.replace(old, new))
                self.assertIs(type(got), Refusal)
                self.assertEqual((got.stage, got.reason, got.pointer), ("document", reason, place))

    def test_what_is_no_fault_of_the_document(self):
        for old, new in RIGHT:
            with self.subTest(new[:60]):
                self.assertEqual(GOOD.count(old), 1)
                self.assertIs(type(E.read(GOOD.replace(old, new))), E.Offer)

    def test_another_edition(self):
        for profile in (b"a2-pair", b"b3-pair", b"a5-pair"):
            self.assertEqual(E.read(GOOD.replace(b"a3b-pair", profile)), OtherRoute(profile.decode()))
        with self.assertRaises(TypeError):
            E.read(GOOD.decode())

    def test_enter_and_what_no_image_can_do(self):
        self.assertEqual(answer(), Enter())
        self.assertEqual(answer(analysis()), Enter())
        rules = b',"f":{"parameters":["q"],"rules":[{"patterns":[["var","x"]],"body":"r"}],"sites":{"r":["local","f.r0.x"]}}'
        for program, head, form in ((PROGRAM, HEAD.replace(PLAIN, STOP), E.STOP), (body(P, more=rules), HEAD, E.RULES),
                                    (body(b'["prim","add",["b","b"]]', P), HEAD, E.SHARED),
                                    (body(b'["case","w",18446744073709551616,"b"]', P), HEAD, E.NUMBER)):
            rest = REST.replace(b'["b",1]', b'["w",99999999999999999999]')
            self.assertEqual(answer(program, rest, head=head), E.Unsupported(form))
        # The last number of a word is written, and none is stored.
        rest = REST.replace(b'["b",1]', b'["w",99999999999999999999]')
        self.assertEqual(answer(body(b'["case","w",18446744073709551615,"b"]', P), rest), Enter())
        for number, got in ((2**64 - 2, Enter()), (2**64 - 1, E.Unsupported(E.NUMBER))):
            stored = REST.replace(b'["b",1]', b'["w",99999999999999999999]').replace(b'["case","a",3,2,"t"]', b'["case","w",99999999999999999999,%d,"t"]' % number)
            self.assertEqual(answer(rest=stored), got)
        # A ground is said first, whatever else the run would need.
        self.assertIs(type(answer(rest=REST.replace(b'"offered":["h"]', b'"offered":["x"]'), head=HEAD.replace(PLAIN, STOP))), Report)

    def one(self, cause, locus, **more):
        got = answer(**more)
        self.assertIs(type(got), Report, got)
        report = json.loads(got.line)["report"]
        self.assertEqual((report["cause"], report["locus"]), (cause, locus))

    def test_each_ground_alone(self):
        at = lambda site: dict(definition="d", kind="occurrence", occurrence=site)
        self.one("missing-required-grant", dict(export="b", kind="export"), rest=REST.replace(b'"W":5,', b""))
        self.one("unadmitted-handle", dict(admission_map="M", offered=["x"], kind="handle"), rest=REST.replace(b'"offered":["h"]', b'"offered":["x"]'))
        self.one("visit-zero", dict(selection=["d", "s", 0], kind="selection"), rest=REST.replace(b'["d","s",1]', b'["d","s",0]'), observer=b"linked-exact")
        self.one("unknown-occurrence", dict(selection=["d", "x", 1], kind="selection"), rest=REST.replace(b'["d","s",1]', b'["d","x",1]'), observer=b"linked-exact")
        self.one("structural-selection", dict(selection=["d", "a", 1], kind="selection"), program=analysis(), rest=REST.replace(b'["d","s",1]', b'["d","a",1]'),
                 observer=b"linked-exact")
        self.one("built-in-choice-redeclared", dict(declaration_position=1, kind="declaration"), rest=REST.replace(b'["b",1]', b'["order",3]'))
        self.one("duplicate-choice-declaration", dict(declaration_position=2, kind="declaration"), rest=REST.replace(b'["b",1]', b'["b",1],["b",1]'))
        self.one("undeclared-choice", dict(definition="d", kind="constructor", occurrence="a"), program=body(b'["case","q",0,"b"]', P))
        self.one("case-number-out-of-range", dict(definition="d", kind="constructor", occurrence="a"), program=body(b'["case","a",3,"b"]', P))
        self.one("undeclared-analysis-choice", at("a"), program=analysis(choice=b"q"))
        self.one("incomplete-case-coverage", at("a"), program=analysis(otherwise=False))
        self.one("branch-number-out-of-range", at("a"), program=analysis(second=b"3"))
        self.one("duplicate-branch-number", at("a"), program=analysis(second=b"0"))
        # Two of them have no order, so only their number is said.
        two = REST.replace(b'"W":5,', b"").replace(b'"offered":["h"]', b'"offered":["x"]')
        self.assertEqual(answer(rest=two), Several(2))

    def test_faults_that_only_the_program_shows(self):
        got = answer(body(b'["literal","gone"]'))
        self.assertEqual((got.reason, got.pointer), ("a literal without an entry", "/program/definitions/d/sites/a/1"))
        got = answer(head=HEAD.replace(PLAIN, STOP.replace(b'"s",1', b'"q",1')))
        self.assertEqual((got.reason, got.pointer), ("a stop at no priced place", "/context/schedule/selection"))
        screened = body(b'["prim","add",["b","c"]]', P, b'["case_of","d","a",[[0,"e"]],"f"]', P, b'["local","d.c.b0"]', P)
        self.assertEqual(answer(screened).reason, "an analysis as an operand of a primitive: d.c")

    def test_the_byte_cases_of_the_edition(self):
        sys.set_int_max_str_digits(0)
        reports = json.loads((M2 / "editions/E3/byte-cases.json").read_bytes())["reports"]
        self.assertGreater(len(reports), 20)
        for r in reports:
            start = r["offer"]
            raw = lambda value: (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
            offer = E.read(raw(dict({k: v for k, v in start.items() if k != "program"}, format="M2-offer-1", subject="0" * 64, observer=r["observer"])))
            found = resolve(raw(start), start["context"]["descriptors"]["profile"], Budget(10_000_000, 100_000_000))
            got = E.judge(offer, found.entry, found.definitions)
            self.assertEqual((type(got), got.line), (Report, r["expected_line"].encode()), start["start"])


if __name__ == "__main__":
    unittest.main()
