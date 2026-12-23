"""The frozen tables of E3 against the compiler, the comparer and the gate. No build and no image.

python -B a1_e3_rows.py rows [--part K/N]          every row: its files, its offer and subject as the writer makes them, its floors, the words of its
                                                   refusal, and what the gate answers to the build's own record
python -B a1_e3_rows.py stand-in NEW_DIR           launches of the real launcher on rows of E3. The child is the stand-in of a1_sparse.py
python -B a1_e3_rows.py faults                     one wrong thing planted for each check of `rows`: each must be found
python -B a1_e3_rows.py reopen [--evaluator SHA256] [--file PATH ...]
                                                   the rows that must be bought again: those of another evaluator than this one, and those that rest
                                                   on a named file, or on one whose bytes changed. PATH is from compiler/m2
Exit 0 if every case gives what is expected. `reopen` exits 1 if it names a row."""
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import a1_e2_rows as E
S = E.S
sys.path.insert(0, str(S.M2 / "integration"))
import p2_gate
import p2_receive_e3 as e3
import p2_runs
from p2_receive import Enter, Report, Several

NEW, sha = S.NEW, S.sha
SUITES = ("E3-A3A", "E3-A3B")
IMAGE = b"no image"


def folder(suite):
    return S.FROZEN / "addenda" / suite


def table(suite):
    return json.loads((folder(suite) / "CONTROLS.json").read_bytes()), json.loads((S.FLOORS / (suite + ".json")).read_bytes())


def ending(stream):
    last = json.loads(stream[stream.rfind(b"\n", 0, -1) + 1:]) if stream else None
    return "refusal" if last is None else "report" if last["kind"] == "pre-entry" else "return" if "result" in last["projection"] else "cut"


class Start:
    """What the compiler makes of one start, once for all its rows."""
    def __init__(self, raw):
        self.raw, self.words, self.record, self.meta = raw, None, None, None
        kept = []
        try:
            self.meta = {mode: S.a1_emit.emit(raw, mode, None, kept.append)[1] for mode in ("production", "development")}
        except (ValueError, KeyError) as error:
            self.words = str(error)
        self.records = kept


def judged(row, start, files, side):
    """The faults of one row, as texts. files(name) gives the bytes of a file of the row."""
    raw, stream = files("source"), files("stream")
    end = ending(stream)
    good = lambda test, why: None if test else why
    if not all(len(files(name)) == row[name]["bytes"] and sha(files(name)) == row[name]["sha256"]
               for name in ("source", "stream", "reference_stderr", "subject", "emitted_offer") if "sha256" in row.get(name, {})):
        yield "other bytes than the row's"
        return
    yield good(row["exit"] == (2 if end == "refusal" else 0) and bool(stream) != (row["exit"] == 2), "exit and stream")
    kind = p2_runs.exception(row, files("reference_stderr"))
    if "sha256" not in row["emitted_offer"]:
        got = NEW.build_refusal(row, raw)
        yield good(kind == p2_runs.NO_OFFER and got["row_pass"], "the writer's refusal: " + got["reason"])
        return
    subject, wire, fields = S.a1_emit.prepare(raw, row["observer"])
    yield good(wire == files("emitted_offer"), "the writer's offer")
    yield good(subject == files("subject"), "the writer's subject")
    yield good((fields["key"], fields["profile"]) == (row["fixture_key"], row["profile"]), "key or profile")
    try:
        whole = S.a1_emit.whole_floors(row, side, stream)
        triples = S.a1_emit.floor_triples(whole, side["source_index"], row, stream, False)
        done = S.a1_emit.completed(row, stream, triples)
        yield good(done["terminal_class"] in NEW.ENDINGS or row["exit"] == 2, "terminal class")
        yield good(all(a <= b for x, y in zip(triples, triples[1:]) for a, b in zip(x, y)), "a floor that falls")
    except ValueError as error:
        yield "floors: " + str(error)
    if row["exit"]:
        try:
            words, _ = NEW.matching(NEW.REFUSALS_E3, row, S.FROZEN)
            yield good(words is None or words != b"m1 child: image or offer\r\n", "words that are no fault of the document")
        except ValueError as error:
            yield "the reference's words: " + str(error)
    meta = start.meta and start.meta[row["build_mode"]]
    if meta is None:
        yield "the writer refuses a row with an offer: " + start.words
        return
    said = meta["export"].startswith("none: the program has a ground")
    yield good(said == bool(row.get("only_reports")), "only_reports")
    if kind is not None:
        yield good(kind == p2_runs.REFUSAL, "the kind of exception: " + kind)
        return
    yield good(said or meta["export"] == sha(start.records[0]) == row["subject"]["sha256"], "the build's own record")
    answer = p2_gate.release(wire=files("emitted_offer"), row=row, start=raw, frame=files("emitted_offer"), record=None if said else start.records[0],
                             manifest=meta, approved=sha(IMAGE), image=IMAGE)
    if type(answer) is not (p2_gate.OnlyReports if said else p2_gate.Release):
        yield "the gate withholds: %s %s" % (getattr(answer, "part", "another kind"), getattr(answer, "reason", ""))
        return
    got = answer.answer
    want = Report(stream) if end == "report" else Several(int(files("reference_stderr").split()[4])) if end == "refusal" else Enter()
    yield good(got == want, "the gate's answer: %s" % type(got).__name__)
    if "least_grant" in row:
        yield good(end == "return", "a least grant of a run that doesn't return")


def rows(part="1/1"):
    k, n = map(int, part.split("/"))
    seen, bad = Counter(), []
    # The evaluator that the runner of this tree pins. A table that rests on another one must be bought again.
    pinned = S.re.search(r'"regular": \(\d+, "([0-9a-f]{64})"\)', (S.M2.parents[1] / "reference/ocaml/run.py").read_text(encoding="utf-8"))[1]
    for suite in SUITES:
        controls, floors = table(suite)
        source = floors["source"]
        raw = (folder(suite) / "CONTROLS.json").read_bytes()
        if (source["bytes"], source["sha256"]) != (len(raw), sha(raw)) or len(floors["rows"]) != len(controls["rows"]):
            bad.append((suite, "the floors of another table"))
        seen["rows in " + suite] = len(controls["rows"])
        names = [(r["variant"], r["observer"], r["build_mode"]) for r in controls["rows"]]
        if len(set(names)) != len(names):
            bad.append((suite, "two rows with one name"))
        other = sum(r["rests_on"]["evaluator"] != pinned for r in controls["rows"])
        if other:
            bad.append((suite, "%d rows of another evaluator than the pinned one" % other))
        for item in changed(controls["files"]):
            bad.append((suite, "changed since the purchase: " + item))
        for i in range(0, len(names), 4):
            if i // 4 % n != k - 1:
                continue
            group = controls["rows"][i:i + 4]
            start = Start((folder(suite) / group[0]["source"]["path"]).read_bytes())
            for j, row in enumerate(group, i):
                files = lambda name: (folder(suite) / row[name]["path"]).read_bytes()
                faults = [f for f in judged(row, start, files, floors["rows"][j]) if f]
                seen["checked"] += 1
                seen[p2_runs.exception(row, files("reference_stderr")) or ("only reports: " if p2_runs.silent(row) else "gated: ") + ending(files("stream"))] += 1
                bad.extend((suite, row["receipt"], f) for f in faults)
    return seen, bad


def changed(files):
    return [path for path, item in files.items() if not (S.M2 / path).exists() or sha((S.M2 / path).read_bytes()) != item["sha256"]]


def reopen(argv):
    image, named = None, []
    while argv:
        word, value, *argv = argv
        if word == "--evaluator":
            image = value
        elif word == "--file":
            named.append(value)
        else:
            raise SystemExit(__doc__)
    total = 0
    for suite in SUITES:
        controls, _ = table(suite)
        known = {path for r in controls["rows"] for path in r["rests_on"]["files"]}
        stale = set(named) & known | set(changed(controls["files"]))
        hit = [r for r in controls["rows"] if image is not None and r["rests_on"]["evaluator"] != image or stale & set(r["rests_on"]["files"])]
        total += len(hit)
        for r in hit:
            print(suite, r["receipt"])
        print(json.dumps(dict(suite=suite, rows=len(controls["rows"]), reopened=len(hit), evaluators=sorted({r["rests_on"]["evaluator"] for r in controls["rows"]}), files=sorted(stale))))
    return int(bool(total))


def faults():
    """A wrong thing for each check of `judged`, on one returning row, one reported one and one refused one."""
    out = []
    controls, floors = table("E3-A3B")
    def pick(want, **more):
        for i, r in enumerate(controls["rows"]):
            if ending((folder("E3-A3B") / r["stream"]["path"]).read_bytes()) == want and all(bool(r.get(k)) == v for k, v in more.items()):
                return i
    def case(name, i, text, row=None, side=None, files=None, start=None):
        r = controls["rows"][i]
        base = {n: (folder("E3-A3B") / r[n]["path"]).read_bytes() for n in ("source", "stream", "reference_stderr", "subject", "emitted_offer")}
        made = dict(base, **(files(base) if files else {}))
        r = dict(r, **(row(r) if row else {}))
        for n in (files(base) if files else {}):
            r[n] = dict(r[n], bytes=len(made[n]), sha256=sha(made[n]))
        begun = start(Start(made["source"])) if start else Start(made["source"])
        s = json.loads(json.dumps(floors["rows"][i]))
        found = [f for f in judged(r, begun, made.__getitem__, side(s) if side else s) if f]
        ok = found == [] if text is None else any(f.startswith(text) for f in found)
        out.append(dict(case=name, expected=text, found=found, result="pass" if ok else "FAIL"))
    back, line, no = pick("return"), pick("report", only_reports=False), pick("refusal", only_reports=False)
    for i, name in ((back, "a return"), (line, "a report"), (no, "a refusal"), (pick("report", only_reports=True), "a report of the program")):
        case("as frozen: " + name, i, None)
    def swap(name, old, new):
        def change(base):
            if base[name].count(old) < 1:
                raise ValueError("no such text: %r" % old)
            return {name: base[name].replace(old, new, 1)}
        return change
    case("another observer in the offer", back, "the writer's offer", files=swap("emitted_offer", b'"observer":"ordinary"', b'"observer":"linked-exact"'))
    case("another version in the subject", back, "the writer's subject", files=swap("subject", b"P2-2", b"P2-1"))
    case("a file of another size", back, "other bytes", row=lambda r: dict(stream=dict(r["stream"], bytes=1)))
    case("exit 2 beside a stream", back, "exit and stream", row=lambda r: dict(exit=2))
    case("another key", back, "key or profile", row=lambda r: dict(fixture_key="x/y"))
    def later(s):
        s["triples"][-1] = [0, 0, 0]
        return s
    case("a floor that falls", back, "a floor that falls", side=later)
    case("a floor too few", back, "floors: ", side=lambda s: dict(s, triples=s["triples"][:-1]))
    case("the row says that it only reports", back, "only_reports", row=lambda r: dict(only_reports=True))
    def other_record(s):
        s.records[0] = s.records[0][:-1] + b"x"
        return s
    case("the build has another record", back, "the build's own record", start=other_record)
    case("the build has another record, and the gate sees it", back, "the gate withholds: build", start=other_record)
    case("another report", line, "the gate's answer: Report", files=swap("stream", b'"category":"', b'"category":"x'))
    case("a stream of a run for a reported start", line, "the gate's answer: Report", files=lambda base: dict(stream=(folder("E3-A3B") / controls["rows"][back]["stream"]["path"]).read_bytes()))
    case("unknown words of the reference", no, "the reference's words: ", files=lambda base: dict(reference_stderr=b"evaluator: some other fault\n"))
    # reopen: a changed evaluator opens exactly the rows that rest on it, and a changed file exactly its rows.
    import contextlib, io
    def lines(*argv):
        with contextlib.redirect_stdout(io.StringIO()) as text:
            code = reopen(list(argv))
        said = [json.loads(x) for x in text.getvalue().splitlines() if x.startswith("{")]
        return code, [x["reopened"] for x in said]
    a, b = (table(suite)[0]["rows"] for suite in SUITES)
    images = {r["rests_on"]["evaluator"] for r in a}, {r["rests_on"]["evaluator"] for r in b}
    of = lambda rows, path: sum(path in r["rests_on"]["files"] for r in rows)
    jumps, page = "development/a1_jumps.json", "editions/E3/EDITION.md"
    for name, seen, want in (("nothing changed", lines(), (0, [0, 0])), ("one image for each table", [len(x) for x in images], [1, 1]),
                             ("the evaluator of a3a-pair", lines("--evaluator", *images[0]), (1, [0, len(b)])), ("another evaluator", lines("--evaluator", "0" * 64), (1, [len(a), len(b)])),
                             ("a file of N3", lines("--file", jumps), (1, [0, of(b, jumps)])), ("the edition's page", lines("--file", page), (1, [len(a), len(b)]))):
        out.append(dict(case="reopen: " + name, expected=want, found=seen, result="pass" if seen == want else "FAIL"))
    return out


class Bench(E.Bench):
    """A row of E3 with the stand-in child."""
    suite = "E3-A3B"

    def __init__(self, root, control, mode="production", suite=None):
        self.suite = suite or self.suite
        self.folder, self.known, self.side = folder(self.suite), table(self.suite)[0]["rows"], self.suite + ".json"
        super().__init__(root, control, mode)


def stand_in(root):
    """The comparer and the launcher on whole launches: what a right image would give, and wrong ones."""
    out, benches = [], {}
    first = {}
    for r in table("E3-A3B")[0]["rows"]:
        if r["observer"] == "ordinary" and "sha256" in r["emitted_offer"]:
            end = ending((folder("E3-A3B") / r["stream"]["path"]).read_bytes())
            first.setdefault((end, bool(r.get("only_reports")), r["reference_stderr"]["sha256"] if end == "refusal" else ""), r["control"])
    pick = lambda end, only=False, text=b"": next(c for (e, o, s), c in first.items() if (e, o) == (end, only) and (
        not text or text in (folder("E3-A3B") / next(r for r in table("E3-A3B")[0]["rows"] if r["control"] == c)["reference_stderr"]["path"]).read_bytes()))

    def ask(name, control, child, want, gate="released", suite=None, mode="production"):
        key = suite, control, mode
        if key not in benches:
            benches[key] = Bench(root / ("bench-%d" % len(benches)), control, mode, suite)
        b = benches[key]
        receipt = b.launch(S.re.sub(r"\W+", "-", name), child(b), lambda s: None)
        got = b.judge(NEW.compare, receipt)
        seen = [(receipt.get("gate") or {}).get("decision"), *([got["raised"]] if "raised" in got else [got.get(k) for k in ("conclusion", "row_pass", "reason")])]
        # Each launch has written down what it was to be, before anything else. Nothing came out of the child too early, and no byte is lost.
        path = Path(receipt["attempt"]["path"])
        kept = (sha(path.read_bytes()) == receipt["attempt"]["sha256"], receipt.get("before_release") == dict(stdout=0, stderr=0, live=0), receipt["stdout"]["discarded"] == 0)
        ok = seen == [gate, *want] and kept == (True, True, True)
        out.append(dict(case=name, control=control, expected=[gate, *want], observed=seen, kept=kept, result="pass" if ok else "FAIL"))
    good = ["agreement", True, None]
    for mode in ("production", "development"):
        ask("a return, " + mode, pick("return"), lambda b: b.child(), good, mode=mode)
    ask("a cut", pick("cut"), lambda b: b.child(), ["incomplete", True, None])
    ask("a report", pick("report"), lambda b: b.child(), good)
    ask("a report of the program", pick("report", True), lambda b: b.child(), good, gate="only reports")
    select = next(r["control"] for r in table("E3-A3B")[0]["rows"] if r["origin"] == "E3/mixed:BareArg")
    ask("an owner of a selection too few", select, lambda b: b.child(live=dict(b.decoded, owners_acquired=b.decoded["owners_acquired"] - 1, owners_released=b.decoded["owners_released"] - 1,
        final_acquired=b.decoded["final_acquired"] - 1, final_released=b.decoded["final_released"] - 1)), ["agreement", False, None])
    ask("a wrong record", select, lambda b: b.child(stdout=b.reference.replace(b'"commit_ordinal":2', b'"commit_ordinal":3', 1).hex()), [E.MISMATCH, False, "unexpected stream"])
    screen = pick("refusal", text=b"live primitive operand")
    said = lambda b: (NEW.matching(NEW.REFUSALS_E3, b.row, S.FROZEN)[0] or b"").decode()[10:-2]
    ask("the screen's words", screen, lambda b: b.refusal(said(b)), good, gate="excepted")
    ask("the screen's words, written by hand", "Direct", lambda b: b.refusal("analysis as a live primitive operand at d.n2"), good, gate="excepted")
    ask("the screen's words with another site", screen, lambda b: b.refusal(said(b) + "9"), [E.MISMATCH, False, "refusal text"], gate="excepted")
    ask("image or offer is no fault of the document", screen, lambda b: b.refusal("image or offer"), [E.MISMATCH, False, "refusal text"], gate="excepted")
    several = next(r["control"] for r in table("E3-A3B")[0]["rows"] if r["exit"] == 2 and b"pre-entry faults" in (folder("E3-A3B") / r["reference_stderr"]["path"]).read_bytes())
    ask("several faults", several, lambda b: b.refusal((b.folder / b.row["reference_stderr"]["path"]).read_text(encoding="utf-8")[9:-1]), good,
        gate="only reports" if next(r for r in table("E3-A3B")[0]["rows"] if r["control"] == several).get("only_reports") else "released")
    # a3a-pair: words of the catalogue and of the envelope.
    for control in ("gate-bad-reserved-label", "high-zero-010", "broken-and-unknown", "faults-100001", "gate-malformed-selection"):
        ask("the words of " + control, control, lambda b: b.refusal(said(b)), good, gate="excepted", suite="E3-A3A")
    return out


def main(argv):
    mode, *rest = argv or [""]
    if mode in ("rows", "reopen", "faults", "stand-in") and not any(folder(suite).exists() for suite in SUITES):
        print("NOT RUN: there is no frozen table of E3 in this tree")
        return 3
    if mode == "rows" and (not rest or rest[0] == "--part" and len(rest) == 2):
        seen, bad = rows(*rest[1:])
        for b in bad[:40]:
            print(ascii(b)[:600])
        print(json.dumps(dict(seen, faults=len(bad))))
        return int(bool(bad) or not seen["checked"])
    if mode == "reopen":
        return reopen(rest)
    if mode == "faults" and not rest or mode == "stand-in" and len(rest) == 1 and Path(rest[0]).is_absolute() and not Path(rest[0]).exists():
        if mode == "stand-in":
            Path(rest[0]).mkdir()
        out = faults() if mode == "faults" else stand_in(Path(rest[0]))
        failed = [r for r in out if r["result"] != "pass"]
        for r in failed:
            print(ascii(json.dumps(r, ensure_ascii=False))[:900])
        print(json.dumps(dict(cases=len(out), failed=len(failed))))
        return int(bool(failed) or len(out) < 10)
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
