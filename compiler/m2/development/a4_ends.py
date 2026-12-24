"""Compiled programs of a4-pair that meet a limit of the build, and one that only reports.
python -B a4_ends.py NEW_FOLDER               hold the build and run slots and the memory cap
python -B a4_ends.py --reference EVALUATOR    the evaluator's own limit of 8,000,000 digits, in a second. Nothing is built

A run that meets a limit of the build is incomplete, exit 3 (E4-e). Its stream is the evaluator's up to the last whole line, and stderr names the limit, the site and the visit.
Three starts, hold-shl, spent-shl and calls-ordered, meet no limit: a limit or a count must not come into their record.
a4_ends.json has the exit, the number of lines and their SHA-256 for each observer: the first lines of the evaluator's own stream, or all of them for exit 0.
Most starts first pay for 50 products, and the event `d.c` after them asks for more than their images can count (see SMALL).
hold-shl has the start of record-shl with a stop that is ordered at `hold`: it comes before the limit on the length, so the run is whole.
spent-shl pays for a product of two numbers of 66,000 digits, more than 2^32 units of work. What is left of W for the shift behind it needs both words of what is spent. Its streams
were made once by the evaluator (reference/ocaml, by linux-quickstart.py), which goes over all digits and needs about seven minutes for each observer. So --reference leaves it out.
calls-... call themselves in a sum without end, and their images have room for 64 open calls. The limit writes a stop, and exit 3 and `stack guard` on stderr say that it is the build's.
calls-ordered has a stop at `hold` with the same cause ordered at just that call, so exit 0. In calls-late the order is for its `commit`, which never comes. Their streams are the
evaluator's for the stop ordered there, with the start's own schedule in the lines.
LATE has two more images of calls, in which the output or the storage fails once the limit's line is out. Exit 3 stays, and the reason must be that failure, not `stack guard`.
The two quote bounds of a comparison need operands of about 2^61 digits, so no start here can meet them.
a1_compare.py must know each of these messages as the end of an incomplete run.
The twins are images with a fault in the message, in the order of the two checks or in the count. Each must be seen."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_compare
import a1_emit
import a1_offer

KEPT = json.loads((HERE / "a4_ends.json").read_text(encoding="utf-8"))
ORDER, HEADER, EVENT = "a1_order.h", "a1.h", "a4_event.h"
ACCOUNT = "if (e->request.w>SIZE_MAX-r->spent.w || e->request.c>SIZE_MAX-r->spent.c) return A1_LIMITED(r,e->i,ACCOUNT,\"account capacity\");"


def start(name, sites, root, pool, stop=None):
    return dict(batch="ENDS", start=name, context=dict(admission="A0", admission_map="M0", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P-" + name,
                schedule=dict(selection=["d", root, 1], after=stop, cause="planned") if stop else "no-external-interruption", scope="serial-root"), declarations=[], grant=dict(W=2**80, C=2**80), offered=["h0"], pool=pool, builtin_pool=[], selection=["d", "entry", 1],
                admissions=dict(h0="x"), program=dict(entry="d", definitions=dict(d=dict(parameters=["x"], root=root, sites=sites))))


def after_fifty(name, last, digits=5000):
    """50 products, each in a let, then the event `last` on two reads of the parameter. Their images have a smaller greatest number, see SMALL."""
    sites, pool = {}, dict(x=2**(digits - 1), y=2**999)
    for k in range(50):
        sites.update({"l%d" % k: ["let", "s%d" % k, "l%d" % (k + 1) if k < 49 else "c"], "s%d" % k: ["prim", "mul", ["z%d" % k, "a%d" % k]], "z%d" % k: ["literal", "y"], "a%d" % k: ["literal", "y"]})
    return start(name, dict(sites, c=last, u=["local", "d.x"], v=["local", "d.x"]), "l0", pool)


def starts():
    shift = lambda a, b: ["prim", "shl", [a, b]]
    yield start("quote-shl", dict(r=shift("a", "b"), a=["literal", "one"], b=["literal", "far"]), "r", dict(x=2, one=1, far=2**62)), "quote capacity at d.r visit 1"
    yield start("record-shl", dict(r=shift("a", "b"), a=["literal", "one"], b=["literal", "far"]), "r", dict(x=2, one=1, far=2000001)), "record bytes at d.r visit 1"
    document = start("hold-shl", dict(r=shift("a", "b"), a=["literal", "one"], b=["literal", "far"]), "r", dict(x=2, one=1, far=2000001))
    document["context"]["schedule"] = dict(selection=["d", "r", 1], after="hold", cause="timer")
    yield document, ""
    document = start("spent-shl", dict(l=["let", "t", "s"], t=["prim", "and", ["m", "i"]], m=["prim", "mul", ["u", "v"]], u=["local", "d.x"], v=["local", "d.x"], i=["literal", "one"],
                                       s=["prim", "shl", ["a", "b"]], a=["local", "d.l"], b=["literal", "far"]), "l", dict(x=["natural", 66000, "1" * 66000], one=1, far=2**30))
    document["grant"] = dict(W=4357840814, C=10**6)
    yield document, ""
    yield start("record-second-visit", dict(l=["let", "r", "c"], r=shift("a", "b"), a=["literal", "x"], b=["local", "d.x"], c=["call", "d", ["k"]], k=["literal", "far"]), "l", dict(x=1, far=2000001)), "record bytes at d.r visit 2"
    yield after_fifty("account-compare", ["prim", "compare", ["u", "v"]], 2000), "account capacity at d.c visit 1"
    for op in ("add", "sub", "and", "shr", "divmod"):
        yield after_fifty("account-" + op, ["prim", op, ["u", "v"]]), "account capacity at d.c visit 1"
    yield after_fifty("account-get", ["get", "u", "v"]), "account capacity at d.c visit 1"
    yield after_fifty("account-tuple", ["tuple", ["u", "v"]]), "account capacity at d.c visit 1"
    for name, after in (("calls", None), ("calls-ordered", "hold"), ("calls-late", "commit")):
        document = start(name, dict(s=["prim", "add", ["c", "k"]], c=["call", "d", ["u"]], k=["literal", "one"], u=["local", "d.x"]), "s", dict(x=5, one=1))
        if after:
            document["context"]["schedule"] = dict(selection=["d", "c", 64], after=after, cause="stack guard")
        yield document, "" if after == "hold" else "stack guard"
    yield start("report", dict(r=["tuple", ["t", "n"]], n=["case", "a", 0, "o"], o=["literal", "one"], t=["prim", "divmod", ["p", "q"]], p=["literal", "x"], q=["literal", "one"]), "r", dict(x=13, one=1)), ""


STARTS = list(starts())
# No start can spend 2^64 units of work in a short time. So the images of account-... are built with a greatest number that is just above what the fifty products
# and the reads have spent. a4_nat.c doesn't see it.
SPENT = 50504903
SMALL = (HEADER, "#include <stdint.h>\n", "#include <stdint.h>\n#undef SIZE_MAX\n#define SIZE_MAX ((size_t)%d)\n" % (SPENT + 1))
STOP = "    if (!prepare_stop(r,f,e)) return false;\n    if (STOPPED(e)) return true;\n    size_t width"
# name, edit, start
TWINS = [
    ("a comparison meets the account without a message", (ORDER, ACCOUNT, ACCOUNT.replace("A1_LIMITED(r,e->i,ACCOUNT,", "fail(r,")), "account-compare"),
    ("a comparison names the other limit", (ORDER, ACCOUNT, ACCOUNT.replace("i,ACCOUNT,", "i,QUOTE,")), "account-compare"),
    ("the limit on the length comes before the stop at hold", (EVENT, STOP, "    if (!a4_printable(e->request.c)) return A1_LIMITED(r,e->i,RECORD,\"record bytes\");\n" + STOP), "hold-shl"),
    ("what is spent counts modulo 2^32", (EVENT, "(i<2?(uint32_t)(less>>(32*i)):0)", "(i<1?(uint32_t)(less>>(32*i)):0)"), "spent-shl"),
    ("the limit on open calls ends like an answer", ("m1_runtime.c", "            if (deep) e.state=HOST; else\n", "            if (deep) { e.state=HOST; r->controlled=true; } else\n"), "calls"),
    ("the limit on open calls has the other name", ("m1_runtime.c", "        if (r.cause==stack_guard) r.fault=stack_guard;\n", ""), "calls"),
    ("a stop ordered at the limit counts as the limit", ("m1_runtime.c", "    if (here) { r->controlled=true; return true; }\n", "    if (here) return true;\n"), "calls-ordered"),
    ("any schedule makes the limit an answer", ("m1_runtime.c", "            if (deep) e.state=HOST; else\n", "            if (deep) { e.state=HOST; r->controlled=!r->o->schedule; } else\n"), "calls-late"),
    ("every message names visit 1", (HEADER, "*n=(a4_limit_note){k,site,visit};", "*n=(a4_limit_note){k,site,visit>0};"), "record-second-visit"),
]


RECORDS, PROJECT, FAULT = "m1_records.c", "    A1_WATCH(l,r,4);\n", '        r.fault=r.transport_stop?"record transport":r.resource;\n'
LATE = [
    ("the output fails after the limit's line", "record transport", [(RECORDS, "bool a1_transport(run *r,line *l) {\n", "static bool closed;\nbool a1_transport(run *r,line *l) {\n"),
                                                                     (RECORDS, "BOOL ok=WriteFile(", "BOOL ok=!closed && WriteFile("), (RECORDS, PROJECT, PROJECT + "    closed=true;\n")]),
    ("no storage after the limit's line", "record storage", [(RECORDS, PROJECT, PROJECT + "    l->failed=true;\n")]),
]
HIDES = ("m1_runtime.c", FAULT, FAULT.replace("r.fault=", "r.fault=r.cause==stack_guard?stack_guard:"))  # the twin of both

# name, the left operand, exit, lines and SHA-256 for each observer, stderr. One digit past the limit is paid for and not formed, and a zero is no long number.
REFERENCE = [
    ("limit-shl", "one", 4, {"ordinary": (3, "501b076782ee9b3f5d98f41c56101b547d87eaf05fd7fe50b1740a1d248e9ca3"), "linked-exact": (3, "88ea834fbf6fc0825a66dd6e07821740e1978d2820e7270ba4b7baeebb145653")},
     "program: limit of this build: the result at d.r, visit 1, has 8000001 binary digits, and it forms at most 8000000"),
    ("limit-shl-zero", "zero", 0, {"ordinary": (5, "85446417b10f66665f58505a07fbce6470e301a773bd7ce3568930d105fa9bab"), "linked-exact": (5, "798554aaaec7df753d414049f000e7843453de4f8f797be432241d5e05b8d2e1")}, ""),
]


# What a1_compare.py must make of a message: the limit, or None for anything that isn't exactly one.
LIMIT = "loom limit: %s at d.c visit %s\r\nm1 child: %s\r\n"
MESSAGES = [(LIMIT % (name, "1", name), name.encode()) for name in ("account capacity", "number width", "record bytes", "digit buffer")] + [(LIMIT % ("quote capacity", visit, "quote capacity"), b"quote capacity") for visit in ("1", "9", "10", "101", "20")] + [
    (LIMIT % ("quote capacity", "1", "account capacity"), None), (LIMIT % ("quote capacity", "0", "quote capacity"), None), (LIMIT % ("quote", "1", "quote"), None),
    (LIMIT % ("quote capacity\r\nassertion", "1", "quote capacity"), None), ("loom limit: quote capacity at d.c\r\nassertion visit 1\r\nm1 child: quote capacity\r\n", None), ("m1 child: quote capacity\r\n", None)]


def messages():
    return [[text, repr(a1_compare.resource_name(text.encode()))] for text, due in MESSAGES if a1_compare.resource_name(text.encode()) != due]


def reference(evaluator):
    failed = messages()
    # E4-e: the limit comes after a planned stop at `hold` and before one at `commit`.
    words = REFERENCE[0][4]
    for stop, code, lines, said in (("before-quote", 0, 5, ""), ("hold", 0, 5, ""), ("commit", 4, 3, words)):
        wire = a1_offer.raw(start("limit-shl", dict(r=["prim", "shl", ["a", "b"]], a=["literal", "one"], b=["literal", "far"]), "r", dict(x=2, one=1, far=8000000), stop))
        for observer in ("ordinary", "linked-exact"):
            try:
                run = subprocess.run([str(evaluator), "ENDS/limit-shl", observer, "program-stdin", str(len(wire))], input=wire, capture_output=True, timeout=60)
                got = [run.returncode, run.stdout.count(b"\n"), run.stderr.decode("utf-8", "replace").strip()]
            except subprocess.TimeoutExpired:
                got = "no end within 60 seconds: it forms the number"
            if got != [code, lines, said]:
                failed.append(["a planned stop " + stop, observer, got])
    for name, left, code, streams, words in REFERENCE:
        wire = a1_offer.raw(start(name, dict(r=["prim", "shl", ["a", "b"]], a=["literal", left], b=["literal", "far"]), "r", dict(x=2, one=1, zero=0, far=8000000)))
        for observer, due in streams.items():
            try:
                run = subprocess.run([str(evaluator), "ENDS/" + name, observer, "program-stdin", str(len(wire))], input=wire, capture_output=True, timeout=60)
                got = [run.returncode, (run.stdout.count(b"\n"), hashlib.sha256(run.stdout).hexdigest()), run.stderr.decode("utf-8", "replace").strip()]
            except subprocess.TimeoutExpired:
                got = "no end within 60 seconds: it forms the number"
            if got != [code, due, words]:
                failed.append([name, observer, got])
    # A wrong command is no refusal of the document (E4-e): another exit than 2, and other words.
    wire = a1_offer.raw(next(d for d, _ in STARTS if d["start"] == "hold-shl"))
    for key, observer in (("ENDS/another", "ordinary"), ("ENDS/hold-shl", "tea")):
        run = subprocess.run([str(evaluator), key, observer, "program-stdin", str(len(wire))], input=wire, capture_output=True, timeout=60)
        if (run.returncode, run.stdout, run.stderr[:9]) != (1, b"", b"command: "):
            failed.append(["a wrong command", key, observer, run.returncode, run.stderr.decode("utf-8", "replace")])
    print(json.dumps(dict(starts=len(REFERENCE), runs=2 * len(REFERENCE) + 8, failed=failed)))
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, nargs="?", help="new folder for the builds and report.json, outside the repository")
    parser.add_argument("--reference", type=Path, metavar="EVALUATOR")
    args = parser.parse_args()
    if (args.folder is None) == (args.reference is None):
        parser.error("either a new folder or --reference")
    if args.reference:
        return reference(args.reference)
    args.folder.mkdir()
    build, _ = a1_offer.workshop(args.folder)

    def one(job):
        name, (document, limit), mode, observer, edits, *late = job
        program = build("%s, %s" % (name, observer), document, mode, [*edits, SMALL] if document["start"].startswith("account-") else [*edits, *(late[0] if late else [])])
        code, text, err, live = a1_offer.child(program, a1_emit.prepare(a1_offer.raw(document), observer)[1])
        due = KEPT["calls-broken" if late else document["start"]][observer]
        words = "loom limit: %s\nm1 child: %s\n" % (limit, limit.split(" at ")[0]) if " at " in limit else "m1 child: %s\n" % limit if limit else ""
        got = [code, text.count("\n"), hashlib.sha256(text.encode("utf-8")).hexdigest()]
        same = got == due and err == words and live.get("blocks_allocated") == live.get("blocks_freed")
        if " at " in limit:
            same = same and all(a1_compare.diagnostic(err.replace("\n", "\r\n").encode("utf-8"), code, text.encode("utf-8"), {}).values())
        return dict(case="%s, %s, %s" % (name, mode, observer), ok=same != bool(edits), seen=got + [err])
    jobs = [(d["start"], (d, limit), m, o, []) for d, limit in STARTS for m in ("production", "development") for o in ("ordinary", "linked-exact")]
    calls = next(d for d, _ in STARTS if d["start"] == "calls")
    jobs += [(what, (calls, words), m, o, [], broken) for what, words, broken in LATE for m in ("production", "development") for o in ("ordinary", "linked-exact")]
    twins = [("twin: " + name, next(s for s in STARTS if s[0]["start"] == where), "production", "ordinary", [edit]) for name, edit, where in TWINS]
    twins += [("twin: the limit hides that " + what, (calls, words), "production", "ordinary", [HIDES], broken) for what, words, broken in LATE]
    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(one, jobs))
        if all(r["ok"] for r in rows):  # the twins edit the text that the rows have judged
            rows += pool.map(one, twins)
    # E4-e: `refused:` only where the start is at fault, not where the offer is that of another start or its frame is broken.
    held, other = (next(s[0] for s in STARTS if s[0]["start"] == n) for n in ("hold-shl", "record-shl"))
    program, right = build("words of a refusal", held, "production", []), a1_emit.prepare(a1_offer.raw(held), "ordinary")[1]
    for what, wire, words in (("another start", a1_emit.prepare(a1_offer.raw(other), "ordinary")[1], "m1 child: image or offer\n"), ("two frames", right + right, "m1 child: expected one nonempty JSON frame followed by LF and EOF\n"),
                              ("a stop at an unknown moment", right.replace(b'"after":"hold"', b'"after":"held"'), "refused: image or offer\nm1 child: image or offer\n")):
        got = a1_offer.child(program, wire)[:3]
        rows.append(dict(case="the words for " + what, ok=[*got] == [2, "", words], seen=[*got]))
    failed = messages() + [r for r in rows if not r["ok"]]
    (args.folder / "report.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print(json.dumps(dict(starts=len(STARTS), runs=len(rows), twins=sum(r["case"].startswith("twin: ") for r in rows), failed=failed)))
    return 1 if failed or not rows else 0


if __name__ == "__main__":
    sys.exit(main())
