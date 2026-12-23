"""Finds in the runtime, as tests on Windows. python -B runtime_finds.py NEW_FOLDER

Hold the shared build and run slots and the memory cap. Four parts:
  literals  A program whose literal names no entry of the pool is refused before its first record, also if nothing calls the
            literal's definition, as the reference evaluator does (program.ml, "literal outside the pool"). The writer of the offer
            refuses it, and the image refuses an offer that has it. In E1 this was a find, in E2 and E3 it was so before.
  refusals  The rest of the reference's document check (program.ml, `structure` and the site forms), which an image of E1 left out:
            handles that name nothing, export, scope, a missing reading, a sum without a reading, a stop at a sum without its row, b11-pair, a key of another start, an escape,
            a reading beside a call that isn't unary. The emitter refuses the last two, so the image sees them only in an offer from elsewhere.
  reports   From E2 on a pre-entry report has at most the bytes that the launcher takes. A stop there is a limit of this tool, exit 3.
  numerals  m1_nat_parse and m1_nat_decimal against Python's integers. Each block of storage ends in marked bytes.
The wanted values are written here or come from Python. A twin has an edited text and must be seen to fail."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
from random import Random
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parents[1] / "m1/machine")]  # the launcher needs M1's
import a1_emit
import a1_offer
from c_forms import FLAGS, TOOLS
from launcher import LIMIT  # what the launcher takes of one stream

CATALOGUE, BYTES = "m1 child: catalogue\n", "m1 child: record bytes\n"
OBSERVERS, MODES = ("ordinary", "linked-exact"), ("production", "development")
LITERAL, LOCAL = ["literal", "v1"], ["local", "d0.p0"]
tree = lambda root, parameters=("p0",), **sites: dict(parameters=list(parameters), root=root, sites=sites)


def first(program, pool, profile="b3-pair", **more):
    """A start of edition E1."""
    made = dict(admissions={"h0": "v0"}, batch="OWN", start="OWN", declarations={}, grant=dict(C=9, W=99), offered=["h0"], pool=pool,
                context=dict(admission="A0", admission_map="M", build="B0", descriptors=dict(canonical="K0", hash="H0", profile=profile),
                             export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
                program=dict(definitions=program, entry="d0"), selection=["d0", program["d0"]["root"], 1])
    return dict(made, **more)


def offered(start, observer):
    """The bytes of an E1 offer, written here, since the writer refuses the starts of this test."""
    d = {k: v for k, v in start.items() if k != "program"}
    d.update(format="M2-offer-1", observer=observer, subject=hashlib.sha256(a1_emit.encode(start["program"])).hexdigest())
    return a1_emit.encode(d)


POOL, GONE = dict(v0=2, v1=5), dict(v0=2, v2=5)
PROGRAMS = {
    "one literal": (dict(d0=tree("n0", n0=LITERAL)), "b2-pair"),
    "the second of a sum": (dict(d0=tree("n0", n0=["prim", "add", ["n1", "n2"]], n1=LOCAL, n2=LITERAL)), "a1-add-pair"),
    "in a definition that is called": (dict(d0=tree("n0", n0=["call", "d1", ["n1"]], n1=LOCAL), d1=tree("n0", n0=LITERAL)), "b3-pair"),
    "in a definition that nothing calls": (dict(d0=tree("n0", n0=LOCAL), d1=tree("n0", n0=LITERAL)), "b3-pair"),
}
SEEDED = ("m1_runtime.c", "        if (i==o->pool_count) return M1_INVALID;\n", "        if (i==o->pool_count) return M1_OK;\n")


def balanced(live):
    return live.get("evidence") == "ok" and all(live.get(a) == live.get(b) for a, b in (
        ("blocks_allocated", "blocks_freed"), ("owners_acquired", "owners_released"), ("pool_acquired", "pool_released_at_close")))


def literals(build):
    rows = []
    for name, (program, profile) in PROGRAMS.items():
        more = dict(reading="metered", statement=None, fixture_key="OWN/OWN@E") if profile == "a1-add-pair" else {}
        good, bad = (first(program, pool, profile, **more) for pool in (POOL, GONE))
        try:
            a1_emit.prepare(a1_offer.raw(bad), "ordinary")
            why = "taken"
        except ValueError as e:
            why = str(e)
        rows.append(dict(case="literals: the writer, " + name, seen=why, ok=why.startswith("E1 d") and why.endswith(": a literal without an entry")))
        for mode, edits in (*((m, []) for m in MODES), ("production", [SEEDED])):
            image = build("%s %s" % (name, bool(edits)), good, mode, edits)
            for observer in OBSERVERS:
                want = a1_emit.prepare(a1_offer.raw(good), observer)[1]
                if offered(good, observer) != want:
                    raise AssertionError("the offer written here")
                code, out, err, live = a1_offer.child(image, want)
                rows.append(dict(case="literals: %s, %s, %s, an entry" % (name, mode, observer), seen=[code, err, out[-200:]],
                                 ok=(code, err) == (0, "") and '"kind":"public-projection"' in out and balanced(live)))
                code, out, err, live = a1_offer.child(image, offered(bad, observer))
                refused = (code, out, err) == (2, "", CATALOGUE) and balanced(live)
                rows.append(dict(case="literals: %s, %s, %s, no entry%s" % (name, mode, observer, ", twin" * bool(edits)), seen=[code, err, out[-200:]],
                                 ok=refused != bool(edits)))
    # E2 and E3 have refused it all along. Their digest binds the literals' entries, so the bad offer carries the digest of the good start.
    idle = dict(d0=a1_offer.tree(n0=["local", "d0.p"]), z=a1_offer.tree(n0=["literal", "k"]))
    called = dict(d0=a1_offer.tree(n0=["call", "z", ["n1"]], n1=["local", "d0.p"]), z=idle["z"])
    for edition, profile in (("E2", "a2-pair"), ("E3", "a3a-pair")):
        for name, program in (("that nothing calls", idle), ("that is called", called)):
            def start(pool):
                made = a1_offer.start(pool, program, profile=profile)
                return dict(made, builtin_pool=[]) if edition == "E3" else made
            good, bad = start(dict(o=4, k=6)), start(dict(o=4, j=6))
            try:
                a1_emit.prepare(a1_offer.raw(bad), "ordinary")
                why = "taken"
            except ValueError as e:
                why = str(e)
            rows.append(dict(case="literals: the writer of %s, in a definition %s" % (edition, name), seen=why, ok=why != "taken"))
            for mode in MODES:
                image = build("%s %s" % (edition, name), good, mode, [])
                wire = a1_emit.prepare(a1_offer.raw(good), "ordinary")[1]
                code, out, err, live = a1_offer.child(image, wire)
                rows.append(dict(case="literals: %s, in a definition %s, %s, an entry" % (edition, name, mode), seen=[code, err, out[-200:]],
                                 ok=(code, err) == (0, "") and '"kind":"public-projection"' in out and balanced(live)))
                if wire.count(b'"k":6') != 1:
                    raise AssertionError("the entry of the literal")
                code, out, err, live = a1_offer.child(image, wire.replace(b'"k":6', b'"j":6'))
                rows.append(dict(case="literals: %s, in a definition %s, %s, no entry" % (edition, name, mode), seen=[code, err, out[-200:]],
                                 ok=(code, out, err) == (2, "", "m1 child: catalogue: a literal names no entry\n") and balanced(live)))
    return rows


METERED = dict(reading="metered", statement=None, fixture_key="OWN/OWN@E")
OUTER, POOLED, ENVELOPE = "m1 child: image or offer\n", CATALOGUE, "m1 child: invalid M1-offer-1 envelope\n"
WRONG_START = (OUTER, POOLED, ENVELOPE)
BACK = dict(d0=tree("n0", n0=LOCAL))
IDLE = dict(BACK, d1=tree("n0", ("q",), n0=["local", "d1.q"]))
PASSED_TWICE = dict(d0=tree("n0", n0=["call", "d1", ["n1", "n2"]], n1=LOCAL, n2=LOCAL), d1=tree("n0", ("q", "s"), n0=["local", "d1.q"]))
# The call with two arguments is the last node of the image: the definitions stand in the order of their names after the entry.
PASSED_LAST = dict(d0=tree("n0", n0=["call", "d2", ["n1"]], n1=LOCAL), d1=PASSED_TWICE["d1"],
                   d2=tree("n0", ("r",), n0=["call", "d1", ["n1", "n2"]], n1=["local", "d2.r"], n2=["local", "d2.r"]))
CALLED = dict(d0=tree("n0", n0=["call", "d1", ["n1"]], n1=LOCAL), d1=IDLE["d1"])
ONE = tree("n0", ("q",), n0=["prim", "sub", ["n1", "n2"]], n1=["local", "d1.q"], n2=LITERAL)
SUM = dict(d0=tree("n0", n0=["prim", "add", ["n1", "n2"]], n1=LOCAL, n2=LITERAL))
LESS = dict(d0=tree("n0", n0=["prim", "sub", ["n1", "n2"]], n1=LOCAL, n2=LITERAL))
UNDER = dict(d0=tree("n0", n0=["call", "d1", ["n1"]], n1=["prim", "add", ["n2", "n3"]], n2=LOCAL, n3=LITERAL), d1=IDLE["d1"])
IDLE_SUM = dict(BACK, d1=tree("n0", ("q",), n0=["prim", "add", ["n1", "n2"]], n1=["local", "d1.q"], n2=LITERAL))


def documents():
    """What the reference's document check says of a start of E1, beside the literals: three wrong starts and three right ones for each
    check. (check, name, the start, what is wrong with it: members to replace, or None to leave them out;
    `add`: more members; `wire`: a text of the offer and what stands there instead. Last: the wanted text or kind.)"""
    def context(**more):
        return dict(context=lambda c: dict(c, **more))

    def stop(definition, site):
        return context(schedule=dict(after="before-quote", cause="pause", selection=[definition, site, 1]))
    run, read, report = "public-projection", "check-reader", "pre-entry"  # the last record; a run with a reading ends with its check
    plain, called, idle = first(BACK, POOL, "b2-pair"), first(CALLED, POOL), first(IDLE, POOL)
    sums = {p: first(SUM, POOL, p, **METERED) for p in ("b13-pair", "a1-add-pair", "b2-pair")}
    less = first(LESS, POOL, "b13-pair", **METERED)
    bare = dict(reading=None, statement=None, fixture_key=None)
    named = lambda check, field, wrong: [
        *((check, "%s %r" % (field, w), s, context(**{field: w}), OUTER) for w, s in zip(wrong, (plain, called, dict(idle, grant={"C": 9})))),
        *((check, "%s as it must be, %s" % (field, n), s, {}, read if "reading" in s else run) for n, s in (("one site", plain), ("a call", called), ("a sum", sums["a1-add-pair"])))]
    return [
        ("handles", "a handle that isn't offered names nothing, and a grant is missing", dict(called, grant={"C": 9}), dict(admissions=dict(h0="v0", h1="v9")), POOLED),
        ("handles", "the offered handle isn't mapped, and another names nothing", plain, dict(admissions=dict(h1="v1", h2="v")), POOLED),
        ("handles", "the first of three names nothing", idle, dict(admissions=dict(a="V0", h0="v0", h1="v1")), POOLED),
        ("handles", "two handles for one entry", called, dict(admissions=dict(h0="v0", h1="v0")), run),
        ("handles", "no handle at all", plain, dict(admissions={}), report),
        ("handles", "a handle for an entry that nothing uses", idle, dict(admissions=dict(h0="v0", h1="v1")), run),
        *named("export", "export", ("", "B", "b ")),
        *named("scope", "scope", ("", "serial-roo", "serial-root2")),
        ("reading", "b13-pair without one", first(BACK, POOL, "b13-pair", **METERED), bare, OUTER),
        ("reading", "b13-pair with a call without one, and a grant is missing", first(CALLED, POOL, "b13-pair", **METERED, grant={"C": 9}), bare, OUTER),
        ("reading", "a1-add-pair without one", first(BACK, POOL, "a1-add-pair", **METERED), bare, OUTER),
        ("reading", "b13-pair with one", first(BACK, POOL, "b13-pair", **METERED), {}, read),
        ("reading", "b2-pair with one", first(BACK, POOL, "b2-pair", **METERED), {}, report),
        ("reading", "a profile that no edition has, without one", first(BACK, POOL, "unregistered"), {}, report),
        *(("key", "%s, %r" % (n, k), s, dict(fixture_key=k), OUTER) for n, s in (("b13-pair", first(BACK, POOL, "b13-pair", **METERED)), ("a sum", sums["a1-add-pair"]))
          for k in ("OWN/OWN", "OWN/OWN@", "OWN/OW@E", "OW/OWN@E", "OWN/OWNN@E", "OWN", "OWN-OWN@E", "")),
        *(("key", "%s, %r" % (n, k), s, dict(fixture_key=k), read) for n, s in (("b13-pair", first(BACK, POOL, "b13-pair", **METERED)), ("a sum", sums["a1-add-pair"]))
          for k in ("OWN/OWN@another", "OWN/OWN@@", "OWN/OWN@OWN/OWN")),
        ("arity", "a call with two arguments, b3-pair", first(PASSED_TWICE, POOL), dict(add=METERED), OUTER),
        ("arity", "the same with a grant missing", first(PASSED_TWICE, POOL, grant={"C": 9}), dict(add=METERED), OUTER),
        ("arity", "the same in a profile that no edition has", first(PASSED_TWICE, POOL, "unregistered"), dict(add=METERED), OUTER),
        ("arity", "a call with two arguments at the end of the program", first(PASSED_LAST, POOL), dict(add=METERED), OUTER),
        ("arity", "a call with two arguments without a reading", first(PASSED_TWICE, POOL), {}, run),
        ("arity", "a call with one argument, b3-pair", first(CALLED, POOL), dict(add=METERED), report),
        ("arity", "a call with one argument, b13-pair", first(CALLED, POOL, "b13-pair", **METERED), {}, read),
        ("escape", "in a name of the pool", plain, dict(wire=(b'"v1":', b'"\\u00761":')), ENVELOPE),
        ("escape", "in a value", called, dict(wire=(b'"build":"B0"', b'"build":"\\u00420"')), ENVELOPE),
        ("escape", "a solidus, and a grant is missing", dict(idle, grant={"C": 9}), dict(wire=(b'"batch":"OWN"', b'"batch":"OWN\\/"')), ENVELOPE),
        ("escape", "a letter beyond ASCII without one", plain, dict(wire=(b'"build":"B0"', '"build":"\u00e9\u2028"'.encode())), run),
        ("escape", "a solidus without one", called, dict(wire=(b'"build":"B0"', b'"build":"/"')), run),
        ("escape", "DEL without one", idle, dict(wire=(b'"build":"B0"', b'"build":"\x7f"')), run),
        ("forms", "a sum in b2-pair without a reading", sums["b2-pair"], bare, OUTER),
        ("forms", "a difference in a definition that nothing calls, b3-pair", first(dict(BACK, d1=ONE), POOL, "b3-pair", **METERED), bare, OUTER),
        ("forms", "a sum in a profile that no edition has", first(SUM, POOL, "unregistered", **METERED), bare, OUTER),
        ("forms", "a sum in b2-pair with a reading", sums["b2-pair"], {}, report),
        ("forms", "a difference in b13-pair with a reading", less, {}, read),
        ("forms", "a call in b3-pair without a reading", called, {}, run),
        ("profile", "b11-pair, which needs admission_mode", first(BACK, POOL, "b11-pair"), {}, OUTER),
        ("profile", "b11-pair with a call, and a grant is missing", first(CALLED, POOL, "b11-pair", grant={"C": 9}), {}, OUTER),
        ("profile", "b11-pair with a reading", first(BACK, POOL, "b11-pair", **METERED), {}, OUTER),
        ("profile", "one that no edition has, with a call", first(CALLED, POOL, "unregistered"), {}, report),
        ("profile", "one that no edition has, with a reading", first(BACK, POOL, "unregistered", **METERED), {}, report),
        ("profile", "b3-pair", idle, {}, run),
        ("stop", "at a sum below a call, b13-pair", first(UNDER, POOL, "b13-pair", **METERED), stop("d0", "n1"), OUTER),
        ("stop", "at a sum in a definition that nothing calls, b13-pair", first(IDLE_SUM, POOL, "b13-pair", **METERED), stop("d1", "n0"), OUTER),
        ("stop", "at a sum in b2-pair with a reading", sums["b2-pair"], stop("d0", "n0"), OUTER),
        ("stop", "at a sum in a1-add-pair", sums["a1-add-pair"], stop("d0", "n0"), "stopped"),
        ("stop", "at a difference in b13-pair", less, stop("d0", "n0"), "stopped"),
        ("stop", "at a local beside a sum in b13-pair", sums["b13-pair"], stop("d0", "n1"), report),
    ]


def changed(start, wrong):
    made = {k: (wrong[k](v) if callable(wrong.get(k)) else wrong[k]) if k in wrong else v for k, v in start.items()}
    return {**{k: v for k, v in made.items() if not (k in wrong and wrong[k] is None)}, **wrong.get("add", {})}


# Each check taken out of the runtime: a wrong start of that check must then get through.
UNCHECKED = dict(
    handles=("m1_runtime.c", "        if (!found) return M1_INVALID;\n", ""),
    export=("m1_runtime.c", 'strcmp(o->export_name,"b") || strcmp(o->scope,"serial-root") ||', 'strcmp(o->scope,"serial-root") ||'),
    scope=("m1_runtime.c", 'strcmp(o->export_name,"b") || strcmp(o->scope,"serial-root") ||', 'strcmp(o->export_name,"b") ||'),
    reading=("m1_runtime.c", 'if (!strcmp(o->profile,"b13-pair") || !strcmp(o->profile,"a1-add-pair")) return false;', ""),
    arity=("m1_runtime.c", "if (im->nodes[i].op==CALL && im->nodes[i].arity!=1) return false;", ";"),
    escape=("child.c", "#define ESCAPES false ", "#define ESCAPES true "),
    key=("m1_runtime.c", " && k[b+1+s]=='@' && k[b+s+2];", ";"),
    forms=("m1_runtime.c", "if (im->nodes[i].op==ADD || im->nodes[i].op==SUB) return false;", ";"),
    profile=("m1_runtime.c", '    if (!strcmp(o->profile,"b11-pair")) return false;\n', ""),
    stop=("m1_runtime.c", '(im->nodes[i].op!=ADD || !strcmp(o->profile,"a1-add-pair")) &&', ""),
)


def refusals(build):
    rows, seen = [], set()
    for check, name, start, wrong, want in documents():
        # The image is that of the start itself. A wrong start has the same program and profile, and only its offer is another.
        key = hashlib.sha256(a1_emit.encode([start["program"], start["context"]["descriptors"]["profile"]])).hexdigest()
        twins = [("production", [UNCHECKED[check]], ", twin")] if want in WRONG_START and check not in seen else []
        seen.update([check] * len(twins))
        for mode, edits, mark in (*((m, [], "") for m in MODES), *twins):
            image = build("refusals %s %s" % (key, mark and check), start, mode, edits)
            for observer in OBSERVERS:
                wire, (old, new) = offered(changed(start, wrong), observer), wrong.get("wire", (b"", b""))
                if old and wire.count(old) != 1:
                    raise AssertionError(name)
                code, out, err, live = a1_offer.child(image, wire.replace(old, new) if old else wire)
                last = json.loads(a1_offer.split(out)[-1])["kind"] if out else ""
                if want in WRONG_START:
                    ok = (code, out, err) == (2, "", want)
                elif want == "stopped":
                    ok = (code, err, last) == (0, "", "check-reader") and '"cause":"pause"' in out
                else:
                    ok = (code, err) == (0, "") and last == want
                rows.append(dict(case="refusals: %s, %s, %s, %s%s" % (check, name, mode, observer, mark), seen=[code, err, last or out[-200:]],
                                 ok=(ok and balanced(live)) != bool(mark)))
    return rows


def reports(build):
    away = dict(g="o")
    second = lambda batch="OWN": dict(a1_offer.start(a1_offer.OK, handles=away), batch=batch)
    third = lambda label: dict(a1_offer.third({"o": 4, "k": 6, "v": 1, label: ["case", "option", 2, 2, "v"]}), builtin_pool=[label])
    first_ = lambda batch="OWN": first(PROGRAMS["one literal"][0], POOL, "b2-pair", admissions={}, batch=batch)
    text = "    l->limit=2*(size_t)A1_RECORD_BYTES;"
    small = lambda n: [("m1_records.c", text, "    l->limit=%d;" % n)]
    rows = []

    def run(name, image, start, want, twin=False):
        code, out, err, live = a1_offer.child(image, a1_emit.prepare(a1_offer.raw(start), "ordinary")[1])
        size = len(out.encode("utf-8"))
        ok = (code, err, size) == want and balanced(live) and (not size or json.loads(out)["kind"] == "pre-entry")
        rows.append(dict(case="reports: " + name, seen=[code, err, size], ok=ok != twin))

    def size_of(image, start):
        return len(a1_offer.child(image, a1_emit.prepare(a1_offer.raw(start), "ordinary")[1])[1].encode("utf-8"))
    for edition, start, base in (("E2", second, "OWN"), ("E3", third, "c")):
        for mode in MODES:
            length = size_of(build("reports " + edition, start(base), mode, []), start(base))
            run("%s, %s, as many bytes as may be" % (edition, mode), build("%s fits" % edition, start(base), mode, small(length)), start(base), (0, "", length))
            run("%s, %s, one more" % (edition, mode), build("%s over" % edition, start(base), mode, small(length - 1)), start(base), (3, BYTES, 0))
    # The real limit. The batch's name comes once in a report of E1 or E2, so an offer has
    # no room for one that is too long. One of E3 has this label three times.
    for edition, start in (("E1", first_), ("E2", second)):
        image = build("reports " + edition, start(), "production", [])
        run(edition + ", a name of 7900000 bytes", image, start("b" * 7900000), (0, "", size_of(image, start()) + 7900000 - 3))
    image = build("reports E3", third("c"), "production", [])
    length = size_of(image, third("c"))
    fits = 1 + (LIMIT - length) // 3
    run("E3, a label of %d bytes" % fits, image, third("b" * fits), (0, "", length + 3 * (fits - 1)))
    run("E3, a label of %d bytes" % (fits + 1), image, third("b" * (fits + 1)), (3, BYTES, 0))
    free = build("E3 without the limit", third("c"), "production", [("m1_records.c", text, "    ;")])
    run("E3, twin without the limit", free, third("b" * (fits + 1)), (3, BYTES, 0), twin=True)
    return rows

# One numeral on each line. For each: the status, or the number of limbs, the limbs in hexadecimal, and the printed number.
DRIVER = r"""#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void *marked(size_t n) { /* the size, the block, then eight marked bytes */
    unsigned char *p=malloc(n+24);
    if (!p) exit(9);
    memcpy(p,&n,sizeof n); memset(p+16,0,n); memset(p+16+n,0xa5,8);
    return p+16;
}
static void unmarked(void *v) {
    if (!v) return;
    unsigned char *p=(unsigned char *)v-16; size_t n;
    memcpy(&n,p,sizeof n);
    for (size_t i=0;i<8;++i) if (p[16+n+i]!=0xa5) { puts("written past the end"); exit(0); }
    free(p);
}
#define calloc(n,size) marked((n)*(size))
#define malloc(n) marked(n)
#define free(p) unmarked(p)
#include "m1_nat.c"
#undef calloc
#undef malloc
#undef free
int main(void) {
    static char text[1<<20];
    while (fgets(text,sizeof text,stdin)) {
        size_t n=strcspn(text,"\r\n"); char *s=NULL; m1_nat x={0};
        text[n]=0;
        m1_num status=m1_nat_parse(&x,text);
        if (status!=NAT_OK) { printf("status %d\n",(int)status); continue; }
        printf("%zu ",x.count);
        for (size_t i=0;i<x.count;++i) printf("%08x",(unsigned)x.limbs[i]);
        if (m1_nat_decimal(&x,&s)!=NAT_OK) return 8;
        printf(" %s\n",s);
        unmarked(s); m1_nat_clear(&x);
    }
    return ferror(stdin)?7:0;
}
"""


def numbers():
    yield from range(1200)
    for length in range(1, 420):
        ten = 10 ** (length - 1)
        yield from (ten, ten + 1, 10 * ten - 1, 5 * ten)
    for k in range(1, 200):
        yield from (2 ** (32 * k) + d for d in (-1, 0, 1))
    for k in range(1, 40):  # groups of nine zeros, and groups with zeros in front
        yield from (10 ** (9 * k) * 7 + 10 ** (9 * (k // 2)), (10 ** (9 * k) - 1) // (10 ** 9 - 1))
    draw = Random(384)
    for _ in range(1500):
        yield draw.randrange(10 ** draw.randrange(1, 700))
    for _ in range(12):
        yield draw.randrange(10 ** 5000)


WRONG = ["", "00", "01", "-1", "+1", " 1", "1 ", "1a", "1.0", "0x1", "1" * 20 + ":", "/" + "1" * 20]
SPLIT = "#define GROUP_DIGITS 9\n#define GROUP UINT32_C(1000000000)\n"
NUMERALS = [
    ("a lost limb", "if (carry) n.limbs[n.count++] = (uint32_t)carry;", "if (carry > 1) n.limbs[n.count++] = (uint32_t)carry;"),
    ("ten digits for a limb of storage", "1 + (length - 1) / GROUP_DIGITS", "1 + (length - 1) / 10"),
    ("a product of 32 bits", "(uint64_t)n.limbs[j] * GROUP + carry", "n.limbs[j] * GROUP + carry"),
    ("the carry beyond 32 bits dropped", "carry = v >> 32;", "carry = 0;"),
    ("ten digits in a group", SPLIT, "#define GROUP_DIGITS 10\n#define GROUP UINT64_C(10000000000)\n"),
    ("eight digits in a group of ten to the ninth", SPLIT, SPLIT.replace("DIGITS 9", "DIGITS 8")),
    ("a group without its zeros in front", "(more || rem)", "rem"),
    ("the highest group with zeros in front", "(more || rem)", "true"),
    ("the remainder dropped", "uint64_t v = (rem << 32) | tmp.limbs[i];", "uint64_t v = tmp.limbs[i];"),
]


def numerals(folder):
    texts, want = [], []
    for x in numbers():
        text = str(x)
        limbs = [x >> 32 * i & 0xffffffff for i in range(max(1, -(-x.bit_length() // 32)))]
        texts.append(text)
        want.append("%d %s %s" % (len(limbs), "".join("%08x" % n for n in limbs), text))
    texts += WRONG
    want += ["status 1"] * len(WRONG)
    given = "".join(t + "\n" for t in texts).encode()
    source = (HERE.parent / "runtime/m1_nat.c").read_bytes().decode("utf-8")

    def one(row):
        name, old, new = row
        if old and source.count(old) != 1:
            return dict(case="numerals: twin " + name, seen="found %d times: %r" % (source.count(old), old), ok=False)
        place = folder / ("numerals-" + hashlib.sha256(name.encode()).hexdigest()[:8])
        place.mkdir()
        (place / "m1_nat.c").write_bytes((source.replace(old, new) if old else source).encode("utf-8"))
        (place / "m1_nat.h").write_bytes((HERE.parent / "runtime/m1_nat.h").read_bytes())
        (place / "driver.c").write_bytes(DRIVER.encode("utf-8"))
        quiet = subprocess.CREATE_NO_WINDOW
        made = subprocess.run([str(TOOLS[0][0]), *FLAGS, "driver.c", "-o", "driver.exe"], cwd=place, capture_output=True, text=True, timeout=120, creationflags=quiet)
        if made.returncode:
            return dict(case="numerals: " + name, seen=made.stderr[-900:], ok=False)
        got = subprocess.run([str(place / "driver.exe")], input=given, capture_output=True, timeout=60, creationflags=quiet)
        lines = got.stdout.decode("ascii").splitlines()
        at = next((i for i, (a, b) in enumerate(zip(want, lines)) if a != b), None if len(lines) == len(want) else min(len(lines), len(want)))
        same = got.returncode == 0 and at is None
        seen = [got.returncode, len(lines), at, None if at is None else [texts[min(at, len(texts) - 1)][:60], (lines[at:at + 1] or [""])[0][:90]]]
        return dict(case="numerals: " + ("twin " if old else "") + name, seen=seen, ok=same != bool(old))
    with ThreadPoolExecutor(3) as pool:
        return list(pool.map(one, [("%d numbers and %d wrong texts" % (len(texts) - len(WRONG), len(WRONG)), "", ""), *NUMERALS]))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="new folder for the builds and report.json, outside the repository")
    out = parser.parse_args().folder
    out.mkdir()
    began = time.perf_counter()
    build = a1_offer.workshop(out)[0]
    counts, rows = {}, []
    for name, part in (("literals", lambda: literals(build)), ("refusals", lambda: refusals(build)), ("reports", lambda: reports(build)), ("numerals", lambda: numerals(out))):
        found = part()
        counts[name] = len(found)
        rows += found
    failed = [r["case"] for r in rows if not r["ok"]]
    summary = dict(seconds=round(time.perf_counter() - began, 1), rows=counts, twins=sum("twin" in r["case"] for r in rows), failed=len(failed))
    (out / "report.json").write_text(json.dumps(dict(summary, rows=rows), indent=1) + "\n", encoding="utf-8", newline="\n")
    for r in rows:
        if not r["ok"]:
            print("BAD", json.dumps(r)[:500])
    print(json.dumps(summary))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
