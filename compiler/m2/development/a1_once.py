"""The line of a payment takes four parts of the ready line of a stop (`ONCE` in a1_records.c). Is every byte still there, wherever storage grows and wherever a record ends?
python -B a1_once.py NEW_FOLDER               hold the build and run slots and the memory cap
python -B a1_once.py --reference EVALUATOR    the pinned digests against the evaluator, in a second. Nothing is built

Two starts, one of edition 3 and one of edition 4. Each image reads three numbers from the blanks before its offer: which request for storage is refused (a4_storage.py), and
the longest record. No text is compared with itself: the due text is the evaluator's, by its digest, and then changed as the page says.
  growth   the batch's name has 1 to 1,024 letters. So every place of each line comes to lie where the storage of a line grows, at 1,024 and at 2,048 bytes
  length   the longest record is 200 bytes, and so on to the longest line and two more: the stream ends before the first line that is longer, exit 3, `record bytes`
  ready    the room for a value is refused and all later requests too: the ready line of the stop goes out whole, since it was spelled before the hold and asks for nothing
The twins are images with a fault in just these places. Each must be seen."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_emit
import a1_offer
import a4_ends
import a4_storage

RECORDS, RUNTIME, CHILD = "m1_records.c", "m1_runtime.c", "child.c"
# number of lines and SHA-256 of the evaluator's stream, for the start as it is, and of its stream for a stop `memory guard` at `hold` of each event that makes a value
KEPT = {
    "a3b-pair": dict(whole=[18, "cb032127c6034e9512c111499daf85a135ccc4212948e3940bbc2497901774eb"],
                     p=[9, "fef9d209f325964baa8ccdcc04ebd0a2f4a3f6bea1a7849d29c6315bc51bff20"],
                     t=[15, "3822edd876ebb5cd6a37634eb9c5d4edfa8960b669694d643e1caccfe4cda60f"]),
    "a4-pair": dict(whole=[20, "df0da8dc4b14ec8be9cd6502286ebd88ecfe9b24f5b031d114825f8e7578d0d9"],
                     u=[8, "a074dfeda1dbdb47ba72f49dd20cf4ce58dea709f641e3c775aeb1953856a8e6"],
                     p=[11, "e75b914ab23c75e51369780d25ccd1415706e5f3ef1592a0afbbbb8053586fa4"],
                     t=[17, "d42c9e6d6ed2ad0a41f96056689e7aff9856ad042dce52b04fbfb7592f49caa6"]),
}
READ = "    storage_from(bytes, length);\n"
LONGEST = [("a1.h", "#include <stdint.h>\n", "#include <stdint.h>\nextern size_t once_longest;\n#define A1_RECORD_BYTES once_longest\n"),
           (RECORDS, "static void append(line *l, const char *s, size_t n) {\n", "size_t once_longest;\nstatic void append(line *l, const char *s, size_t n) {\n"),
           (CHILD, READ, READ + "    extern size_t once_longest;\n    once_longest = 0;\n    for (size_t i = 0; i < length && (bytes[i] == ' ' || bytes[i] == '\\t' || bytes[i] == '\\r'); ++i) once_longest += bytes[i] == '\\r';\n    if (!once_longest) once_longest = 4000000;\n")]
SEND = "    line *send=r->pending.data?&r->pending:e.state==HOST?&r->fallback:&record;\n"
# name, edit, the check that must complain
TWINS = [
    ("a part loses its last byte where storage is nearly used up", (RECORDS, "#define END(k) l->part[k].to=l->length; }", "#define END(k) l->part[k].to=l->length-(k==3 && l->length>=l->capacity-40); }"), "growth"),
    ("a line may be one byte too long if a part ends there", (RECORDS, "n > l->limit - l->length)", "n > l->limit - l->length + (n>99))"), "length"),
    ("the line of a stop is spelled when it is needed", (RUNTIME, SEND, "    if (e.state==HOST && !r->controlled) { r->fallback.length=0; a1_record(r,f,&e,&r->fallback); }\n" + SEND), "ready"),
    ("a line without a ready one takes the last one's parts", (RECORDS, "ok && e->lined?", "ok && r->fallback.part[3].to?"), "growth"),
]


def start(profile, stop=None):
    """h(x) = the greater of x and x+1 out of a pair, by a call; in edition 4 a product too."""
    of = lambda n: ["local", "h." + n]
    sites = dict(l=["let", "p", "c"], p=["tuple", ["a", "s"]], a=of("x"), s=["prim", "add", ["u", "o"]], u=of("x"), o=["literal", "one"],
                 c=["case_of", "t", "order", [[0, "g"]], "b"], t=["prim", "compare", ["v", "w"]], v=of("x"), w=["literal", "nine"], g=["get", "i", "j"], i=of("l"), j=["literal", "one"], b=of("x"))
    if profile == "a4-pair":
        sites.update(u=["prim", "mul", ["y", "z"]], y=of("x"), z=["literal", "nine"])
    document = a4_ends.start("once", dict(r=["call", "h", ["q"]], q=["local", "d.x"]), "r", dict(x=5, one=1, nine=9))
    document["context"]["descriptors"]["profile"] = profile
    document["program"]["definitions"]["h"] = dict(parameters=["x"], root="l", sites=sites)
    if stop:
        document["context"]["schedule"] = dict(selection=["h", stop, 1], after="hold", cause="memory guard")
    return document


PROFILES = {"a3b-pair": ("p", "t"), "a4-pair": ("u", "p", "t")}  # the events that make a value and say the same route in both kinds of stop (E4-e)


def offered(document, before=""):
    return before.encode() + a1_emit.prepare(a1_offer.raw(document), "ordinary")[1]


def checked(build, profile, label, edits, checks=("growth", "length", "ready")):
    """What is wrong with one image. In edition 4, where the lines are made by the same text, each eighth length is enough."""
    step = 1 if profile == "a3b-pair" else 8
    bad, begin = [], start(profile)
    program = build(label, begin, "production", [*a4_storage.COUNTING, *LONGEST, *edits])
    run = lambda document, before="": a4_storage.run(program, offered(document, before))
    code, whole, err, requests, _, kept = run(begin)
    if [code, err, a4_storage.digest(whole), kept] != [0, "", KEPT[profile]["whole"], ""]:
        return ["%s: the start itself: exit %d, %r" % (profile, code, err)], 1
    lines, runs = whole.splitlines(True), 1
    name = '"batch":"%s"' % begin["batch"]
    if "growth" in checks:
        for n in range(1, 1025, step):
            longer = "B" * n
            got = run(dict(begin, batch=longer))
            runs += 1
            if got[:3] != (0, whole.replace(name, '"batch":"%s"' % longer), ""):
                bad.append("%s, growth: a name of %d letters: exit %d" % (profile, n, got[0]))
    if "length" in checks:
        size = [len(x.encode("utf-8")) for x in lines]
        for longest in range(200, max(size) + 3, step):
            fit = next((k for k, s in enumerate(size) if s > longest), len(size))
            got = run(begin, "\r" * longest)
            runs += 1
            if got[1] != "".join(lines[:fit]) or got[0] != (0 if fit == len(size) else 3) or (fit < len(size) and "record bytes\n" not in got[2]):
                bad.append("%s, length: at most %d bytes: exit %d after %d lines, due %d" % (profile, longest, got[0], got[1].count("\n"), fit))
    if "ready" in checks:
        stops = {}
        for site in PROFILES[profile]:
            document = start(profile, site)
            text = run(document)[1].replace(json.dumps(document["context"]["schedule"], separators=(",", ":"), sort_keys=True), '"no-external-interruption"')
            if a4_storage.digest(text) != KEPT[profile][site]:
                bad.append("%s, ready: the ordered stop at %s isn't the evaluator's" % (profile, site))
            stop = next(k for k, x in enumerate(text.splitlines()) if '"phase":"HostStop"' in x)
            stops[stop] = "".join(text.splitlines(True)[:stop + 1])
        seen = set()
        for n in range(1, requests + 1):
            code, text, err, _, who, kept = run(begin, " " * n + "\t")
            runs += 1
            at = text.count("\n")
            if who == "allocate_block" and at - 1 in stops:  # what follows the stop finds no room either, so the last word is `record storage`
                seen.add(text)
                if text != stops[at - 1] or code != 3 or err != "m1 child: record storage\n" or kept:
                    bad.append("%s, ready: request %d refused with all later ones: %d lines, exit %d, %r" % (profile, n, at, code, err))
        if len(seen) != len(stops):
            bad.append("%s, ready: %d of %d stops were seen" % (profile, len(seen), len(stops)))
    return bad, runs


def reference(evaluator):
    failed = []
    for profile, sites in PROFILES.items():
        for site in (None, *sites):
            wire = a1_offer.raw(start(profile, site))
            run = subprocess.run([str(evaluator), "ENDS/once", "ordinary", "program-stdin", str(len(wire))], input=wire, capture_output=True, timeout=60)
            got = [run.returncode, *a4_storage.digest(run.stdout.decode("utf-8").replace(json.dumps(start(profile, site)["context"]["schedule"], separators=(",", ":"), sort_keys=True), '"no-external-interruption"'))]
            if got != [0, *KEPT.get(profile, {}).get(site or "whole", [])]:
                failed.append([profile, site or "whole", got])
    print(json.dumps(dict(failed=failed)))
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
    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(lambda profile: checked(build, profile, profile, []), PROFILES))
        failed = [line for bad, _ in rows for line in bad]
        # The twins edit the text that is judged above, so they come only after a clean run.
        twins = [] if failed else list(pool.map(lambda t: checked(build, "a3b-pair", "twin: " + t[0], [t[1]], (t[2],)), TWINS))
    missed = [t[0] for t, (bad, _) in zip(TWINS, twins) if not bad]
    report = dict(runs=sum(r[1] for r in rows + twins), twins=len(twins), missed=missed, failures=len(failed), failed=failed[:20])
    (args.folder / "report.json").write_text(json.dumps(dict(report, seen=[bad[:3] for bad, _ in twins]), indent=1), encoding="utf-8")
    print(json.dumps(report))
    return 1 if failed or missed or len(twins) != len(TWINS) else 0


if __name__ == "__main__":
    sys.exit(main())
