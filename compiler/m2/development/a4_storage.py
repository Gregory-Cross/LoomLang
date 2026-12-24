"""Storage that runs out in a product or a division of a4-pair, at every request in turn. In each run everything must be given back.
python -B a4_storage.py NEW_FOLDER               hold the build and run slots and the memory cap
python -B a4_storage.py --reference EVALUATOR    a4_storage.json against the evaluator, in a second. Nothing is built

The images are compiled from edited texts: malloc, calloc, realloc and free are counted, with the function that asked. The offer begins with n blanks, which the
reader of the offer passes over. The n-th request from the decoding of the offer on is refused, and with a tab after the blanks every later one too. n goes from 1 to the last
request of the whole run. So one image serves for each n, and nothing but the pinned compiler is needed. What the C library asks for itself isn't counted.
A run with a refused request must end with exit 3. Its stream is the beginning of the evaluator's, or it has the program's own stop `memory guard` at an event that has its
FullHold, and is then the beginning of the evaluator's stream for a stop that the start orders there (E4-e). If the buffer of the digits finds no room, stderr names that limit
with the site and the visit, and the stream ends before the event, also where the construction would then be refused (E4-e, "No room for the workspace").
a4_storage.json has for each start and observer the number of lines and the SHA-256 of the evaluator's stream, and of its stream for a stop at `hold` with the cause `memory guard`
of each event. The text for a comparison comes from the image, by the same two ways, and must have that digest first.
The twins are images with a fault in the ways out. Each must be seen."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_emit
import a1_offer
import a4_ends

KEPT = json.loads((HERE / "a4_storage.json").read_text(encoding="utf-8"))
OBSERVERS, GUARD = ("ordinary", "linked-exact"), "memory guard"
X, Y, MUCH = 2**64 + 5, 2**33 + 1, 10**6
# name: operation, operands, C, whether a buffer is asked for, whether the event gets its FullHold
CASES = {"mul": ("mul", X, Y, MUCH, True, True), "funded": ("divmod", X, Y, MUCH, True, True), "short": ("divmod", Y, X, MUCH, False, True), "zero": ("divmod", X, 0, MUCH, False, True),
         "mul-refused": ("mul", X, Y, 5, True, False), "funded-refused": ("divmod", X, Y, 5, True, False), "zero-refused": ("divmod", X, 0, 2, False, False)}
NAT, CHILD, EVENT, RUNTIME = "m1_nat.h", "child.c", "a4_event.h", "m1_runtime.c"
FUNCTIONS = """#include <stdlib.h>
#include <malloc.h>
void *asked_malloc(size_t size,const char *who);
void *asked_calloc(size_t count,size_t size,const char *who);
void *asked_realloc(void *old,size_t size,const char *who);
void given_back(void *p);
"""
MACROS = """#define malloc(size) asked_malloc(size,__func__)
#define calloc(count,size) asked_calloc(count,size,__func__)
#define realloc(old,size) asked_realloc(old,size,__func__)
#define free(p) given_back(p)
"""
COUNTED = FUNCTIONS + """static struct { void *at; const char *who; } handed[4096];
static size_t asked,refuse_at; /* 0 until the offer is decoded */
static bool from_then_on,unseen;
static const char *refused="none";
static bool refuse(const char *who) {
    ++asked;
    if (!refuse_at || (from_then_on?asked<refuse_at:asked!=refuse_at)) return false;
    if (!strcmp(refused,"none")) refused=who;
    return true;
}
static void *noted(void *p,const char *who) {
    size_t i=0;
    if (!p) return p;
    while (i<sizeof handed/sizeof *handed && handed[i].at) ++i;
    if (i==sizeof handed/sizeof *handed) unseen=true;
    else { handed[i].at=p; handed[i].who=who; }
    return p;
}
static void left(void *p) {
    size_t i=0;
    if (!p) return;
    while (i<sizeof handed/sizeof *handed && handed[i].at!=p) ++i;
    if (i==sizeof handed/sizeof *handed) unseen=true;
    else handed[i].at=NULL;
}
void *asked_malloc(size_t size,const char *who) { return refuse(who)?NULL:noted(malloc(size),who); }
void *asked_calloc(size_t count,size_t size,const char *who) { return refuse(who)?NULL:noted(calloc(count,size),who); }
void *asked_realloc(void *old,size_t size,const char *who) {
    if (refuse(who)) return NULL;
    left(old);
    void *p=realloc(old,size);
    if (!p) unseen=true; /* a real lack of storage is no test */
    return noted(p,who);
}
void given_back(void *p) { left(p); free(p); }
static void storage_from(const unsigned char *bytes,size_t length) {
    size_t n=0;
    while (n<length && bytes[n]==' ') ++n;
    asked=0; refuse_at=n; from_then_on=n<length && bytes[n]=='\\t';
}
static void storage_told(void) {
    fprintf(stderr,"storage: requests %u, refused %s, kept",(unsigned)asked,refused);
    for (size_t i=0;i<sizeof handed/sizeof *handed;++i) if (handed[i].at) fprintf(stderr," %s",handed[i].who);
    fprintf(stderr,"%s\\n",unseen?" UNKNOWN":"");
}
""" + MACROS
READ = "    wire w = {.next = bytes, .end = bytes + length, .text = text};\n"
COUNTING = [(NAT, "#include <stdint.h>\n", "#include <stdint.h>\n" + FUNCTIONS + MACROS), (CHILD, '#include "live.h"\n', '#include "live.h"\n' + COUNTED),
            (CHILD, READ, "    storage_from(bytes, length);\n" + READ), (CHILD, "    return exit_code;\n", "    storage_told();\n    return exit_code;\n")]
BUFFERED, LIMIT = "digit buffer at d.n visit 1", "loom limit: digit buffer at d.n visit 1\nm1 child: digit buffer\n"
TOLD = re.compile(r"storage: requests (\d+), refused (\w+), kept((?: \w+)*)\n\Z")
BUFFER = 'if (!scratch) return A1_LIMITED(r,e->i,DIGITS,"digit buffer");'
PARTS = "static void discard_parts(run *r,event *e) {\n"
# name, edit, start, and words that a complaint must have
TWINS = [
    ("the buffer of a product isn't given back", (EVENT, "    free(scratch);\n", ""), "mul", "kept reckon"),
    ("the buffer of a division isn't given back", (EVENT, "    free(scratch);\n", ""), "funded", "kept reckon"),
    ("quotient and remainder stay if there is no room for the pair", (RUNTIME, PARTS, PARTS + "    (void)r; (void)e; return;\n"), "funded", "refused allocate_block: kept allocate_block"),
    ("no room for the buffer is told as a stop", (EVENT, BUFFER, "if (!scratch) { if (!prepare_stop(r,f,e)) return false; e->state=HOST; return true; }"), "funded", "refused reckon: the stream or stderr"),
    ("the same before a refusal", (EVENT, BUFFER, "if (!scratch) { if (!prepare_stop(r,f,e)) return false; e->state=HOST; return true; }"), "funded-refused", "refused reckon: the stream or stderr"),
]


def start(name, stop=None):
    op, x, y, construction, *_ = CASES[name]
    document = a4_ends.start(name, dict(n=["prim", op, ["a", "b"]], a=["local", "d.x"], b=["literal", "y"]), "n", dict(x=x, y=y))
    document["grant"] = dict(W=MUCH, C=construction)
    if stop:
        document["context"]["schedule"] = dict(selection=["d", stop, 1], after="hold", cause=GUARD)
    return document


def digest(text):
    return [text.count("\n"), hashlib.sha256(text.encode("utf-8")).hexdigest()]


def reference(evaluator):
    failed, runs = [], 0
    for name in CASES:
        for observer in OBSERVERS:
            for event, due in KEPT[name][observer].items():
                wire = a1_offer.raw(start(name, None if event == "whole" else event))
                run = subprocess.run([str(evaluator), "ENDS/" + name, observer, "program-stdin", str(len(wire))], input=wire, capture_output=True, timeout=60)
                got = [run.returncode, *digest(run.stdout.decode("utf-8"))]
                runs += 1
                if got != [0, *due]:
                    failed.append([name, observer, event, got])
    print(json.dumps(dict(starts=len(CASES), runs=runs, failed=failed)))
    return 1 if failed else 0


def offer(document, observer, blanks=""):
    return blanks.encode() + a1_emit.prepare(a1_offer.raw(document), observer)[1]


def run(program, wire):
    """Exit, stream, stderr without the last line, the number of requests, the function that was refused, and what was not given back."""
    code, text, err, live = a1_offer.child(program, wire)
    told = TOLD.search(err)
    if not told:
        return code, text, err, 0, "none", "without a word of the storage"
    kept = told[3].strip()
    if any(live.get(k, -1) != v for k, v in dict(evidence="ok", held_before_close=0, held_by_walk=0).items()) or any(
            live.get(a, -1) != live.get(b) for a, b in (("blocks_allocated", "blocks_freed"), ("owners_acquired", "owners_released"), ("pool_acquired", "pool_released_at_close"))):
        kept = (kept + " blocks or owners by the live record: " + json.dumps(live)).strip()
    return code, text, err[:told.start()], int(told[1]), told[2], kept


def judged(name, texts, seen):
    """What is wrong with a run in which a request was refused, or None, and how it ended."""
    code, text, err, _, who, kept = seen
    if who == "none" or kept or code != 3:
        return "no request was refused" if who == "none" else "kept " + kept if kept else "exit %d" % code, None
    if who == "reckon":  # the only thing that it asks for is the buffer
        before = "".join(texts["whole"].splitlines(True)[:3])  # entry, a and b
        return None if CASES[name][4] and [text, err] == [before, LIMIT] else "the stream or stderr isn't that of the limit: " + repr(err), BUFFERED
    if texts["whole"].startswith(text):
        return "stderr of another end: " + repr(err) if "loom limit" in err else None, "a beginning"
    for event, stop in texts.items():
        if stop.startswith(text):
            return None if err == "m1 child: %s\n" % GUARD or text != stop else "stderr of another end: " + repr(err), "stop at " + event
    return "the stream is neither a beginning of the record nor of a right stop", None


def tried(build, name, observer, label=None, edits=()):
    """All runs of one start: the complaints, the number of runs and how often each end was seen."""
    program = build(label or name, start(name), "production", [*COUNTING, *edits])
    texts, bad, ends, last = {}, [], Counter(), 0
    for event, due in KEPT[name][observer].items():
        document = start(name, None if event == "whole" else event)
        code, text, err, requests, _, kept = run(program, offer(document, observer))
        texts[event] = text.replace(json.dumps(document["context"]["schedule"], separators=(",", ":"), sort_keys=True), '"no-external-interruption"')
        if [code, err, digest(text)] != [0, "", due]:
            bad.append("%s, %s, %s: exit %d, stderr %r, %s" % (name, observer, event, code, err, digest(text)))
        if kept:
            bad.append("%s, %s, %s, refused none: kept %s" % (name, observer, event, kept))
        last = requests if event == "whole" else last
    for later in ("", "\t"):
        for n in range(1, last + 1):
            seen = run(program, offer(start(name), observer, " " * n + later))
            wrong, end = judged(name, texts, seen)
            ends[end] += 1
            if wrong:
                bad.append("%s, %s, request %d of %d%s, refused %s: %s" % (name, observer, n, last, " and all later" if later else "", seen[4], wrong))
    # A buffer is asked for once. The room for the result is there only after the FullHold, and without it the program stops itself.
    if ends[BUFFERED] != 2 * CASES[name][4] or (ends["stop at n"] > 0) != CASES[name][5]:
        bad.append("%s, %s: the ends %s" % (name, observer, dict(ends)))
    return bad, len(texts) + 2 * last, ends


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
    with ThreadPoolExecutor(3) as pool:
        jobs = [(name, observer) for name in CASES for observer in OBSERVERS]
        rows = list(pool.map(lambda job: tried(build, *job, label="%s, %s" % job), jobs))
        failed = [line for bad, _, _ in rows for line in bad]
        # The twins edit the text that is judged above, so they come only after a clean run.
        twins = [] if failed else list(pool.map(lambda t: tried(build, t[2], "ordinary", "twin: " + t[0], [t[1]]), TWINS))
    missed = [t[0] for t, (bad, _, _) in zip(TWINS, twins) if not any(t[3] in line for line in bad)]
    ends = dict(sum((e for _, _, e in rows), Counter()))
    report = dict(starts=len(CASES), runs=sum(r[1] for r in rows + twins), ends=ends, twins=len(twins), missed=missed, failures=len(failed), failed=failed[:20])
    (args.folder / "report.json").write_text(json.dumps(dict(report, failed=failed, seen=[t[0] for t in twins]), indent=1), encoding="utf-8")
    print(json.dumps(report))
    return 1 if failed or missed or not rows else 0


if __name__ == "__main__":
    sys.exit(main())
