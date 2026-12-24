"""change.py TREE : the change of the exit at the limit on open calls, each piece at one place of edition 4's tree after patch 8. Digests are filled by seal.py of last-lines-four"""
import sys, pathlib
T = pathlib.Path(sys.argv[1]) / "compiler/m2"
def put(f, *pairs):
    p = T / f; t = p.read_bytes().decode()
    for a, b in pairs: assert t.count(a) == 1, (f, t.count(a), a); t = t.replace(a, b)
    p.write_bytes(t.encode())
# 2-edition
put("editions/E4/EDITION.md",
 ("0 for every run that has a projection, whether it ends with a result, an unmatched call, a refusal or an interruption.", "0 for every run whose projection shows a result, an unmatched call, a refusal or an interruption that the start ordered."),
 ("Such a run is incomplete too, whatever its exit, and also if it breaks off", "Telling the limit there is enough, but the exit is that of any other limit. Such a run is incomplete too, whatever its exit, and also if it breaks off"),
 ("Exit 0 claims a whole answer except for those two stops. A short answer with that claim is a difference.", "Exit 0 claims a whole answer. A short answer with that claim is a difference, except for those two stops."),
 ("takes neither 0 nor 2 when the program can choose, except for the two compiled stops of E4-e.", "takes neither 0 nor 2 when the program can choose."))
put("editions/E4/WORDS.md",
 ("and the program says so outside the record if it can, except for the two stops of a compiled program in E4-e.", "and the program says so outside the record if it can. Two stops of a compiled program stand in the record too (E4-e)."))
# 3-compiler
put("runtime/a1.h", ("    bool controlled; /* the stop was predicted at the depth limit, or scheduled */\n", "    bool controlled; /* the stop was scheduled, or up to edition 3 predicted at the depth limit */\n"))
put("runtime/a1_runtime.c",
 ("            if (deep) { e.state=HOST; r->controlled=true; } else\n", """#ifdef LOOM_A4
            /* A limit of the build, so it ends with exit 3 (E4-e). For a stop that the schedule orders here prepare_stop has set `controlled`. */
            if (deep) e.state=HOST; else
#else
            if (deep) { e.state=HOST; r->controlled=true; } else
#endif
"""),
 ("""        r.fault="memory guard";
    }
""", """        r.fault="memory guard";
#ifdef LOOM_A4
        if (r.cause==stack_guard) r.fault=stack_guard;
#endif
    }
"""))
# 4-judges
put("a1_compare.py",
 ("REFUSES on the error stream. And with exit 0 an image can tell in the record that it met its bound on open calls, or had no room for a line.\"\"\"",
  "REFUSES on the error stream. And with exit 0 an image can tell in the record that it met its bound on open calls, or had no room for a line.\n    Ours has exit 3 and STACK_GUARD at that bound. resource_stop judges the other endings with 3, the memory guard among them.\"\"\""),
 ("    if code or not line or due.startswith(line+lf):\n", "    if code and (code,err)!=(3,STACK_GUARD) or not line or due.startswith(line+lf):\n"),
 ("def broke_off(row,k,out,err,code,reference):", 'STACK_GUARD=b"m1 child: stack guard\\r\\n"\n\ndef broke_off(row,k,out,err,code,reference):'))
put("development/broken_off_test.py",
 ('def compared(name, out, code, err, profile="a4-pair"):\n    """a1_compare.py\'s word,', 'def compared(name, out, code, err, profile="a4-pair", part="conclusion"):\n    """a1_compare.py\'s word,'),
 ('    return got.get("conclusion") or "no verdict"\n', '    return got.get(part) or "no verdict"\n'),
 ("    def test_a_refusal_for_another_reason(self):\n", '''    def test_the_bound_is_no_invalid_capture(self):
        """Our image ends with exit 3 there. a1_compare.py must know it, and not call the run it judged incomplete a mismatch in the row's comparison."""
        self.assertEqual([[compared(CALLS, FULL, code, err, part=part) for part in ("conclusion", "comparison", "invalid_capture")] for code, err in ((0, b""), (3, A.STACK_GUARD))], [[OPEN, OPEN, "no verdict"]] * 2)
        self.assertEqual(compared(CALLS, FULL, 3, b"m1 child: tea\\r\\n", part="comparison"), WRONG)

    def test_a_refusal_for_another_reason(self):
'''))
put("development/a4_ends.py",
 ("Two starts, hold-shl and spent-shl, meet no limit", "Three starts, hold-shl, spent-shl and calls-ordered, meet no limit"),
 ("The two quote bounds of a comparison", """calls-... call themselves in a sum without end, and their images have room for 64 open calls. The limit writes a stop, and exit 3 and `stack guard` on stderr say that it is the build's.
calls-ordered has a stop at `hold` with the same cause ordered at just that call, so exit 0. In calls-late the order is for its `commit`, which never comes. Their streams are the
evaluator's for the stop ordered there, with the start's own schedule in the lines.
The two quote bounds of a comparison"""),
 ("    yield start(\"report\",", '''    for name, after in (("calls", None), ("calls-ordered", "hold"), ("calls-late", "commit")):
        document = start(name, dict(s=["prim", "add", ["c", "k"]], c=["call", "d", ["u"]], k=["literal", "one"], u=["local", "d.x"]), "s", dict(x=5, one=1))
        if after:
            document["context"]["schedule"] = dict(selection=["d", "c", 64], after=after, cause="stack guard")
        yield document, "" if after == "hold" else "stack guard"
    yield start("report",'''),
 ('    ("every message names visit 1",', '''    ("the limit on open calls ends like an answer", ("m1_runtime.c", "            if (deep) e.state=HOST; else\\n", "            if (deep) { e.state=HOST; r->controlled=true; } else\\n"), "calls"),
    ("the limit on open calls has the other name", ("m1_runtime.c", "        if (r.cause==stack_guard) r.fault=stack_guard;\\n", ""), "calls"),
    ("a stop ordered at the limit counts as the limit", ("m1_runtime.c", "    if (here) { r->controlled=true; return true; }\\n", "    if (here) return true;\\n"), "calls-ordered"),
    ("any schedule makes the limit an answer", ("m1_runtime.c", "            if (deep) e.state=HOST; else\\n", "            if (deep) { e.state=HOST; r->controlled=!r->o->schedule; } else\\n"), "calls-late"),
    ("every message names visit 1",'''),
 ('        words = "loom limit: %s\\nm1 child: %s\\n" % (limit, limit.split(" at ")[0]) if limit else ""\n',
  '        words = "loom limit: %s\\nm1 child: %s\\n" % (limit, limit.split(" at ")[0]) if " at " in limit else "m1 child: %s\\n" % limit if limit else ""\n'),
 ('        if limit:\n            same = same and all(', '        if " at " in limit:\n            same = same and all('))
# 5-last-place
put("development/a1_hand.py", ('[(PROGRAM, step(13, "tail"), step(13))], "at-the-limit", None, 0, "", OTHER, {}),', '[(PROGRAM, step(13, "tail"), step(13))], "at-the-limit", None, 3, FAULT("stack guard"), OTHER, None),'))
p = T / "development/a4_ends.json"; t = p.read_text(); new = """"calls":{"ordinary":[3,130,"b67314ec28180cc3efb1c91737e488ba7c9117fa5bd973ce08e2cce944cb839a"],"linked-exact":[3,130,"fe87a398eb285ec48472ecfceb4fec337093b50d768bec0c5ad25896ae0da3a6"]},
"calls-ordered":{"ordinary":[0,130,"8452e0d94be0e37bb44f58897674d16143bbf7750bddbfed76d085b19ae8e114"],"linked-exact":[0,130,"bc41a8f70031014855a51315157a073ca397f55b8a77a4852843132434c9b0e0"]},
"calls-late":{"ordinary":[3,130,"3e1febc9ab54d6ac6c7d8152fefaae783b956d5c6e93284a872be656999e2bb8"],"linked-exact":[3,130,"213f4d742baaee7ac9f2f2bcf916244e7ee39482e7002271b922ff94e91e7e6a"]},
"""
assert t.count('"report":') == 1; p.write_text(t.replace('"report":', new + '"report":'))
