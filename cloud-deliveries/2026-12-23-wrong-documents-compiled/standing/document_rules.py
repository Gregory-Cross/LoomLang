"""Every rule of a start document, at every station on the way into an image. python -B document_rules.py NEW_FOLDER [--starts A,B] [--no-twins] [--jobs N]
python -B document_rules.py --reference EVALUATOR [--renew]     asks the evaluator again, and with --renew writes the table. Nothing is built

Hold the shared build and run slots and the memory cap. wrong_documents.py makes the documents: a right start for each compiled profile and each way of
the writer, and from it one document for each way to break each rule. document_rules.json has for each document one letter for each of:
  o l  what the evaluator does with it, ordinary and linked-exact: R refuses, A answers (a run or a report)
  p e  the writer's two parts, a1_emit.prepare and a1_bundle.bundle: R refuses, B breaks off with a Python error, - takes it
  g    the gate of editions 2 and 3, asked alone (its reader, its resolver, its judge): R refuses, S sends it and expects a refusal, W waits, - takes it, . edition 1
  i j  the image of the right start, given an offer that nobody checked: R refuses, X stops, A answers. No offer can show a fault of
       the program. If the writer takes such a document, its own image is built and asked: r x a. Else there is a point
A document that the evaluator refuses and that the writer and the image both let through is a GAP. Any other letter than the table's is reported, too, so a
check that goes is seen also where another station repeats it. Where image and evaluator both answer, the streams must be equal.
A new rule: the table has every refusal and every report in the reader's text with its number of places, and a digest of that text. A new text without
documents, or any change of a condition, fails here until the evaluator has been asked again.
Its place is compiler/m2/development. Until then it finds that folder from cloud-deliveries/<this delivery>/standing, or LOOM_M2 names compiler/m2."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
M2 = Path(os.environ["LOOM_M2"]).resolve() if "LOOM_M2" in os.environ else HERE.parent if (HERE.parent / "machine").exists() else HERE.parents[2] / "compiler/m2"
MACHINE = Path(os.environ.get("LOOM_RULES_M2", M2))  # a twin of the writer or of the gate has a folder of its own
sys.path[:0] = [str(HERE), str(M2 / "development"), str(MACHINE / "machine"), str(MACHINE / "integration")]
import wrong_documents as documents  # noqa: E402
import a1_bundle  # noqa: E402
import a1_emit  # noqa: E402
import p2_receive  # noqa: E402
import p2_receive_e3  # noqa: E402
import p2_resolve  # noqa: E402

READER = HERE.parents[2] / "reference/ocaml/src"
TABLE = HERE / "document_rules.json"
OBSERVERS, MODES = ("ordinary", "linked-exact"), ("production", "development")
sha = lambda b: hashlib.sha256(b).hexdigest()
PYTHON = (KeyError, TypeError, AttributeError, IndexError, RecursionError, AssertionError)


# The reader's text.

QUOTED = r'"((?:[^"\\]|\\.)*)"'
REFUSES = r"\b(?:fail|fail_at|bad)\b"


def bare(text):
    """Without comments and without what only the probe image runs."""
    for begin, end in ((r"\(\* probe only \*\)", r"\(\* end probe only \*\)"), (r"\(\* B15 probe \*\)", r"\(\* end probe \*\)")):
        text = re.sub(begin + ".*?" + end, " ", text, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"\(\*.*?\*\)", " ", text, flags=re.S))


def reading():
    """The part of the evaluator that decides whether a document runs: json_in.ml, and program.ml up to the run and from `evaluate` on."""
    whole = bare((READER / "program.ml").read_text(encoding="utf-8"))
    cut = [whole.find(mark) for mark in ("module Values", "let evaluate")]
    if min(cut) < 0:
        raise SystemExit("program.ml: another form")
    return [bare((READER / "json_in.ml").read_text(encoding="utf-8")), whole[:cut[0]], whole[cut[1]:]]


def refusals(parts):
    """Each text of a refusal or a report, and in how many places it stands."""
    found = Counter()
    for part in parts:
        for m in re.finditer(REFUSES, part):
            rest = part[m.end():m.end() + 900]
            other = re.search(REFUSES, rest)
            said = [t for t in re.findall(QUOTED, rest[:other.start()] if other else rest) if " " in t]
            found.update(said[:1])
        found.update("report: " + m[1] for m in re.finditer(r'(?:\b(?:located_only|flat_only|fault|at|note|located "\w+"|report "\w+"|report|configuration) |"detail", str )"([a-z]+(?:-[a-z]+)+)"', part))
    return dict(sorted(found.items()))


def printed(text):
    return re.compile(".*?".join(map(re.escape, re.split("%[sdcS]", text.replace('\\"', '"')))), re.S)


# The stations.

def offer(document, subject, observer):
    """The offer that this document would be, if nobody had looked at it, or None if its top is no object."""
    d = document if isinstance(document, documents.Doc) else documents.Doc(document)
    if type(d.body) is not dict:
        return None
    tail = dict(format="M2-offer-1", subject=subject, observer=observer)
    kept = {k: v for k, v in d.body.items() if k != "program"}
    for k in [k for k in kept if isinstance(k, str) and k in tail]:  # the offer then has this member twice
        kept[documents.Raw(json.dumps(k))] = kept.pop(k)
    return documents.raw(documents.Doc({**kept, **tail}, d.before, d.after), True)


def takes(work):
    try:
        work()
        return "-"
    except ValueError:
        return "R"
    except PYTHON:
        return "B"


def gate(name, wire, data, right):
    if documents.edition(name) == 1:
        return "."
    part = p2_receive_e3 if documents.edition(name) == 3 else p2_receive
    found = part.read(right if wire is None else wire)
    if type(found) is not part.Offer:
        return "R"
    try:
        program = p2_resolve.resolve(data, documents.RIGHT[name]["context"]["descriptors"]["profile"], p2_resolve.Budget(10_000_000, 100_000_000))
    except ValueError:
        return "R"
    except PYTHON:
        return "B"
    return {"Refusal": "R", "Several": "S", "Unsupported": "W"}.get(type(part.judge(found, program.entry, program.definitions)).__name__, "-")


def station_letters(name):
    """p, e and g for every document of a start, the digest of the documents, and how many bytes they have."""
    subject = json.loads(a1_emit.prepare(documents.raw(documents.RIGHT[name], True), "ordinary")[1])["subject"]
    right = offer(documents.RIGHT[name], subject, "ordinary")
    letters, h = [], hashlib.sha256()
    for _, _, d in documents.wrong(name):
        data = documents.raw(d)
        h.update(b"%d:" % len(data) + data)
        wire = offer(d, subject, "ordinary")
        letters.append(takes(lambda: a1_emit.prepare(data, "ordinary")) + takes(lambda: a1_bundle.bundle(data, "production", None, 0)) + gate(name, None if wire == right else wire, data, right))
    return name, letters, h.hexdigest(), subject


def sent(image, wires, jobs):
    """i, j and the streams' digests: [(letters, digests)]. None: nothing to send."""
    import a1_offer

    def one(wire):
        if wire is None:
            return ".", None
        try:
            code, out, err, live = a1_offer.child(image, wire)
        except UnicodeDecodeError:  # it printed a text that is no UTF-8
            return "?", None
        balanced = live.get("evidence") == "ok" and live.get("blocks_allocated") == live.get("blocks_freed")
        return ("A" if code == 0 else "R" if code == 2 and not out else "X") if balanced else "?", sha(out.encode("utf-8"))[:16] if code == 0 else None
    with ThreadPoolExecutor(jobs) as pool:
        got = list(pool.map(one, wires))
    return [(got[k][0] + got[k + 1][0], got[k][1:] + got[k + 1][1:]) for k in range(0, len(got), 2)]


def own(name, build, letters, images, jobs):
    """The images' letters, with those of a document's own image where the writer takes a program that is not the right start's."""
    bound = lambda d: (d["program"], d["declarations"], d["context"]["descriptors"]["profile"])  # what an image is made for
    todo = []
    for i, (a, (b, _), (_, _, d)) in enumerate(zip(letters, images, documents.wrong(name))):
        if a[:2] == "--" and "A" not in b:
            d = json.loads(documents.raw(d).decode("utf-8"))
            if b == ".." or bound(d) != bound(documents.RIGHT[name]):
                todo.append((i, d))
    with ThreadPoolExecutor(2) as pool:
        built = pool.map(lambda x: build("%s %d" % (name, x[0]), x[1], "production", []), todo)
        for (i, d), image in zip(todo, built):
            (letter, digests), = sent(image, [a1_emit.prepare(documents.raw(d), o)[1] for o in OBSERVERS], jobs)
            images[i] = letter.lower(), digests
    return images


def wires(name, subject):
    right = [offer(documents.RIGHT[name], subject, o) for o in OBSERVERS]
    out = []
    for _, _, d in documents.wrong(name):
        pair = [offer(d, subject, o) for o in OBSERVERS]
        out += [None, None] if pair == right else pair
    return out


# The evaluator.

def key(name, document):
    """The purchase key that fits the document, or that of its right start."""
    s = documents.RIGHT[name]
    try:
        d = json.loads(documents.raw(document).decode("utf-8"))
        made = (d["fixture_key"] if type(d.get("fixture_key")) is str else d["batch"] + "/" + d["start"]) + ("/" + d["reading"] if type(d.get("reading")) is str else "")
        if "\0" not in made:
            return made
    except (ValueError, *PYTHON):
        pass
    return s.get("fixture_key", "B/S") + ("/metered" if "reading" in s else "")


def asked(job):
    evaluator, name = job
    rows, said = [], Counter()
    for _, _, d in [(None, None, documents.RIGHT[name]), *documents.wrong(name)]:
        data, row = documents.raw(d), []
        for o in OBSERVERS:
            p = subprocess.run([evaluator, key(name, d), o, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=60)
            if p.returncode not in (0, 2):
                raise SystemExit("the evaluator ends with %d" % p.returncode)
            if p.returncode:
                said[p.stderr.decode("utf-8", "replace")] += 1
            else:
                said.update('report: ' + m for m in re.findall(r'"detail":"([a-z-]+)"', p.stdout.decode("utf-8")) if '"kind":"pre-entry"' in p.stdout.decode("utf-8"))
            row.append(None if p.returncode else sha(p.stdout)[:16])
        rows.append(row)
    return name, rows, said


# Texts of the reader that no document of these starts can meet, and why. A text that a document does meet needs no line here.
ELSEWHERE = {
    "another profile": ("B11 writes only option.0 of an empty tuple", "expected a B11 natural", "non-unary call at %s.%s is outside the B4 trial", "cyclic occurrence", "occurrence walk bound", "shared local has incompatible binders",
                        "site %s.%s takes %s.%s, an analysis after following let bodies", "the argument forms reached their bound", "the operand %s.%s of %s at %s.%s may end in an unmatched call",
                        "report: absent-argument-contribution", "report: incomplete-branch-coverage", "report: missing-price-row"),
    "guard_mode, which no profile here has": ("a result map must give", "condition outside parameter vector", "conditions on an implicitly", "invalid parameter position", "membership outside parameter vector", "the guarded program uses",
                                              "the trial's top entry", "unknown result map", "unknown result record", "unpriced or inconsistent test arity", "supplied membership needs", "report: missing-membership-test"),
    "the first argument, which is no part of a document": ("the key differs from", "unknown observer"),
    "json_in.ml refuses a repeated member before it": ("a definition is written twice", "a pool reference is written twice"),
    "another check comes before it": ("the pages define no report",),
}


def table_of(names, evaluator, jobs):
    """The whole table, asked again."""
    with ProcessPoolExecutor(jobs) as pool:
        answers = {n: (rows, said) for n, rows, said in pool.map(asked, [(evaluator, n) for n in names])}
    said = sum((s for _, s in answers.values()), Counter())
    texts = {}
    for text, places in refusals(reading()).items():
        exact = printed(text)
        met = sum(n for m, n in said.items() if exact.search(m))
        why = "" if met else next((w for w, starts in ELSEWHERE.items() if any(text.startswith(s) for s in starts)), "NOBODY")
        texts[text] = [places, "met" if met else why]
    return answers, texts


# Twins: a check taken out of one station. (station, name, file, old, new, start whose documents must show it, rule that must show it)
TWINS = [
    ("writer", "an escaped string", "machine/a1_emit.py", '    require(b"\\\\" not in raw,name+" escaped string")\n', "", "b3", "T01"),
    ("writer", "a numeral's spelling", "machine/a1_emit.py", '        require(re.fullmatch("0|[1-9][0-9]*",digits),name+" numeral")\n', "", "b2one", "T06"),
    ("writer", "a repeated member", "machine/a1_emit.py", '    require(len(d)==len(pairs),"duplicate key")\n', "", "a2", "T07"),
    ("writer", "the members of a program, one definition", "machine/a1_emit.py", '    require(set(g)<={"entry","definitions"},"Read program members")\n', "", "a1one", "S21"),
    ("writer", "the members of a definition", "machine/calls.py", '        require(set(definition) <= {"parameters", "root", "sites"}, "Read definition members")\n', "", "b3", "S22"),
    ("writer", "a reading makes definitions unary", "machine/calls.py", '        require(all(len(d["parameters"]) == 1 for d in data["program"]["definitions"].values()), "Read unary definition")\n', "", "b3met", "G08"),
    ("writer", "the members of a start", "machine/a1_emit.py", '    require(set(d)==(E3_MEMBERS if name=="E3" else E2_MEMBERS),name+" members")\n', "", "a2", "S02"),
    ("writer", "a mark in a choice's name", "machine/choices.py", "        require(not any(mark in name for mark in MARKS),", "        require(True,", "a3a", "G21"),
    ("writer", "a literal without an entry", "machine/a1_emit.py", 'require(site[0]!="literal" or site[1] in d["pool"],', "require(True,", "b13", "G32"),
    ("gate", "a mapping without an entry", "integration/p2_receive.py", '        _check(mapping[handle] in pool, "a mapping without an entry", "admissions", handle)\n', "        pass\n", "a2tuple", "G17"),
    ("gate", "a high zero", "integration/p2_receive_e3.py", '            _check(digits[-1] == "1" or digits == "0", "a high zero", "pool", label, 2)\n', "", "a3b", "S29"),
    ("reader", "an escape", "child.c", "#define ESCAPES false", "#define ESCAPES true", "b3", "T01"),
    ("reader", "a leading zero", "child.c", "    if (zero && digit(peek(w))) return NULL;\n", "", "a2", "T05"),
    ("reader", "what follows the offer", "child.c", " || (blanks(w),w->next!=w->end) ||", " ||", "a3a", "T10"),
    ("reader", "two equal answer codes", "child.c", "strcmp(w->offer.accept,w->offer.reject)!=0", "1", "b13", "S11"),
    ("reader", "a surrogate", "child.c", "           !(*scalar >= 0xd800 && *scalar <= 0xdfff);\n}\n\nstatic void emit_utf8", "           true;\n}\n\nstatic void emit_utf8", "a2tuple", "T03"),
    ("reader", "a high zero", "child.c", " || (n > 1 && digits[n - 1] == '0')", "", "a3b", "S29"),
    ("first checks", "export", "m1_runtime.c", 'strcmp(o->export_name,"b") || ', "", "a2", "G04"),
    ("first checks", "the label of the hash", "m1_runtime.c", ' || strcmp(o->hash,"H0")', "", "a3a", "S06"),
    ("first checks", "the key of a reading", "m1_runtime.c", "return k && !strncmp(k,o->batch,b)", "return k || !strncmp(k,o->batch,b)", "a1one", "G02"),
    ("first checks", "a handle that names nothing", "m1_runtime.c", "        if (!found) return M1_INVALID;\n", "", "b2", "G17"),
    ("first checks", "a stop's site", "m1_runtime.c", "        if (!STRUCTURAL(im->nodes[i].op) && ", "        if (", "a3a-stop", "G12"),
    ("first checks", "an entry in itself", "m1_runtime.c", '        if (c->state[child]==OPEN) return fail(r,"catalogue: an entry contains itself");\n', '        if (c->state[child]==OPEN) { ++c->next[i]; continue; }\n', "a2", "G14"),
]


def edited(folder, at, old, new):
    """A copy of compiler/m2 with one text changed, for the stations that are Python."""
    shutil.copytree(M2, folder, ignore=shutil.ignore_patterns("development", "frozen", "__pycache__"))
    path = folder / at
    text = path.read_bytes().decode("utf-8")
    if text.count(old) != 1:
        return None
    path.write_bytes(text.replace(old, new).encode("utf-8"))
    return folder


def twin(build, out, k, row, table, subjects):
    """What went wrong, or how many documents have shown the fault."""
    station, name, at, old, new, start, rule = row
    want = unpacked(table["starts"][start]["letters"])
    rules = [r for r, _, _ in documents.wrong(start)]
    if station in ("writer", "gate"):
        folder = edited(out / ("twin-%d" % k), at, old, new)
        if folder is None:
            return "the text is not there once"
        made = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), "--letters", start], capture_output=True, text=True, env=dict(os.environ, LOOM_M2=str(M2), LOOM_RULES_M2=str(folder)))
        shutil.rmtree(folder)
        if made.returncode:
            return made.stderr[-300:]
        differ = [i for i, (a, b) in enumerate(zip(want, json.loads(made.stdout)[1])) if a[2:5] != b]
    else:
        try:
            image = build("twin " + name, documents.RIGHT[start], "production", [(at, old, new)])
        except SystemExit as e:
            return str(e)
        differ = [i for i, (a, (b, _)) in enumerate(zip(want, sent(image, wires(start, subjects[start]), 3))) if a[5:7].isupper() and a[5:7] != b]
    return len(differ) if any(rules[i] == rule for i in differ) else "not noticed: %d other letters, none at %s" % (len(differ), rule)


def text_twins():
    """A rule that is new in the reader's text, and one whose condition alone has changed."""
    parts, old = reading(), "if s.definitions = [] then fail"
    if parts[1].count(old) != 1:
        return [("a new rule in the reader's text", "the text is not there once"), ("a changed condition", "the text is not there once")]
    new = [parts[0], parts[1].replace(old, 'if List.length s.definitions > 9 then fail "/program/definitions" "too many definitions"; ' + old), parts[2]]
    other = [parts[0], parts[1].replace(old, "if List.length s.definitions < 2 then fail"), parts[2]]
    return [("a new rule in the reader's text", "" if refusals(new) != refusals(parts) else "not noticed"),
            ("a changed condition", "" if refusals(other) == refusals(parts) and other != parts else "not noticed")]


def packed(letters):
    """Equal neighbours as one: "RRRR.R. 12"."""
    out = []
    for word in letters:
        if out and out[-1][0] == word:
            out[-1][1] += 1
        else:
            out.append([word, 1])
    return ["%s %d" % tuple(x) for x in out]


def unpacked(rows):
    return [word for word, n in map(str.split, rows) for _ in range(int(n))]


def judge(name, letters, digests, table):
    """What is wrong with a start's documents, one line for each."""
    want, given = unpacked(table["starts"][name]["letters"]), table["starts"][name]["answers"]
    bad = []
    for i, ((rule, what, _), a, b) in enumerate(zip(documents.wrong(name), want, letters)):
        for k, o in enumerate(OBSERVERS):
            if a[k] == "R" and b[0] == b[1] == "-" and b[3 + k] in ".AXax?":
                bad.append(dict(case=f"GAP {rule} {name}: {what} ({o})", letters=[a, a[:2] + b]))
            stream = given.get(str(i))
            if stream and b[3 + k] in "Aa" and stream[k] and digests[i][k] != stream[k]:
                bad.append(dict(case=f"OTHER STREAM {rule} {name}: {what} ({o})", letters=[a, a[:2] + b]))
        if a[2:] != b:
            bad.append(dict(case=f"letters {rule} {name}: {what}", letters=[a, a[:2] + b]))
    return bad


def renewed(evaluator, names, jobs, out):
    """The table from the evaluator and from the stations as they are now."""
    import a1_offer
    answers, texts = table_of(names, evaluator, jobs)
    build = a1_offer.workshop(out)[0]
    with ProcessPoolExecutor(jobs) as pool:
        stations = {n: (letters, digest, subject) for n, letters, digest, subject in pool.map(station_letters, names)}
    made = {}
    for n in names:
        letters, digest, subject = stations[n]
        rows = answers[n][0]
        images = own(n, build, letters, sent(build(n, documents.RIGHT[n], "production", []), wires(n, subject), 3), 3)
        whole = ["".join("A" if x else "R" for x in ref) + a + i for ref, a, (i, _) in zip(rows[1:], letters, images)]
        made[n] = dict(documents=len(letters), sha256=digest, right=rows[0], letters=packed(whole),
                       answers={str(i): ref for i, (ref, w) in enumerate(zip(rows[1:], whole)) if any(ref) and "A" in w[5:].upper()})
    return dict(reader=sha("\0".join(reading()).encode("utf-8")), texts=texts, starts=made)


def write(table):
    TABLE.write_text(json.dumps(table, ensure_ascii=False, separators=(",", ":")).replace('"starts":{', '"starts":{\n').replace('}},"', '}},\n"').replace('],"', '],\n"') + "\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, nargs="?", help="new folder for the builds and report.json, outside the repository")
    parser.add_argument("--reference", help="the evaluator")
    parser.add_argument("--renew", action="store_true", help="with --reference and a folder: write document_rules.json")
    parser.add_argument("--letters", help=argparse.SUPPRESS)
    parser.add_argument("--starts", default=",".join(documents.RIGHT))
    parser.add_argument("--no-twins", action="store_true")
    parser.add_argument("--jobs", type=int, default=4)
    options = parser.parse_args()
    if options.letters:
        print(json.dumps(station_letters(options.letters)))
        return 0
    names, began = options.starts.split(","), time.perf_counter()
    if options.renew:
        options.folder.mkdir()
        write(renewed(options.reference, list(documents.RIGHT), options.jobs, options.folder))
        return 0
    table, report = json.loads(TABLE.read_text(encoding="utf-8")), []
    texts = refusals(reading())
    for text in sorted(texts.keys() | table["texts"].keys()):
        places, met = table["texts"].get(text, [0, ""])
        if places != texts.get(text, 0):
            report.append(dict(case="the reader's text: " + text, differ="%d places in the table, %d in the reader. Is there a document for it?" % (places, texts.get(text, 0))))
        elif met == "NOBODY":
            report.append(dict(case="the reader's text: " + text, differ="no document meets it"))
    if table["reader"] != sha("\0".join(reading()).encode("utf-8")):
        report.append(dict(case="the reader's text", differ="it has changed. Ask the evaluator again: --reference"))
    twins = [] if options.no_twins else text_twins()
    report += [dict(case="twin: " + name, differ=said) for name, said in twins if said]
    if options.reference:
        answers, _ = table_of(names, options.reference, options.jobs)
        for n in names:
            old = table["starts"][n]
            new = ["".join("A" if x else "R" for x in ref) for ref in answers[n][0][1:]]
            report += [dict(case=f"the evaluator, {rule} {n}: {what}", differ=[a[:2], b]) for (rule, what, _), a, b in zip(documents.wrong(n), unpacked(old["letters"]), new) if a[:2] != b]
            report += [dict(case=f"the evaluator, right start {n}", differ=[old["right"], answers[n][0][0]])] * (old["right"] != answers[n][0][0])
            report += [dict(case=f"the evaluator, a stream of {n}", differ=[i, ref, answers[n][0][1 + int(i)]]) for i, ref in old["answers"].items() if ref != answers[n][0][1 + int(i)]]
        count = dict(documents=sum(table["starts"][n]["documents"] for n in names))
    else:
        import a1_offer
        options.folder.mkdir()
        seen = {}  # by which documents each twin was noticed
        build, subjects, count = a1_offer.workshop(options.folder)[0], {}, Counter()
        with ProcessPoolExecutor(options.jobs) as pool:  # all of it before the first thread, since a process that has threads must not fork
            stations = list(pool.map(station_letters, names))
        with ThreadPoolExecutor(3) as builders:
            images = {(n, m): builders.submit(build, n, documents.RIGHT[n], m, []) for n in names for m in MODES}
            for n, letters, digest, subject in stations:
                subjects[n], row = subject, table["starts"][n]
                if digest != row["sha256"] or len(letters) != row["documents"]:
                    report.append(dict(case="the documents of " + n, differ="others than the table's. Ask the evaluator again: --reference, --renew"))
                    continue
                # Without this a rig that refuses everything would look healthy.
                for m in MODES:
                    for o, stream in zip(OBSERVERS, row["right"]):
                        code, out, err, live = a1_offer.child(images[n, m].result(), a1_emit.prepare(documents.raw(documents.RIGHT[n], True), o)[1])
                        if (code, err, sha(out.encode("utf-8"))[:16]) != (0, "", stream):
                            report.append(dict(case=f"the right start {n}, {m}, {o}", differ=[code, err[-200:], out[-200:]]))
                got = own(n, build, letters, sent(images[n, "production"].result(), wires(n, subject), 3), 3)
                whole = [a + i for a, (i, _) in zip(letters, got)]
                report += judge(n, whole, [d for _, d in got], table)
                count.update(documents=len(whole), offers=sum(2 for w in whole if w[3] != "."), own_images=sum(w[3].islower() for w in whole), rights=4)
            if not options.no_twins:
                rows = [(k, t) for k, t in enumerate(TWINS) if t[5] in subjects]
                for (k, t), said in zip(rows, builders.map(lambda x: twin(build, options.folder, *x, table, subjects), rows)):
                    count["twins"] += 1
                    if type(said) is int:
                        seen[f"{t[0]}: {t[1]}"] = f"{said} documents of {t[5]}, rule {t[6]}"
                    else:
                        report.append(dict(case=f"twin of the {t[0]}: {t[1]}", differ=said))
                count["twins"] += len(twins)
        (options.folder / "twins.json").write_text(json.dumps(seen, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        (options.folder / "report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for r in report[:40]:
        print("BAD", ascii(json.dumps(r, ensure_ascii=False))[:400])
    print(json.dumps(dict(seconds=round(time.perf_counter() - began, 1), starts=len(names), texts=len(texts), **count, gaps=sum(r["case"].startswith("GAP") for r in report), failed=len(report))))
    return int(bool(report))


if __name__ == "__main__":
    sys.exit(main())
