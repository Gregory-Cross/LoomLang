"""One plain start for each profile name of the reference evaluator, reference against image. python -B profile_names.py NEW_FOLDER
python -B profile_names.py --reference EVALUATOR    runs the starts there again and compares the table. Nothing is built

Hold the shared build and run slots and the memory cap. The names come from the reference's text (program.ml): every name with a list
of prices in `rows`, and every other text that ends in -pair. A name without a row in profile_names.json fails, and so does a row
without a name, or a name in the compiler's tables that the reference lacks. The start is one definition that gives back its argument.
A row has the exit of the evaluator, the SHA-256 of its stream for each observer, and one of three kinds:
  answer     The image prints the reference's stream: a run, or the report of a name without prices.
  refusal    The reference refuses the start, and the image refuses its offer.
  not taken  The reference runs the start. The writer refuses the name, and the image refuses an offer that has it. This is no agreement.
A twin has an edited table, reference text, writer or runtime, and must be seen to fail."""
import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine")]
import a1_emit
import a1_offer
import a2_subject
import calls
from runtime_finds import BACK, METERED, MODES, OBSERVERS, OUTER, POOL, balanced, first, offered

REFERENCE = HERE.parents[2] / "reference/ocaml/src/program.ml"
KINDS = ("answer", "refusal", "not taken")
sha = lambda b: hashlib.sha256(b).hexdigest()


def names_of(text):
    """The names in the reference's text. `rows` has one line for each name, or for several, and ends with a line for all others."""
    found = re.search(r"^let rows = function\n(.*?)^  \| _ -> \[\]$", text, re.M | re.S)
    if not found:
        raise SystemExit("program.ml: `rows` has another form")
    priced = [re.findall(r'"([^"]*)"', line.split("->")[0]) for line in found[1].splitlines() if line.lstrip().startswith("|")]
    if not priced or not all(priced):
        raise SystemExit("program.ml: a line of `rows` has another form")
    return {name for line in priced for name in line} | set(re.findall(r'"([^"\s]+-pair)"', text))


def unmatched(text, table):
    """What is wrong with the names, or nothing."""
    names, rows = names_of(text), [row["name"] for row in table]
    ours = {*a2_subject.EDITIONS, *calls.REFERENCE_ROWS, *calls.A1_ROWS, *a1_emit.PROFILES, *a1_emit.OUTSIDE}
    return [*("no row: " + n for n in sorted(names - set(rows))), *("no such name in the reference: " + n for n in sorted({*rows, *ours} - names)),
            *("two rows: " + n for n in sorted({n for n in rows if rows.count(n) > 1})), *("kind: " + r["name"] for r in table if r["kind"] not in KINDS)]


def start(profile):
    if a1_emit.edition_name(profile) == "E1":  # with a reading, the reference wants the edition in the key
        return first(BACK, POOL, profile, **dict(METERED, fixture_key="OWN/OWN@" + a1_emit.edition()) if profile in calls.UNARY_PROFILES else {})
    made = a1_offer.start(dict(o=4, k=6), a1_offer.RETURN, profile=profile)
    return dict(made, builtin_pool=[]) if profile in a1_emit.E3_PROFILES else made


def seen(build, profile, mode, edits=()):
    """What the writer says, and what the image does with the offer: the writer's, or one written here if it gives none."""
    made, found = start(profile), {}
    image = build("%s %r" % (profile, list(edits)), made, mode, list(edits))
    for observer in OBSERVERS:
        try:
            said, wire = "", a1_emit.prepare(a1_offer.raw(made), observer)[1]
        except ValueError as e:
            said, wire = str(e), offered(made, observer)
        found[observer] = (said, *a1_offer.child(image, wire))
    return found


def wrong(row, found):
    """The first difference between a row and what was seen, or None."""
    for observer, (said, code, out, err, live) in found.items():
        want = row["streams"][observer]
        if (row["exit"] == 0) != (want is not None) or (row["kind"] == "refusal") != (row["exit"] != 0):
            return [observer, "the row's kind, exit and stream don't agree"]
        if row["kind"] == "answer":
            good = (said, code, err) == ("", 0, "") and sha(out.encode("utf-8")) == want
        else:
            good = (code, out, err) == (2, "", OUTER) and said == ("outside edition 1: " + row["name"] if row["kind"] == "not taken" else "")
        if not good or not balanced(live):
            return [observer, said, code, err[-200:], out[-200:]]
    return None


@contextmanager
def without_names():
    kept, a1_emit.OUTSIDE = a1_emit.OUTSIDE, ()
    try:
        yield
    finally:
        a1_emit.OUTSIDE = kept


def twins(build, text, table):
    by = {row["name"]: row for row in table}
    line = '  | "b2-pair" -> '
    if text.count(line) != 1:
        raise SystemExit("program.ml: the line of b2-pair")
    yield "a name without a row", unmatched(text, [r for r in table if r["name"] != "b11-pair"]) == ["no row: b11-pair"]
    for new in ("c1-pair", "another"):
        yield "the reference has a new name, " + new, unmatched(text.replace(line, '  | "%s" -> ["entry"]\n' % new + line), table) == ["no row: " + new]
    yield "a row without a name", unmatched(text, [*table, dict(by["b2-pair"], name="c1-pair")]) == ["no such name in the reference: c1-pair"]
    yield "two rows for a name", unmatched(text, [*table, by["b2-pair"]]) == ["two rows: b2-pair"]
    yield "a refused name counted as an answer", wrong(dict(by["b4-pair"], kind="answer"), seen(build, "b4-pair", "production")) is not None
    yield "an answer counted as not taken", wrong(dict(by["b2-pair"], kind="not taken"), seen(build, "b2-pair", "production")) is not None
    one = '    if (!strcmp(o->profile,"b11-pair")) return false;\n'
    two = '    if (!strcmp(o->profile,"b4-pair") || !strcmp(o->profile,"b8-pair")) return false;\n'
    for name, old in (("b11-pair", one), ("b4-pair", two), ("b8-pair", two)):
        got = seen(build, name, "production", [("m1_runtime.c", old, "")])
        yield "an image that takes " + name, wrong(by[name], got) is not None and all(x[1] == 0 for x in got.values())
    with without_names():
        for name in ("b4-pair", "b8-pair"):
            got = seen(build, name, "production")
            yield "a writer that takes " + name, wrong(by[name], got) is not None and all(x[0] == "" for x in got.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, nargs="?", help="new folder for the builds and report.json, outside the repository")
    parser.add_argument("--reference", type=Path, help="the reference evaluator")
    options = parser.parse_args()
    if (options.folder is None) == (options.reference is None):
        parser.error("either a folder or --reference")
    began, text = time.perf_counter(), REFERENCE.read_text(encoding="utf-8")
    table = json.loads((HERE / "profile_names.json").read_bytes())
    report = [dict(case="the names", bad=unmatched(text, table))]
    if options.reference:
        for row in table:
            document = start(row["name"])
            raw, key = a1_offer.raw(document), document.get("fixture_key", document["batch"] + "/" + document["start"]) + ("/metered" if "reading" in document else "")
            for observer in OBSERVERS:
                got = subprocess.run([str(options.reference), key, observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
                same = got.returncode == row["exit"] and (sha(got.stdout) if got.stdout else None) == row["streams"][observer]
                report.append(dict(case="the reference: %s, %s" % (row["name"], observer), bad=[] if same else [got.returncode, sha(got.stdout), got.stderr.decode("utf-8", "replace")[-200:]]))
    else:
        options.folder.mkdir()
        build = a1_offer.workshop(options.folder)[0]
        for row in table:
            for mode in MODES:
                bad = wrong(row, seen(build, row["name"], mode))
                report.append(dict(case="%s, %s: %s" % (row["name"], mode, row["kind"]), bad=bad or []))
        report += [dict(case="twin: " + name, bad=[] if noticed else ["not noticed"]) for name, noticed in twins(build, text, table)]
    failed = [r for r in report if r["bad"]]
    summary = dict(seconds=round(time.perf_counter() - began, 1), names=len(table), kinds={k: sum(r["kind"] == k for r in table) for k in KINDS},
                   rows=len(report), twins=sum(r["case"].startswith("twin") for r in report), failed=len(failed))
    if options.folder:
        (options.folder / "report.json").write_text(json.dumps(dict(summary, rows=report), indent=1) + "\n", encoding="utf-8", newline="\n")
    for r in failed:
        print("BAD", ascii(json.dumps(r))[:600])
    print(json.dumps(summary))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
