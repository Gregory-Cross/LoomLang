"""The offer of an E2 program, from its start to the pool and back. python -B a1_offer.py NEW_FOLDER

Hold the shared build and run slots and the memory cap. The starts are this file's own, not frozen rows. Each image is a
real bundle, compiled with the pinned compiler; its frames are not measured, so it is good for this test only. The expected
values follow from SPEC-P2 R3 sections 1 to 4, its page on the subject and E2 d by hand. They are not taken from a run. A twin is an image whose
runtime has an edited text. Each edit must occur once, and each twin must give its own values.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine")]
import a1_bundle
import a1_emit
import a2_subject
import calls
from c_forms import FLAGS, TOOLS, pinned

LIVE = ("pool_acquired", "pool_released_at_close", "blocks_allocated", "blocks_freed", "owners_acquired", "owners_released",
        "held_before_close", "held_by_walk", "evidence")


def tree(root="n0", parameters=("p",), **sites):
    return dict(parameters=list(parameters), root=root, sites=sites)


def start(pool, program=None, grant=None, handles=None, select=("d0", "n0", 1), name="OWN", profile="a2-tuple-pair"):
    return dict(admissions={"h": "o"} if handles is None else handles, batch="OWN",
                context=dict(admission="A0", admission_map="h=o", build="B0",
                             descriptors=dict(canonical="K0", hash="H0", profile=profile),
                             export="b", program=name, schedule="no-external-interruption", scope="serial-root"),
                declarations={}, grant=dict(W=9, C=0) if grant is None else grant, offered=["h"], pool=pool,
                program=dict(definitions=program or dict(d0=tree(n0=["literal", "k"])), entry="d0"), selection=list(select), start=name)


def raw(document):
    return a1_emit.written(document)


def offer(document, subject, observer="ordinary"):
    """The offer's bytes, written here. The catalogue may be malformed, and the subject may be that of another start."""
    body = {k: v for k, v in document.items() if k != "program"}
    return raw(dict(body, format="M2-offer-1", subject=subject, observer=observer))


def subject(document):
    return hashlib.sha256(a2_subject.record(document)).hexdigest()


def printed(document, observer="ordinary", available=(7, 0), sees=lambda label, path: True):
    """The last record of a run that returns its input, made here from the pool. The value is taken apart by recursion, which the
    runtime never does. `sees` is for a twin that leaves out some tuple."""
    pool, accesses = document["pool"], []

    def access(kind, label, **more):
        accesses.append(dict(more, access=kind, observer=observer, phase="Projection", reference=label))

    def text(label, path):
        value = pool[label]
        if type(value) is int:
            access("natural-payload", label)
            return str(value)
        if not sees(label, path):
            return ""
        access("construction-header", label)
        below = []
        for position, slot in enumerate(value[1], 1):
            access("construction-slot", label, position=position, obtained_reference=slot)
            below.append(text(slot, path + (position,)))
        return "⟨" + ",".join(below) + "⟩"

    root = document["admissions"][document["offered"][0]]
    result = pool[root] if type(pool[root]) is int else None
    whole = text(root, ())
    projection = dict(later_readable_state={}, public_actions=[], result=whole if result is None else result)
    if observer == "linked-exact":
        projection.update(available=list(available), selected_debit=[1, 0])
    return last(dict(batch="OWN", kind="public-projection", observer=observer, private_projection_accesses=accesses, projection=projection, start="OWN"))


def last(record):
    return ("last", json.dumps(record, ensure_ascii=False, separators=(",", ":"), sort_keys=True))


def account(blocks, slots, owners):
    held = blocks + slots
    return dict(zip(LIVE, (held, held, blocks, blocks, owners, owners, 0, 0, "ok")))


NONE = account(0, 0, 0)
T = lambda *labels: ["tuple", list(labels)]
# Written: q.b, then d0's c and a. The site numbers give a, c, b, and the sorted labels a, b, c.
ORDER = dict(q=tree(parameters=("u",), n0=["literal", "b"]),
             d0=tree(n2=["literal", "c"], n1=["literal", "a"], n0=["let", "n1", "n2"]))
ORDER_POOL = dict(w=T("u0"), u0=7, a=T("s", "s"), o=T("t", "k"), s=T("k"), t=T(), k=3, b=T("s", "k"), c=5)
SHARED = dict(o=T("x", "x"), x=T("a", "k"), a=1, k=2)  # SPEC-P2 R3's TI02 with other labels
CHAIN = {**{"x%d" % i: T("x%d" % (i - 1), "k") for i in range(50000, 1, -1)}, "x1": T("k", "k"), "k": 0}
CHAIN = {"o" if n == "x50000" else n: v for n, v in CHAIN.items()}
WIDE = dict(o=T(*["k"] * 100001), k=0)

RETURN = dict(d0=tree(n0=["local", "d0.p"]))
back = lambda pool, **more: start(pool, RETURN, **more)
PAIR = back(dict(o=T("x", "y"), x=2, y=5))
# By hand, not from `printed`.
BY_HAND = ('{"batch":"OWN","kind":"public-projection","observer":"ordinary","private_projection_accesses":['
           '{"access":"construction-header","observer":"ordinary","phase":"Projection","reference":"o"},'
           '{"access":"construction-slot","observer":"ordinary","obtained_reference":"x","phase":"Projection","position":1,"reference":"o"},'
           '{"access":"natural-payload","observer":"ordinary","phase":"Projection","reference":"x"},'
           '{"access":"construction-slot","observer":"ordinary","obtained_reference":"y","phase":"Projection","position":2,"reference":"o"},'
           '{"access":"natural-payload","observer":"ordinary","phase":"Projection","reference":"y"}],'
           '"projection":{"later_readable_state":{},"public_actions":[],"result":"⟨2,5⟩"},"start":"OWN"}')
MIXED = back({"o": T("e", "", "p", "e", "k"), "e": T(), "": 0, "p": T("k", "e"), "k": 12})
PATH = back({**{"x%d" % i: T("x%d" % (i - 1)) for i in range(1, 10000)}, "x0": 0, "o": T("x9999")})
CUT = last(dict(batch="OWN", kind="public-projection", observer="ordinary", private_projection_accesses=[], start="OWN",
                projection=dict(later_readable_state={}, public_actions=[], stop=dict(axis="work"))))
UNPRINTED = ("unprinted",)  # the records before the projection, and no projection
over = lambda limit: "m1 child: projection %s\n" % limit
# name, start, exit, stderr of the child, live record, result or report
RUNS = [
    ("print a pair", PAIR, 0, "", account(3, 2, 2), ("last", BY_HAND)),
    ("print a shared child at both slots", back(SHARED), 0, "", account(4, 4, 2), None),
    ("print the empty tuple", back(dict(o=T(), k=1)), 0, "", account(1, 0, 2), None),
    ("print empty tuples, an empty name and naturals", MIXED, 0, "", account(5, 7, 2), None),
    ("print a natural of 20,000 digits in a tuple", back(dict(o=T("k"), k=10 ** 19999)), 0, "", account(2, 1, 2), None),
    ("print a path of 10,000 tuples", PATH, 0, "", account(10001, 10000, 2), None),
    ("print 100,001 slots", back(WIDE), 3, over("bytes"), account(2, 100001, 2), UNPRINTED),
    ("a tuple returned too late", back(SHARED, grant=dict(W=1, C=0)), 0, "", account(4, 4, 1), CUT),
    ("natural", start(dict(o=4, k=6)), 0, "", account(2, 0, 2), 6),
    ("shared child", start(SHARED), 0, "", account(4, 4, 2), 2),
    ("order", start(ORDER_POOL, ORDER, dict(W=3, C=0)), 0, "", account(7, 7, 3), 5),
    ("empty tuple, unused parts", start(dict(z=T("o", "o"), o=T(), k=1, y=2)), 0, "", account(2, 0, 2), 1),
    ("order of slots is content", start(dict(o=T("k", "j"), v=T("j", "k"), k=1, j=2)), 0, "", account(3, 2, 2), 1),
    ("chain of 50,000", start(CHAIN, grant=dict(W=2, C=0)), 0, "", account(50001, 100000, 2), 0),
    ("a literal of 20,000 digits", start(dict(o=4, k=10 ** 19999)), 0, "", account(2, 0, 2), 10 ** 19999),
    ("100,001 slots", start(WIDE, grant=dict(W=2, C=0)), 0, "", account(2, 100001, 2), 0),
]
FLAT = '{"batch":"OWN","kind":"pre-entry","observer":"ordinary","report":{%s},"start":"OWN"}\n'
ROW = ('"category":"profile","detail":"missing-operation-row","operations":[{"occurrence":{"definition":"%s","occurrence":"%s",'
       '"site":"%s.%s"},"operation":"%s"}],"profile":"a2-tuple-pair","program":"OWN"')
COUNT = "m1 child: the start has %d pre-entry faults; the pages fix no order among them, so no report is defined\n"
OK = dict(o=4, k=6)
READ = ["local", "d0.p"]


def lacks(definition, site, operation):
    return FLAT % (ROW % (definition, site, definition, site, operation))


CASE = dict(d0=tree(n0=T("n1"), n1=["case", "truth", 0, "n2"], n2=READ))
DEAD = dict(d0=tree(n0=READ), z=tree(parameters=(), n0=["get", "n1", "n2"], n1=["literal", "o"], n2=["literal", "k"]))
GROUNDS = [
    ("no mapping", start(OK, handles=dict(g="o")), 0, "", NONE, FLAT % '"category":"admission","detail":"unadmitted-handle"'),
    ("no C", start(OK, grant=dict(W=1)), 0, "", NONE, FLAT % '"category":"configuration","detail":"missing-required-grant"'),
    ("no W, no C", start(OK, grant={}), 0, "", NONE, FLAT % '"category":"configuration","detail":"missing-required-grant"'),
    ("no mapping, no C", start(OK, handles={}, grant=dict(W=1)), 2, COUNT % 2, NONE, ""),
    ("case under a tuple", start(OK, CASE), 0, "", NONE, lacks("d0", "n1", "case")),
    ("the same, no mapping", start(OK, CASE, handles={}), 2, COUNT % 2, NONE, ""),
    ("get in dead code", start(OK, DEAD), 0, "", NONE, lacks("z", "n0", "get")),
    ("length", start(OK, dict(d0=tree(n0=["length", "n1"], n1=READ))), 0, "", NONE, lacks("d0", "n0", "length")),
    ("add", start(OK, dict(d0=tree(n0=["add", "n1", "n2"], n1=READ, n2=READ))), 0, "", NONE, lacks("d0", "n0", "add")),
    ("sub", start(OK, dict(d0=tree(n0=["sub", "n1", "n2"], n1=READ, n2=READ))), 0, "", NONE, lacks("d0", "n0", "sub")),
    ("order 2 of 3", start(OK, dict(d0=tree(n0=["case", "order", 2, "n1"], n1=READ))), 0, "", NONE, lacks("d0", "n0", "case")),
    ("order 3 of 3", start(OK, dict(d0=tree(n0=["case", "order", 3, "n1"], n1=READ))), 2, COUNT % 2, NONE, ""),
    ("no such choice", start(OK, dict(d0=tree(n0=["case", "maybe", 0, "n1"], n1=READ))), 2, COUNT % 2, NONE, ""),
]
CATALOGUE = [
    ("two equal naturals", dict(OK, j=6), "two entries hold one value"),
    ("two empty tuples", dict(OK, i=T(), j=T()), "two entries hold one value"),
    ("two equal tuples", dict(OK, i=T("o", "k"), j=T("o", "k")), "two entries hold one value"),
    ("unused missing slot", dict(OK, i=T("o", "none")), "a slot names no entry"),
    ("itself", dict(OK, i=T("k", "i")), "an entry contains itself"),
    ("two in a ring", dict(OK, i=T("j"), j=T("i")), "an entry contains itself"),
    ("a ring below", dict(OK, a=T("i"), i=T("k", "j"), j=T("k", "i")), "an entry contains itself"),
    ("no literal", dict(o=4), "a literal names no entry"),
    ("no target", dict(k=6), "a handle names no entry"),
]
ENVELOPE = "m1 child: invalid M1-offer-1 envelope\n"
# name, change of the offer's bytes, its text or None for a good run
SPACED = [
    ("blanks between tokens", (b'"pool":{"o":["tuple",["x","x"]]', b' "pool" :\t{ "o" : [ "tuple" ,\r[ "x" , "x" ] ]'), None),
    ("blanks around the root", None, None),
    ("last three members turned", "turn", None),
    ("blank inside a label", (b'"x":["tuple"', b'"x ":["tuple"'), "m1 child: catalogue: a slot names no entry\n"),
    ("escaped label", (b'"x":["tuple"', b'"\\u0078":["tuple"'), ENVELOPE),
    ("label twice", (b'"a":1', b'"a":1,"a":3'), "m1 child: catalogue: a label occurs twice\n"),
    ("handle twice", (b'{"h":"o"}', b'{"h":"o","h":"o"}'), "m1 child: catalogue: a handle occurs twice\n"),
    ("leading zero", (b'"a":1', b'"a":01'), ENVELOPE),
    ("fraction", (b'"a":1', b'"a":1.0'), ENVELOPE),
    ("sign", (b'"a":1', b'"a":-1'), ENVELOPE),
    ("a case entry", (b'"a":1', b'"a":["case","option",0,0,"k"]'), ENVELOPE),
    ("a bare list", (b'"a":1', b'"a":["k"]'), ENVELOPE),
    ("a comma too many", (b'["x","x"]', b'["x","x",]'), ENVELOPE),
    ("a declaration", (b'"declarations":{}', b'"declarations":{"o":4}'), ENVELOPE),
    ("a list of declarations", (b'"declarations":{}', b'"declarations":[]'), ENVELOPE),
    ("a reading", (b'"declarations":{}', b'"declarations":{},"reading":"metered"'), ENVELOPE),
    ("an unknown member", (b'"declarations":{}', b'"declarations":{},"labels":{}'), ENVELOPE),
    ("a missing member", (b'"declarations":{},', b''), ENVELOPE),
    ("another scope", (b'serial-root', b'serial-tree'), "m1 child: image or offer\n"),
    ("another export", (b'"export":"b"', b'"export":"c"'), "m1 child: image or offer\n"),
    ("two frames", (b'"declarations":{},', b'"declarations":\n{},'), "m1 child: expected one nonempty JSON frame followed by LF and EOF\n"),
]
SHORT = ("m1 child: memory guard\n", 3)
FAIL_ALLOCATION = ("    if (slots>(PTRDIFF_MAX", "    static size_t left=%d; if (!left--) return NULL;\n    if (slots>(PTRDIFF_MAX")
FAIL_STAGED = ("    b->pool=true; b->state=LIVE;",
               "    static size_t left=%d; if (!left--) { discard(r,b); r->resource=\"memory guard\"; return false; }\n    b->pool=true; b->state=LIVE;")
TRACE = [("    c->made[i]=b; r->pool", '    fprintf(stderr,"made %s\\n",b->id.pool);\n    c->made[i]=b; r->pool'),
         ("    m1_nat_clear(&b->n);\n    live_freed();", '    if (b->id.pool) fprintf(stderr,"freed %s\\n",b->id.pool);\n    m1_nat_clear(&b->n);\n    live_freed();')]
lines = lambda verb, names: "".join("%s %s\n" % (verb, n) for n in names)
COLLIDE = [("static size_t text_hash(const char *s) {\n", "static size_t text_hash(const char *s) {\n    if (*s) return 7;\n"),
           ("    size_t h=e->arity;\n", "    if (e) return 7;\n    size_t h=e->arity;\n")]


def owed(blocks, drops):
    return dict(zip(LIVE, (drops, drops, blocks, blocks, 0, 0, 0, 0, "ok")))


by_name = {r[0]: r for r in RUNS}
O = by_name["order"]
S = by_name["shared child"]
P = by_name["print a pair"]
Q = by_name["print a shared child at both slots"]
size = lambda row: len((row[5] or printed(row[1]))[1].encode("utf-8")) + 1  # with the LF
BYTES = lambda n: [("m1_records.c", "#define A1_PROJECTION_BYTES A1_RECORD_BYTES", "#define A1_PROJECTION_BYTES %d" % n)]
WALK = lambda name, n: [("m1_records.c", "#define A1_PROJECTION_%s walk_limit()" % name, "#define A1_PROJECTION_%s %d" % (name, n))]
SEEN = ("m1_records.c", "    if (b) walk_value(l,&text,r,b);", "    %s\n    if (b) walk_value(l,&text,r,b);")
# name, edits, the row it changes, exit, stderr, live record, result
TWINS = [
    ("the record just fits", BYTES(size(P)), P, 0, "", P[4], P[5]),
    ("one byte too many", BYTES(size(P) - 1), P, 3, over("bytes"), P[4], UNPRINTED),
    ("no room for the first access", BYTES(100), P, 3, over("bytes"), P[4], UNPRINTED),
    ("13 accesses of 13", WALK("ACCESSES", 13), Q, 0, "", Q[4], printed(Q[1])),
    ("13 accesses of 12", WALK("ACCESSES", 12), Q, 3, over("accesses"), Q[4], UNPRINTED),
    ("two open tuples of 2", WALK("DEPTH", 2), Q, 0, "", Q[4], printed(Q[1])),
    ("two open tuples of 1", WALK("DEPTH", 1), Q, 3, over("depth"), Q[4], UNPRINTED),
    ("the walk's default at 87 bytes", BYTES(size(P)) + [("m1_records.c", "    size_t depth=0,capacity=0,", "    fprintf(stderr,\"walk %zu\\n\",walk_limit());\n    size_t depth=0,capacity=0,")],
     P, 0, "walk %d\n" % 2 ** (size(P) // 87).bit_length(), P[4], P[5]),
    ("no storage for the path", [("m1_records.c", "cursor *p=realloc(open,more*sizeof *open);", "cursor *p=NULL; (void)more;")], P, 3,
     "m1 child: record storage\n", P[4], UNPRINTED),
    ("a shared tuple printed once", [("m1_records.c", "        if (accesses==most)", "        static const block *seen;\n        if (v && v==seen) { v=NULL; continue; }\n        if (v && v->kind==A1_TUPLE && depth) seen=v;\n        if (accesses==most)")],
     Q, 0, "", Q[4], printed(Q[1], sees=lambda label, path: path != (2,))),
    ("a dead child", [(*SEEN[:2], SEEN[2] % "b->slot[0]->state=DYING;")], P, 2, "m1 child: dead block pool x in slot 0 of pool o, project\n", None, UNPRINTED),
    ("a hole", [(*SEEN[:2], SEEN[2] % "b->slot[1]=NULL;")], P, 2, "m1 child: no block in slot 1 of pool o, project\n", None, UNPRINTED),
    ("a case", [(*SEEN[:2], SEEN[2] % "b->slot[1]->kind=A1_CASE;")], P, 2, "m1 child: case projection is not in this image\n", None, UNPRINTED),
    ("traced", TRACE, O, 0, lines("made", "tkosbca") + lines("freed", "acbsokt"), O[4], 5),
    ("literals by number", [*TRACE, ("c->literal+i)) return fail(r,\"catalogue: a literal", "c->literal+r->im->written_count-1-i)) return fail(r,\"catalogue: a literal"),
                            ("r->literals[r->im->written[i]]=", "r->literals[r->im->written[r->im->written_count-1-i]]=")],
     O, 0, lines("made", "tkosacb") + lines("freed", "bcasokt"), O[4], 5),
    ("dropped forward", [*TRACE, ("for (size_t i=r->registered;i-->0;)", "for (size_t i=0;i<r->registered;++i)")],
     O, 0, lines("made", "tkosbca") + lines("freed", "tobcksa"), O[4], 5),
    ("literals before the offered root", [*TRACE, ("    if (!descend(r,c,c->offered,MADE)) return false;\n    r->input", "    r->input"),
                                          ("    return name_numerals(r);\n}\n#endif\n/* Enter a run", "    if (!descend(r,c,c->offered,MADE)) return false;\n    r->input=c->made[c->offered];\n    return name_numerals(r);\n}\n#endif\n/* Enter a run")],
     O, 0, lines("made", "ksbcato") + lines("freed", "otacbsk"), O[4], 5),
    ("every entry gets a block", [("    if (!descend(r,c,c->offered,MADE)) return false;", "    for (size_t i=0;i<r->o->pool_count;++i) if (!descend(r,c,i,MADE)) return false;")],
     O, 0, "", account(9, 8, 3), 5),
    ("one drop too few for a slot", [("++b->slot[j]->refs; live_pool_acquire(); }", "++b->slot[j]->refs; }")],
     S, 0, "", dict(account(4, 4, 2), pool_acquired=4, pool_released_at_close=4, evidence="negative-balance"), 2),
    ("all hashes equal", COLLIDE, S, 0, "", S[4], 2),
    ("equal hashes, no comparison", [*COLLIDE, ("    if (a->decimal || b->decimal) return a->decimal && b->decimal && !strcmp(a->decimal,b->decimal);", "    if (a->decimal && b->decimal) return true;")],
     S, 2, "m1 child: catalogue: two entries hold one value\n", NONE, ""),
    ("no storage for the checks", [("    c->made=calloc(n+1,sizeof(block *));\n", "    c->made=NULL;\n")], S, SHORT[1], SHORT[0], NONE, ""),
    *(("no storage for block %d" % (k + 1), [(FAIL_ALLOCATION[0], FAIL_ALLOCATION[1] % k)], S, SHORT[1], SHORT[0], owed(k, d), "")
      for k, d in enumerate((0, 1, 2, 5))),
    *(("block %d stopped before publication" % (k + 1), [(FAIL_STAGED[0], FAIL_STAGED[1] % k)], S, SHORT[1], SHORT[0],
       dict(owed(k + 1, d)), "") for k, d in enumerate((0, 1, 2, 5))),
]
# name, start or its bytes, the reason
EMITTER = [
    ("escape", raw(start(OK)).replace(b'"k":6', b'"\\u006b":6'), "E2 escaped string"),
    ("leading zero", raw(start(OK)).replace(b'"k":6', b'"k":06'), None),
    ("minus zero", raw(start(OK)).replace(b'"k":6', b'"k":-0'), "E2 numeral"),
    ("fraction", raw(start(OK)).replace(b'"k":6', b'"k":6.0'), "E2 number 6.0"),
    ("member twice", raw(start(OK)).replace(b'"k":6', b'"k":6,"k":7'), "duplicate key"),
    ("a reading", dict(start(OK), reading="metered"), "E2 members"),
    ("no pool", {k: v for k, v in start(OK).items() if k != "pool"}, "E2 members"),
    ("list of declarations", dict(start(OK), declarations=[]), "E2 declarations"),
    ("two handles", dict(start(OK), offered=["h", "g"]), "E2 one offered handle"),
    ("prim", start(OK, dict(d0=tree(n0=["prim", "add", ["n1", "n2"]], n1=READ, n2=READ))), "Subject site kind"),
    ("none", start(OK, dict(d0=tree(n0=["none", "n1"], n1=READ))), "Subject site kind"),
    ("get of one", start(OK, dict(d0=tree(n0=["get", "n1"], n1=READ))), "Read E2 form"),
    ("a dangling child", start(OK, dict(d0=tree(n0=T("n1")))), "Subject child"),
    ("one child twice", start(OK, dict(d0=tree(n0=T("n1", "n1"), n1=READ))), "Subject repeated site"),
    ("a literal without an entry", start(dict(o=4)), "Subject reference k"),
    ("a slot without an entry", start(dict(o=4, k=T("o", "none"))), "Subject reference none"),
    ("a case in the pool", start(dict(OK, z=["case", "option", 0, 0, "k"])), "Subject pool value"),
    ("a local out of scope", start(OK, dict(d0=tree(n0=["let", "n1", "n2"], n1=["local", "d0.n0"], n2=READ))), "Subject binder of a local"),
    ("a bad case payload", start(OK, dict(d0=tree(n0=["case", "truth", 0, "n9"]))), "Subject child"),
    ("empty call", start(OK, dict(d0=tree(n0=["call", "z", []]), z=tree(parameters=(), n0=["literal", "k"]))), "Subject call arity"),
    ("wrong arity", start(OK, dict(d0=tree(n0=["call", "z", ["n1"]], n1=READ), z=tree(parameters=("a", "b"), n0=["literal", "k"]))), "Subject call arity"),
    ("entry with two", start(OK, dict(d0=tree(parameters=("p", "q"), n0=READ))), "Read unary definition"),
    ("a tuple entry on b2-pair", start(dict(o=T(), k=6), profile="b2-pair"), "pool value outside A-1"),
]


# SUBJECT-RECORD.md of SPEC-P2 R3 has these two records, made by hand there: the start and the bytes.
def page(program, pool):
    d = start(pool, dict(d=program), handles=dict(h="n"), name="P", profile="a2-pair")
    d["program"]["entry"] = "d"
    d["context"].update(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K", hash="H", profile="a2-pair"))
    return d


END = "A7:a2-pairA1:BL3:L2:A9:canonicalA1:KL2:A4:hashA1:HL2:A7:profileA7:a2-pairL2:A1:AA1:ML1:L2:A1:hA1:n"
PAGE = [
    (page(tree("s", s=["local", "d.p"]), dict(n=5)),
     "L9:A4:P2-1A65:L3:A1:PA1:0L1:L4:A1:dL1:A1:pA1:0L1:L2:A1:sL3:A5:localA5:paramA1:0L0:L0:" + END),
    (page(tree("s", s=T("u", "v"), u=["literal", "t"], v=["literal", "t"]), dict(t=T("n", "n"), n=5)),
     "L9:A4:P2-1A112:L3:A1:PA1:0L1:L4:A1:dL1:A1:pA1:0L3:L2:A1:sL2:A5:tupleL2:A1:1A1:2L2:A1:uL2:A7:literalA1:tL2:A1:vL2:A7:literal"
     "A1:tL2:L3:A1:0A1:1A1:tL3:A1:0A1:2A1:tL2:L2:A1:tL2:A5:tupleL2:A1:nA1:nL2:A1:nL2:A7:naturalA1:5" + END),
]
# Every site kind, with the entry written second and no site in the order of the tree. The list below is resolved by hand.
MIXED = start(dict(z=9, t=T("s", "s", "k"), e=T(), s=T("e"), k=3, o=4), dict(
    q=tree("m", ("u", "v"), a=["local", "q.v"], m=T("b", "a"), b=["literal", "t"]),
    d0=tree(n9=["local", "d0.n0"], n0=["let", "n1", "n2"], n2=["call", "q", ["n9", "n3"]], n3=["get", "n5", "n4"], n4=["literal", "k"],
            n5=READ, n1=["case", "order", 2, "n6"], n6=["sub", "n7", "n8"], n7=["length", "na"], n8=["add", "nb", "nc"], na=READ,
            nb=["literal", "k"], nc=READ)), handles=dict(h="o", g="z"))
MIXED_TREE = ["OWN", 1, [
    ["q", ["u", "v"], 1, [["a", ["local", "param", 1]], ["m", ["tuple", [2, 0]]], ["b", ["literal", "t"]]]],
    ["d0", ["p"], 1, [["n9", ["local", "let", 1]], ["n0", ["let", 6, 2]], ["n2", ["call", 0, [0, 3]]], ["n3", ["get", 5, 4]],
                      ["n4", ["literal", "k"]], ["n5", ["local", "param", 0]], ["n1", ["case", "order", 2, 7]], ["n6", ["sub", 8, 9]],
                      ["n7", ["length", 10]], ["n8", ["add", 11, 12]], ["na", ["local", "param", 0]], ["nb", ["literal", "k"]],
                      ["nc", ["local", "param", 0]]]]]]
MIXED_REST = [[[0, 2, "t"], [1, 4, "k"], [1, 11, "k"]],
              [["t", ["tuple", ["s", "s", "k"]]], ["e", ["tuple", []]], ["s", ["tuple", ["e"]]], ["k", ["natural", 3]]],
              "a2-tuple-pair", "B0", [["canonical", "K0"], ["hash", "H0"], ["profile", "a2-tuple-pair"]], ["A0", "h=o"],
              [["h", "o"], ["g", "z"]]]


def framed(x):
    """The page's framing, written a second time."""
    if isinstance(x, list):
        return "L%d:" % len(x) + "".join(framed(y) for y in x)
    return "A%d:%s" % (len(str(x).encode()), x)


def subjects():
    """The record against bytes made by hand, and what it must and must not depend on."""
    rows = []
    for i, (document, text) in enumerate(PAGE, 1):
        rows.append(dict(case="record: the page's example %d" % i, ok=a2_subject.record(json.loads(raw(document))) == text.encode()))
    rows.append(dict(case="record: every site kind", ok=a2_subject.record(MIXED) == framed(["P2-1", framed(MIXED_TREE), *MIXED_REST]).encode()))
    literal = start(dict(o=4, t=T("a", "b"), a=1, b=2, y=T("a"), w=8), dict(d0=tree(n0=["literal", "t"])))
    pool = literal["pool"]
    for name, other, same in [
        ("a digit below a literal", dict(literal, pool=dict(pool, a=3)), False),
        ("two slots exchanged", dict(literal, pool=dict(pool, t=T("b", "a"))), False),
        ("one slot twice", dict(literal, pool=dict(pool, t=T("a", "a"))), False),
        ("the admission map", dict(literal, admissions=dict(h="w")), False),
        ("the build", dict(literal, context=dict(literal["context"], build="B1")), False),
        ("the program's name", dict(literal, context=dict(literal["context"], program="NWO")), False),
        ("an entry that no literal reaches", dict(literal, pool=dict(pool, y=T("b"), w=7, o=5)), True),
        ("the grant and the selection", dict(literal, grant=dict(W=1, C=0), selection=["d0", "n0", 2]), True),
    ]:
        rows.append(dict(case="subject: " + name, ok=(subject(other) == subject(literal)) == same))
    return rows


def starts_in(x):
    """Every start in a decoded JSON file."""
    if isinstance(x, dict):
        if isinstance(x.get("context"), dict) and "program" in x:
            yield x
        x = list(x.values())
    if isinstance(x, list):
        for y in x:
            yield from starts_in(y)


def refusal(f, *args):
    try:
        f(*args)
    except Exception as e:
        return str(e)
    return "accepted"


def editions():
    """The edition of a start, and that no start of E3 gets an offer, an image or a record as long as its own record isn't written."""
    root = a1_emit.ROOT / "editions"
    pins = {name: hashlib.sha256((root / name / "descriptor.json").read_bytes()).hexdigest() for name in ("E1", "E2", "E3")}
    rows = [dict(case="the edition of " + str(profile), ok=a2_subject.edition_name(profile) == name and a1_emit.edition(profile) == pins[name])
            for profile, name in ((None, "E1"), ("a1-add-pair", "E1"), ("a2-pair", "E1"), ("a2-tuple-pair", "E2"), ("a3a-pair", "E3"), ("a3b-pair", "E3"))]
    found = [s for p in sorted((root / "E3").rglob("*.json")) for s in starts_in(json.loads(p.read_bytes()))]
    # A small program that the A-1 route and the E2 route could both print. So only its profile can stop it.
    found.append(start(dict(k=3), dict(d0=tree(n0=["literal", "k"])), profile="a3a-pair"))
    for name, reason, f in (
        ("offer", "E3 subject record", lambda s: a1_emit.prepare(raw(s), "ordinary")),
        ("production image", "E3 subject record", lambda s: a1_emit.emit(raw(s), "production")),
        ("development image", "E3 subject record", lambda s: a1_emit.emit(raw(s), "development")),
        ("image without the first emitter", "E3 subject record", lambda s: calls.emit(raw(s), "production")),
        ("captured image", "E3 subject record", lambda s: calls.emit_with_capture(raw(s), "production", print)),
        ("record", "Subject version for edition E3", a2_subject.record)):
        seen = sorted({refusal(f, s) for s in found})
        rows.append(dict(case="E3 gets no " + name, ok=len(found) == 239 and seen == [reason], seen=seen[:3], starts=len(found)))
    rows.append(dict(case="E3 goes to calls.py", ok=all(a1_emit.uses_calls(s) for s in found)))
    return rows


def emitter():
    """What the emitter writes, against bytes written here, and what it refuses."""
    rows = subjects() + editions()
    d = start(ORDER_POOL, ORDER)
    record, wire, meta = a1_emit.prepare(raw(d), "linked-exact")
    tail = ',"format":"M2-offer-1","subject":"%s","observer":"linked-exact"}\n' % subject(d)
    head = raw({k: v for k, v in d.items() if k != "program"}).decode()[:-2]
    rows.append(dict(case="offer bytes", ok=wire.decode() == head + tail and wire == offer(d, subject(d), "linked-exact")
                     and record == a2_subject.record(d) and meta["key"] == "OWN/OWN"))
    text, made = a1_emit.emit(raw(d), "production")
    rows.append(dict(case="written literals", ok=b"static const size_t written[]={4,2,1,0};" in text and made["flags"][2:] == ["-DLOOM_A2"]
                     and made["subject"] == subject(d) and made["descriptor"] == a1_emit.edition("a2-tuple-pair")))
    # The P2 capture reads the same start. Its product must be the emitter's own, and it reads no form that only E2 has.
    seen = []
    again = calls.emit_with_capture(raw(d), "production", seen.append)
    rows.append(dict(case="the capture changes nothing", ok=again == (text, made) and [c.start for c in seen] == [raw(d)]))
    for site in (T("n1", "n2"), ["get", "n1", "n2"]):
        other = start(ORDER_POOL, dict(ORDER, zz=tree(n0=site, n1=["local", "zz.p"], n2=["local", "zz.p"])))
        try:
            reason = calls.emit_with_capture(raw(other), "production", seen.append)
        except ValueError as e:
            reason = str(e)
        rows.append(dict(case="the capture refuses " + site[0], ok=reason in ("Read P2 empty tuple", "unsupported capture form")
                         and len(seen) == 1, seen=str(reason)[:80]))
    for name, document, reason in EMITTER:
        data = document if isinstance(document, bytes) else raw(document)
        try:
            a1_emit.prepare(data, "ordinary")
            a1_emit.emit(data, "production")
            seen = "accepted"
        except (ValueError, KeyError) as e:
            seen = str(e)
        rows.append(dict(case="refused: " + name, ok=seen == reason if reason else seen != "accepted", seen=seen))
    return rows


def child(program, wire):
    """One raw run, with the ready pipe and the live channel."""
    import msvcrt
    from live_channel import Channel
    channel = Channel()
    env = dict(SystemRoot=os.environ["SystemRoot"], WINDIR=os.environ["SystemRoot"])
    reading, writing = os.pipe()
    handle = msvcrt.get_osfhandle(writing)
    os.set_handle_inheritable(handle, True)
    env["LOOM_M1_READY"] = str(handle)
    info = subprocess.STARTUPINFO()
    info.lpAttributeList = {"handle_list": [handle, channel.open(env)]}
    channel.deadline = time.monotonic() + 60
    with subprocess.Popen([str(program)], cwd=Path(program).parent, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          startupinfo=info, env=env, close_fds=True) as p:
        os.close(writing)
        channel.sent()
        channel.start()
        try:
            with os.fdopen(reading, "rb", buffering=0) as ready:
                assert ready.read(2) == b"R", "ready"
            out, err = p.communicate(wire, timeout=60)
        finally:
            if p.poll() is None:
                p.kill()
                p.wait()
            channel.observed_exit()
            channel.finish({"terminal_exit": p.returncode})
    return p.returncode, out.decode("utf-8"), err.decode("utf-8").replace("\r\n", "\n"), json.loads(bytes(channel.prefix) or b"{}")


def workshop(out):
    """The functions that build an image under `out` and judge a run of it."""
    if not pinned():
        raise SystemExit("the pinned compiler changed")
    gcc, lock, objects = TOOLS[0][0], threading.Lock(), {}

    def compiled(units, name):
        """The object of one unit. Equal unit and headers give one object for all images."""
        headers = b"".join(units[h] for h in sorted(units) if h.endswith(".h"))
        key = hashlib.sha256(units[name] + headers).hexdigest()[:20]
        with lock:
            mine = key not in objects
            event = objects.setdefault(key, threading.Event())
        folder = out / "objects" / key
        if not mine:
            event.wait()
        else:
            folder.mkdir(parents=True)
            for n, b in units.items():
                if n == name or n.endswith(".h"):
                    (folder / n).write_bytes(b)
            made = subprocess.run([str(gcc), *FLAGS, "-c", name, "-o", "unit.o"], cwd=folder, capture_output=True, text=True, timeout=120)
            event.failed = made.stderr if made.returncode else ""
            event.set()
        if event.failed:
            raise SystemExit("%s: %s" % (name, event.failed[-2500:]))
        return folder / "unit.o"

    def build(name, document, mode, edits):
        units, _ = a1_bundle.bundle(raw(document), mode, None, 160 if mode == "development" else 0)
        for *unit, old, new in edits:
            unit = unit[0] if unit else "m1_runtime.c"
            text = units[unit].decode("utf-8")
            if text.count(old) != 1:
                raise SystemExit("%s: found %d times: %r" % (name, text.count(old), old[:90]))
            units[unit] = text.replace(old, new).encode("utf-8")
        program = out / (hashlib.sha256(name.encode()).hexdigest()[:12] + "-" + mode + ".exe")
        made = subprocess.run([str(gcc), *(str(compiled(units, n)) for n in sorted(units) if n.endswith(".c")), "-o", str(program)],
                              capture_output=True, text=True, timeout=120)
        if made.returncode:
            raise SystemExit("%s: %s" % (name, made.stderr[-2500:]))
        return program

    def judge(name, program, wire, code, err, live, result):
        begun = time.perf_counter()
        got, text, error, record = child(program, wire)
        differ = {}
        if got != code:
            differ["exit"] = [code, got]
        if error != err:
            differ["stderr"] = [err[-300:], error[-300:]]
        for k, v in (live or {}).items():
            if record.get(k) != v:
                differ[k] = [v, record.get(k)]
        if isinstance(result, str) and text != result:
            differ["stdout"] = [result, text[-600:]]
        end = text.splitlines()[-1] if text.endswith("\n") else ""
        if isinstance(result, int):
            record_ = json.loads(end or "{}")
            if record_.get("kind") != "public-projection" or record_.get("projection", {}).get("result") != result:
                differ["result"] = [result, str(record_)[:300]]
        if isinstance(result, tuple) and result[0] == "last" and end != result[1]:
            at = next((i for i, (a, b) in enumerate(zip(end, result[1])) if a != b), min(len(end), len(result[1])))
            differ["last record"] = [at, result[1][at:at + 200], end[at:at + 200]]
        if result == UNPRINTED and (not end or '"kind":"public-projection"' in text or json.loads(end)["kind"] != "private-event"):
            differ["records"] = ["no projection after whole events", end[:300]]
        return dict(case=name, differ=differ, seconds=round(time.perf_counter() - begun, 2))

    return build, judge


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="new folder for the builds and report.json, outside the repository")
    out = parser.parse_args().folder
    out.mkdir()
    began = time.perf_counter()
    build, judge = workshop(out)
    offered = lambda document, observer="ordinary": a1_emit.prepare(raw(document), observer)[1]
    jobs = []  # name, start of the image, mode, edits, offer, exit, stderr, live, result
    for mode in ("production", "development"):
        for name, document, code, err, live, result in [*RUNS, *GROUNDS]:
            whole = result is None and not code
            jobs.append((mode + " " + name, document, mode, [], offered(document), code, err, live, printed(document) if whole else result))
            if whole or document is PAIR:
                jobs.append((mode + " " + name + ", linked-exact", document, mode, [], offered(document, "linked-exact"), code, err, live,
                             printed(document, "linked-exact")))
    for name, pool, why in CATALOGUE:
        for more in ({}, dict(handles=dict(h="none", g="none")) if why == "a handle names no entry" else dict(grant={})):
            jobs.append((name + (", " + ", ".join(more) if more else ""), start(OK), "development", [], offer(start(pool, **more), subject(start(OK))), 2,
                         "m1 child: catalogue: " + why + "\n", NONE, ""))
    for name, other in [("a literal's other digit", dict(o=4, k=7)), ("another admission map", dict(OK, z=1))]:
        d = start(other, handles=dict(h="o", g="z") if "z" in other else None)
        jobs.append(("offer of another start: " + name, start(OK), "development", [], offered(d), 2, "m1 child: image or offer\n", NONE, ""))
    jobs.append(("offer of another start: an unreached entry", start(OK), "development", [], offered(start(dict(OK, z=1))), 0, "", account(2, 0, 2), 6))
    base = offered(S[1])
    for name, change, why in SPACED:
        if change == "turn":
            cut = base.index(b',"format"')
            body = json.loads(base)
            wire = base[:cut] + b"".join(b',"%s":"%s"' % (k.encode(), body[k].encode()) for k in ("observer", "format", "subject")) + b"}\n"
        elif change is None:
            wire = b" \t" + base[:-1] + b"\r \n"
        else:
            assert base.count(change[0]) == 1, name
            wire = base.replace(*change)
        jobs.append((name, S[1], "development", [], wire, 2 if why else 0, why or "", None if why else S[4], "" if why else 2))
    for name, edits, row, code, err, live, result in TWINS:
        jobs.append(("twin " + name, row[1], "development", edits, offered(row[1]), code, err, live, result))
    plans = {}
    for j in jobs:
        plans.setdefault((subject(j[1]), j[2], json.dumps(j[3])), ("image %d" % len(plans), j[1], j[2], j[3]))
    with ThreadPoolExecutor(3) as pool:  # four compilers at once came near 1 GB
        made = dict(zip(plans, pool.map(lambda p: build(*p), plans.values())))
        built = round(time.perf_counter() - began, 1)
        rows = list(pool.map(lambda j: judge(j[0], made[subject(j[1]), j[2], json.dumps(j[3])], *j[4:]), jobs))
    writes = emitter()
    failed = [r["case"] for r in rows if r["differ"]] + [r["case"] for r in writes if not r["ok"]]
    summary = dict(seconds=[built, round(time.perf_counter() - began, 1)], images=len(plans), runs=len(rows), twins=len(TWINS),
                   emitter=len(writes), failed=failed)
    (out / "report.json").write_text(json.dumps(dict(summary, rows=rows, writes=writes), indent=1) + "\n", encoding="utf-8", newline="\n")
    for r in rows:
        if r["differ"]:
            print("BAD", json.dumps(r)[:1200])
    for r in writes:
        if not r["ok"]:
            print("BAD", r)
    print(json.dumps(summary))
    return int(bool(failed))


if __name__ == "__main__":
    sys.setrecursionlimit(50000)  # for `printed`
    sys.exit(main())
