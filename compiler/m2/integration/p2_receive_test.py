"""The receiver of E2 on documents written by hand from the edition. No frozen stream and no other reader is used here."""

from dataclasses import is_dataclass
import unittest

import p2_receive
import p2_verify
from p2_receive import (
    Enter, FRAME_BYTES, Offer, OtherRoute, Refusal, Report, Several, judge, payload, read, receive, scan, _Stop)
from p2_verify import PriorFailure, ValidatedOffer


SUBJECT = "0123456789abcdef" * 4
GOOD = (
    b'{"batch":"B","start":"S","context":{"admission":"A","admission_map":"M","build":"C","descriptors":{"canonical":"K",'
    b'"hash":"H","profile":"a2-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},'
    b'"pool":{"t":["tuple",["x","x"]],"x":["tuple",["n","m"]],"n":1,"m":2,"e":["tuple",[]]},"admissions":{"h":"t","g":"n"},'
    b'"offered":["h"],"grant":{"W":5,"C":0},"declarations":{},"selection":["d","s",1],'
    b'"format":"M2-offer-1","subject":"' + SUBJECT.encode() + b'","observer":"ordinary"}\n'
)
# One change for each demand: what, old text, new text, stage, reason, pointer.
DEMANDS = (
    # The document, E2-a and E2-a 2 (SPEC-P2 R3 17: no extra member, none missing).
    ("a member more", b'"grant":', b'"labels":{},"grant":', "document", "a member too many", "/labels"),
    ("the program", b'"grant":', b'"program":{},"grant":', "document", "a member too many", "/program"),
    ("a mode", b'"grant":', b'"admission_mode":"program-choice-roots","grant":', "document", "a member too many", "/admission_mode"),
    ("reserved roots", b'"grant":', b'"builtin_pool":[],"grant":', "document", "a member too many", "/builtin_pool"),
    ("no grant", b'"grant":{"W":5,"C":0},', b'', "document", "a missing member", "/grant"),
    ("the tail in front", b'"batch":"B",', b'"format":"M2-offer-1","batch":"B",', "text", "repeated name", "/format"),
    ("a member of the start among the last three", b'"observer":"ordinary"}', b'"observer":"ordinary","batch":"B"}', "text", "repeated name", "/batch"),
    ("batch", b'"batch":"B"', b'"batch":1', "document", "a string", "/batch"),
    ("start", b'"start":"S"', b'"start":null', "document", "a string", "/start"),
    ("format", b'M2-offer-1', b'M1-offer-1', "document", "the format", "/format"),
    ("observer", b'"observer":"ordinary"', b'"observer":"both"', "document", "the observer", "/observer"),
    ("subject in capitals", b'"subject":"0123456789abcdef', b'"subject":"0123456789ABCDEF', "document", "the subject", "/subject"),
    ("subject too short", b'"subject":"0', b'"subject":"', "document", "the subject", "/subject"),
    ("an array that turns into an object", b'"context":{', b'"context":[{', "text", "separator", "/context/1"),
    ("grant", b'"grant":{"W":5,"C":0}', b'"grant":[]', "document", "an object", "/grant"),
    ("admissions", b'"admissions":{"h":"t","g":"n"}', b'"admissions":[]', "document", "an object", "/admissions"),
    ("a member more in context", b'"build":"C"', b'"build":"C","x":"y"', "document", "a member too many", "/context/x"),
    ("no build", b'"build":"C",', b'', "document", "a missing member", "/context/build"),
    ("build", b'"build":"C"', b'"build":7', "document", "a string", "/context/build"),
    ("a descriptor more", b'"hash":"H"', b'"hash":"H","x":"y"', "document", "a member too many", "/context/descriptors/x"),
    ("a descriptor", b'"hash":"H"', b'"hash":["H"]', "document", "a string", "/context/descriptors/hash"),
    ("export", b'"export":"b"', b'"export":"c"', "document", "a fixed value", "/context/export"),
    ("schedule", b'no-external-interruption', b'other', "document", "a fixed value", "/context/schedule"),
    ("scope", b'serial-root', b'serial-tree', "document", "a fixed value", "/context/scope"),
    ("a declaration", b'"declarations":{}', b'"declarations":{"a":2}', "document", "no declarations", "/declarations"),
    ("a list of declarations", b'"declarations":{}', b'"declarations":[]', "document", "no declarations", "/declarations"),
    ("no handle", b'"offered":["h"]', b'"offered":[]', "document", "one offered handle", "/offered"),
    ("two handles", b'"offered":["h"]', b'"offered":["h","g"]', "document", "one offered handle", "/offered"),
    ("one handle twice", b'"offered":["h"]', b'"offered":["h","h"]', "document", "a handle offered twice", "/offered/1"),
    ("a handle that is a number", b'"offered":["h"]', b'"offered":[1]', "document", "a string", "/offered/0"),
    ("another limit", b'"C":0', b'"C":0,"D":1', "document", "a limit", "/grant/D"),
    ("a limit in quotes", b'"C":0', b'"C":"0"', "document", "a natural", "/grant/C"),
    ("two places", b'["d","s",1]', b'["d","s"]', "document", "a triple", "/selection/2"),
    ("four places", b'["d","s",1]', b'["d","s",1,1]', "document", "a triple", "/selection/3"),
    ("a visit in quotes", b'["d","s",1]', b'["d","s","1"]', "document", "a natural", "/selection/2"),
    ("a site that is a number", b'["d","s",1]', b'["d",1,1]', "document", "a string", "/selection/1"),
    # The catalogue, E2-a 1.
    ("a bare list", b'"e":["tuple",[]]', b'"e":[]', "document", "an entry", "/pool/e"),
    ("another word", b'"e":["tuple",[]]', b'"e":["natural",1,"1"]', "document", "an entry", "/pool/e"),
    ("a tuple with more", b'"e":["tuple",[]]', b'"e":["tuple",[],[]]', "document", "an entry", "/pool/e"),
    ("fields that are no array", b'"e":["tuple",[]]', b'"e":["tuple","n"]', "document", "an array", "/pool/e/1"),
    ("a field that is no reference", b'"e":["tuple",[]]', b'"e":["tuple",[1]]', "document", "a string", "/pool/e/1/0"),
    ("a field without an entry, unused", b'"e":["tuple",[]]', b'"e":["tuple",["n","z"]]', "document", "a reference without an entry", "/pool/e/1/1"),
    ("an entry in itself", b'"e":["tuple",[]]', b'"e":["tuple",["e"]]', "document", "an entry that holds itself", "/pool/e/1/0"),
    ("two in a ring", b'"n":1', b'"n":["tuple",["x"]]', "document", "an entry that holds itself", "/pool/n/1/0"),
    ("two equal naturals", b'"m":2', b'"m":1', "document", "two entries with one value", "/pool/m"),
    ("two empty tuples", b'"m":2', b'"m":2,"f":["tuple",[]]', "document", "two entries with one value", "/pool/e"),
    ("two equal tuples", b'"e":["tuple",[]]', b'"e":["tuple",["n","m"]]', "document", "two entries with one value", "/pool/e"),
    ("a case", b'"e":["tuple",[]]', b'"e":["case","option",2,0,"n"]', "document", "a case in the pool", "/pool/e"),
    ("a case without a payload", b'"e":["tuple",[]]', b'"e":["case","option",2,0]', "document", "a case entry", "/pool/e"),
    ("a case whose payload is missing", b'"e":["tuple",[]]', b'"e":["case","option",2,0,"z"]', "document", "a reference without an entry", "/pool/e/4"),
    ("a mapping without an entry", b'"g":"n"', b'"g":"z"', "document", "a mapping without an entry", "/admissions/g"),
    ("a mapping to a number", b'"g":"n"', b'"g":1', "document", "a string", "/admissions/g"),
    # The text, PROGRAM-INPUT 15.
    ("an escape", b'"batch":"B"', b'"batch":"\\u0042"', "text", "string", "/batch"),
    ("a control byte", b'"batch":"B"', b'"batch":"\x1f"', "text", "string", "/batch"),
    ("a byte order mark", b'{"batch"', b'\xef\xbb\xbf{"batch"', "text", "value", ""),
    ("no UTF-8", b'"batch":"B"', b'"batch":"\xff"', "text", "UTF-8", "/batch"),
    ("half a pair", b'"batch":"B"', b'"batch":"\xed\xa0\x80"', "text", "UTF-8", "/batch"),
    ("a leading zero", b'"W":5', b'"W":05', "text", "leading zero", "/grant/W"),
    ("a sign", b'"W":5', b'"W":-5', "text", "value", "/grant/W"),
    ("a fraction", b'"W":5', b'"W":5.0', "text", "separator", "/grant/W"),
    ("an exponent", b'"W":5', b'"W":5e1', "text", "separator", "/grant/W"),
    ("true", b'"W":5', b'"W":true', "text", "value", "/grant/W"),
    ("half of null", b'"W":5', b'"W":nul', "text", "null", "/grant/W"),
    ("a limit twice", b'"C":0', b'"W":5', "text", "repeated name", "/grant/W"),
    ("an entry twice", b'"m":2', b'"m":2,"n":3', "text", "repeated name", "/pool/n"),
    ("a comma too many", b'["h"]', b'["h",]', "text", "value", "/offered/1"),
    ("no comma", b'"n":1,', b'"n":1', "text", "separator", "/pool/n"),
    ("a second root", b'"ordinary"}', b'"ordinary"}{}', "text", "after the root", ""),
)
# d(p) = s; the sites are given. A program is what p2_resolve gives.
def program(*sites, more=()):
    return 0, (("d", ("p",), 0, tuple(sites)), *more)
READ = ("s", ("local", "param", 0))


def changed(old, new, raw=GOOD):
    if raw.count(old) != 1:
        raise AssertionError(old)
    return raw.replace(old, new)


def linked(raw=GOOD):
    return changed(b'"observer":"ordinary"', b'"observer":"linked-exact"', raw)


def line(report, observer="ordinary"):
    return Report(b'{"batch":"B","kind":"pre-entry","observer":"%s","report":{%s},"start":"S"}\n' % (observer.encode(), report))


class P2ReceiveTests(unittest.TestCase):
    def test_the_good_document(self):
        answer = read(GOOD)
        self.assertIs(type(answer), Offer)
        data = answer.validated.data
        self.assertEqual((data.program, data.profile, data.build, data.admission), ("P", "a2-pair", "C", ("A", "M")))
        self.assertEqual(data.descriptors, (("canonical", "K"), ("hash", "H"), ("profile", "a2-pair")))
        self.assertEqual(data.mapping, (("h", "t"), ("g", "n")))
        self.assertEqual(data.catalogue, (("t", ("tuple", ("x", "x"))), ("x", ("tuple", ("n", "m"))), ("n", ("natural", "1")),
                                          ("m", ("natural", "2")), ("e", ("tuple", ()))))
        self.assertEqual(data.declarations, ())
        self.assertEqual((answer.batch, answer.start, answer.handle, answer.selection), ("B", "S", "h", ("d", "s", "1")))
        self.assertEqual((answer.validated.frame, answer.validated.subject, answer.validated.observer), (GOOD, SUBJECT, "ordinary"))
        self.assertEqual(answer.grounds, [])
        self.assertEqual(judge(answer, *program(READ)), Enter())
        self.assertIs(type(receive(GOOD)), ValidatedOffer)

    def test_one_fault_for_each_demand(self):
        self.assertEqual(len(DEMANDS), 68)
        for what, old, new, stage, reason, place in DEMANDS:
            with self.subTest(what):
                raw = changed(old, new)
                answer = read(raw)
                self.assertEqual((type(answer), answer.stage, answer.reason, answer.pointer, answer.status),
                                 (Refusal, stage, reason, place, 2))
                self.assertEqual(receive(raw), PriorFailure(answer))

    def test_the_frame(self):
        room = FRAME_BYTES - len(GOOD)
        full = GOOD[:-1] + b" " * room + b"\n"
        self.assertEqual(len(full), 8_000_000)
        self.assertIs(type(read(full)), Offer)
        for raw, reason, offset, status in (
            (b"", "no LF at the end", 0, 2), (b"\n", "empty", 0, 2), (GOOD[:-1], "no LF at the end", len(GOOD) - 1, 2),
            (GOOD + b"\n", "bytes after LF", len(GOOD), 2), (GOOD + b" ", "bytes after LF", len(GOOD), 2),
            (b"{\n" + GOOD, "bytes after LF", 2, 2), (full[:-1], "no LF at the end", 7_999_999, 2),
            (full[:-1] + b" \n", "no LF within the limit", 7_999_999, 3), (b"\xff" + full, "no LF within the limit", 7_999_999, 3),
            (full + b"X", "bytes after LF", 8_000_000, 2),
        ):
            with self.subTest(reason=reason, size=len(raw)):
                self.assertEqual(read(raw), Refusal("frame", reason, offset, None, status))

    def test_blanks_and_the_order_of_the_last_three(self):
        spaced = b"\t " + changed(b'"n":1,', b'"n" \t:\r1 ,')[:-1] + b" \r\n"
        self.assertIs(type(read(spaced)), Offer)
        head, tail = GOOD[:-2].split(b',"format"')
        a, b, c = (b'"format"' + tail).split(b",")
        for order in ((a, c, b), (b, a, c), (b, c, a), (c, a, b), (c, b, a)):
            self.assertIs(type(read(head + b"," + b",".join(order) + b"}\n")), Offer)
        early = b'{"observer":"ordinary",' + GOOD[1:].replace(b',"observer":"ordinary"', b"")
        self.assertEqual(read(early).reason, "the last three members")

    def test_the_first_byte_that_cannot_be_right(self):
        def at(raw):
            with self.assertRaises(_Stop) as stopped:
                scan(raw)
            return stopped.exception.args[0].offset, stopped.exception.args[0].pointer
        for raw, offset, place in (
            (b'{"pool":{"n":0,"n":}}', 17, "/pool/n"), (b'{"pool":{"n":0,"n":1}}', 17, "/pool/n"),
            (b"[" * 65, 64, "/0" * 64), (b"[" * 64 + b"{}", 64, "/0" * 64), (b"", 0, ""), (b" ", 1, ""), (b"[1,", 3, "/1"),
            (b"[1 2]", 3, "/0"), (b'{"a"1}', 4, "/a"), (b'{"a":1', 6, "/a"), (b'{"a/~":x}', 7, "/a~1~0"), (b"{1:2}", 1, ""),
            (b'{"a":1,}', 7, ""), (b"nulx", 3, ""), (b"00", 1, ""), (b"1 1", 2, ""), (b"[]]", 2, ""), (b'"\xe2\x82A"', 3, ""),
            (b'"\xe2\x82"', 3, ""), (b'"\xc0\x80"', 1, ""), (b'"\xf4\x90\x80\x80"', 2, ""), (b'"\xe0\x80\x80"', 2, ""),
            (b'"a\\n"', 2, ""), (b'"\xff\\"', 1, ""), (b'"\\\xff"', 1, ""), (b'"ab', 3, ""), (b'{"a', 3, ""), (b'["a":1]', 4, "/0"),
            (b"[\n1]", 1, "/0"), (b"\n1", 0, ""), (b"1\n", 1, ""),
        ):
            with self.subTest(raw=raw[:20]):
                self.assertEqual(at(raw), (offset, place))
        self.assertEqual(scan(b"[" * 64 + b"]" * 64 + b" \t\r"), scan(b" " + b"[" * 64 + b"]" * 64))
        self.assertEqual(scan('["\u00e9\U0001f600\x7f",null,0,10]'.encode()), ["\u00e9\U0001f600\x7f", None, "0", "10"])

    def test_order_and_repetition_are_content(self):
        raw = changed(b'"m":2', b'"m":2,"a":["tuple",["m","n"]],"b":["tuple",["n"]],"c":["tuple",["n","n"]]')
        self.assertIs(type(read(raw)), Offer)
        # Equal below, by way of two labels that hold one value: the lower pair is named.
        self.assertEqual(read(changed(b'"m":2', b'"m":2,"a":["tuple",["b"]],"b":["tuple",["n","m"]]')).pointer, "/pool/b")

    def test_which_fault_is_named_first(self):
        two = lambda *pairs: read(self.both(*pairs))
        edge, target = (b'"e":["tuple",[]]', b'"e":["tuple",["z"]]'), (b'"g":"n"', b'"g":"z"')
        twice, declared = (b'"offered":["h"]', b'"offered":["h","h"]'), (b'"declarations":{}', b'"declarations":[]')
        case, handles = (b'"m":2', b'"m":2,"c":["case","option",2,0,"n"]'), (b'"offered":["h"]', b'"offered":["h","g"]')
        self.assertEqual(two(edge, target, twice, declared).reason, "a reference without an entry")
        self.assertEqual(two(target, twice, declared, case).reason, "a mapping without an entry")
        self.assertEqual(two(twice, declared, case).reason, "a handle offered twice")
        self.assertEqual(two(declared, case, handles).reason, "no declarations")
        self.assertEqual(two(case, handles).reason, "a case in the pool")
        # A fault of the document stands before every ground.
        self.assertEqual(two(edge, (b'"h":"t",', b'')).reason, "a reference without an entry")

    def both(self, *pairs):
        raw = GOOD
        for old, new in pairs:
            raw = changed(old, new, raw)
        return raw

    def test_the_grounds_of_the_frame(self):
        grant, handle = b'"category":"configuration","detail":"missing-required-grant"', b'"category":"admission","detail":"unadmitted-handle"'
        for old, new, report in (
            (b'"W":5,', b'', grant), (b',"C":0', b'', grant), (b'"W":5,"C":0', b'', grant), (b'"h":"t",', b'', handle),
            (b'"W":5', b'"W":0', None), (b'["d","s",1]', b'["d","s",0]', None),
            (b'["d","s",1]', b'["\xc3\xa9","s",' + b"9" * 5000 + b"]", None),
        ):
            with self.subTest(new=new[:20]):
                self.assertEqual(judge(read(changed(old, new)), *program(READ)), Enter() if report is None else line(report))
        self.assertEqual(judge(read(self.both((b'"C":0', b'"C":1'), (b'"h":"t",', b''), (b'"W":5,', b''))), *program(READ)), Several(2))
        zero = linked(changed(b'["d","s",1]', b'["d","s",0]'))
        report = b'"category":"configuration","detail":"selection-visit-out-of-range","selection":["d","s",0]'
        self.assertEqual(judge(read(zero), *program(READ)), line(report, "linked-exact"))

    def test_the_selected_place(self):
        more = (("f", ("q",), 0, (("a", ("let", 1, 2)), ("b", ("tuple", ())), ("c", ("local", "let", 0)))),)
        unknown = b'"category":"configuration","detail":"unknown-selected-occurrence","selection":["%s","%s",%d]'
        structural = b'"category":"admission","detail":"structural-selection","selection":["%s","%s",%d]'
        for d, s, visit, report in (
            (b"d", b"s", 1, None), (b"d", b"entry", 1, None), (b"f", b"b", 7, None), (b"d", b"x", 1, unknown), (b"x", b"s", 1, unknown),
            (b"x", b"entry", 1, unknown), (b"f", b"a", 1, structural), (b"f", b"entry", 1, structural),
        ):
            with self.subTest(place=(d, s)):
                raw = changed(b'["d","s",1]', b'["%s","%s",%d]' % (d, s, visit))
                self.assertEqual(judge(read(raw), *program(READ, more=more)), Enter())
                self.assertEqual(judge(read(linked(raw)), *program(READ, more=more)),
                                 Enter() if report is None else line(report % (d, s, visit), "linked-exact"))
        # Visit zero counts by itself.
        raw = linked(changed(b'["d","s",1]', b'["d","x",0]'))
        self.assertEqual(judge(read(raw), *program(READ)), Several(2))

    def test_forms_without_a_row(self):
        tuples = changed(b'"profile":"a2-pair"', b'"profile":"a2-tuple-pair"')
        pair = {"add": ("add", 1, 2), "sub": ("sub", 1, 2), "get": ("get", 1, 2), "length": ("length", 1), "case": ("case", "truth", "1", 1)}
        two = (("a", ("local", "param", 0)), ("b", ("literal", "n")))
        for word, node in pair.items():
            for raw, profile, lacks in ((GOOD, b"a2-pair", word == "case"), (tuples, b"a2-tuple-pair", True)):
                with self.subTest(word=word, profile=profile):
                    report = (b'"category":"profile","detail":"missing-operation-row","operations":[{"occurrence":{"definition":"z",'
                              b'"occurrence":"s","site":"z.s"},"operation":"%s"}],"profile":"%s","program":"P"' % (word.encode(), profile))
                    dead = (("z", (), 0, (("s", node), *two)),)
                    self.assertEqual(judge(read(raw), *program(READ, more=dead)), line(report) if lacks else Enter())
        for node, count in ((("case", "order", "2", 1), 1), (("case", "order", "3", 1), 2), (("case", "option", "2", 1), 2),
                            (("case", "truth", "1" * 5000, 1), 2), (("case", "maybe", "0", 1), 2)):
            with self.subTest(node=node[:2]):
                answer = judge(read(GOOD), *program(("s", node), *two[:1]))
                self.assertEqual(count, 1 if type(answer) is Report else answer.count)
        self.assertEqual(judge(read(tuples), *program(("s", pair["add"]), ("a", pair["length"]), ("b", ("tuple", ())))), Several(2))
        self.assertEqual(judge(read(GOOD), *program(("s", ("literal", "z")))),
                         Refusal("document", "a literal without an entry", None, "/program/definitions/d/sites/s/1"))

    def test_profiles_of_nobody_and_of_others(self):
        plain = changed(b'"t":["tuple",["x","x"]],"x":["tuple",["n","m"]],', b'', changed(b',"e":["tuple",[]]', b'', changed(b'"h":"t"', b'"h":"m"')))
        nobody = changed(b'"profile":"a2-pair"', b'"profile":"x"', plain)
        report = b'"category":"configuration","detail":"unknown-profile","profile":"x"'
        self.assertEqual(judge(read(nobody), *program(READ)), line(report))
        self.assertEqual(judge(read(nobody), *program(("s", ("length", 1)), ("a", ("local", "param", 0)))),
                         Refusal("document", "a form of another profile", None, "/program/definitions/d/sites/s/0"))
        self.assertEqual(read(changed(b'"profile":"a2-pair"', b'"profile":"x"')).reason, "an entry")
        for name in (b"b4-pair", b"a3b-pair"):
            raw = changed(b'"profile":"a2-pair"', b'"profile":"%s"' % name)
            self.assertEqual(read(raw), OtherRoute(name.decode()))
            self.assertEqual(receive(raw), PriorFailure(OtherRoute(name.decode())))

    def test_demands_that_one_reader_alone_makes(self):
        for name in ("admission", "admission_map", "build", "program"):
            old = dict(admission=b'"A"', admission_map=b'"M"', build=b'"C"', program=b'"P"')[name]
            self.assertEqual(read(changed(b'"%s":%s' % (name.encode(), old), b'"%s":7' % name.encode())).pointer, "/context/" + name)
        for name, old in (("canonical", b'"K"'), ("hash", b'"H"'), ("profile", b'"a2-pair"')):
            self.assertEqual(read(changed(b'"%s":%s' % (name.encode(), old), b'"%s":7' % name.encode())).pointer,
                             "/context/descriptors/" + name)
        self.assertEqual(read(changed(b'"subject":"0', b'"subject":"00')).pointer, "/subject")
        self.assertEqual(read(changed(b'["d","s",1]', b'[1,"s",1]')).pointer, "/selection/0")
        # Two faults in context: the same one is named in every process.
        self.assertEqual(read(self.both((b'"build":"C"', b'"build":7'), (b'"scope":"serial-root"', b'"scope":"x"'))).pointer, "/context/build")

    def test_names_and_values_that_differ_late(self):
        # Two spellings of one letter are two names, and a name may be empty.
        self.assertIs(type(read(changed(b'"m":2', '"m":2,"\u00e9":3,"e\u0301":4,"":5'.encode()))), Offer)
        long = b"1" + b"0" * 6000
        self.assertIs(type(read(changed(b'"m":2', b'"m":2,"a":%s1,"b":%s2' % (long, long)))), Offer)
        self.assertEqual(read(changed(b'"m":2', b'"m":2,"a":%s1,"b":%s1' % (long, long))).pointer, "/pool/b")
        # Two cases that differ in the number alone are two values. Then the first case is the fault.
        two = b'"m":2,"a":["case","option",2,0,"n"],"b":["case","option",2,1,"n"]'
        self.assertEqual((read(changed(b'"m":2', two)).reason, read(changed(b'"m":2', two)).pointer), ("a case in the pool", "/pool/a"))

    def test_the_whole_program_counts(self):
        dead = (("z", (), 0, (("s", ("literal", "z")),)),)
        self.assertEqual(judge(read(GOOD), *program(READ, more=dead)).pointer, "/program/definitions/z/sites/s/1")
        for choice, count in (("option", 2), ("order", 3), ("truth", 2)):
            for number in (count - 1, count):
                answer = judge(read(GOOD), *program(("s", ("case", choice, str(number), 1)), ("a", ("local", "param", 0))))
                self.assertIs(type(answer), Report if number < count else Several)
        three = self.both((b'"h":"t",', b''), (b'"W":5,', b''), (b'["d","s",1]', b'["d","s",0]'))
        self.assertEqual(judge(read(linked(three)), *program(READ)), Several(3))

    def test_every_other_edition_has_its_own_route(self):
        for name in ("b2-pair", "b3-pair", "b4-pair", "b8-pair", "b11-pair", "b13-pair", "a1-add-pair", "a3a-pair", "a3b-pair"):
            raw = changed(b'"profile":"a2-pair"', b'"profile":"%s"' % name.encode())
            # Members and shapes that only that edition has are no fault here.
            for more in (raw, changed(b'"grant":', b'"builtin_pool":[],"grant":', raw), changed(b'"no-external-interruption"', b'{"at":1}', raw)):
                self.assertEqual(read(more), OtherRoute(name))

    def test_blanks_at_every_place_and_every_cut(self):
        pieces = (b"[", b"1", b",", b"{", b'"a"', b":", b"[", b"]", b",", b'"b"', b":", b"{", b"}", b"}", b",", b"null", b"]")
        plain = scan(b"".join(pieces))
        for run in (b" ", b"\t", b"\r", b"   ", b"\r\t "):
            for place in range(len(pieces) + 1):
                self.assertEqual(scan(b"".join(pieces[:place]) + run + b"".join(pieces[place:])), plain)
            spread = run + run.join(pieces) + run
            self.assertEqual(scan(spread), plain)
            # Every shorter text stops at its end, unless only blanks were cut off.
            for size in range(len(spread) - len(run)):
                with self.assertRaises(_Stop) as stopped:
                    scan(spread[:size])
                self.assertEqual(stopped.exception.args[0].offset, size)

    def test_no_answer_has_a_truth_value(self):
        offer = read(GOOD)
        for answer in (offer, offer.validated, read(b"{}\n"), receive(b"{}\n"), OtherRoute("b2-pair"), Enter(), Report(b""), Several(2)):
            for ask in (bool, lambda x: not x, lambda x: x and 1, lambda x: any([x])):
                with self.assertRaises(TypeError):
                    ask(answer)
            self.assertEqual(answer, answer)

    def test_every_kind_of_answer_is_an_answer(self):
        # A dataclass added later has to be an Answer, or to be named here as something that no caller gets as an answer.
        data = {"Limits", "SubjectData", "ByteBinding", "BuildExport", "ExpectedPurchase", "PendingMismatchEvidence", "_EncodedAtom"}
        for module in (p2_verify, p2_receive):
            kinds = [c for c in vars(module).values() if isinstance(c, type) and c.__module__ == module.__name__ and is_dataclass(c)]
            self.assertTrue(kinds)
            for kind in kinds:
                if kind.__name__ not in data:
                    self.assertTrue(issubclass(kind, p2_verify.Answer), kind.__name__)
                    self.assertIs(kind.__bool__, p2_verify.Answer.__bool__, kind.__name__)

    def test_deep_and_wide_catalogues(self):
        # A chain of 20,000 tuples, the outermost first, and one tuple of 100,001 fields: no recursion, no stack of siblings.
        chain = b"".join(b'"x%d":["tuple",["x%d","n"]],' % (k, k - 1) for k in range(20_000, 0, -1)) + b'"x0":["tuple",["m"]],'
        self.assertIs(type(read(changed(b'"n":1,', b'"n":1,' + chain))), Offer)
        ring = changed(b'"x0":["tuple",["m"]]', b'"x0":["tuple",["x20000"]]', changed(b'"n":1,', b'"n":1,' + chain))
        self.assertEqual((read(ring).reason, read(ring).pointer), ("an entry that holds itself", "/pool/x0/1/0"))
        wide = b'"w":["tuple",[' + b",".join([b'"n"'] * 100_001) + b"]],"
        self.assertIs(type(read(changed(b'"n":1,', b'"n":1,' + wide))), Offer)


if __name__ == "__main__":
    unittest.main()
