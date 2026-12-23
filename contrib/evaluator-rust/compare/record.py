"""The event record, as far as the evaluator writes it.

    LOOM_REFERENCE=PATH python3 -B record.py [PROGRAMS]

A record is covered when it is the report of a start that is not entered, or when it has only paid
events and then a result. The evaluator has to give a covered record byte for byte, under both
observers. For a run with any other record it has to print nothing, give a reason and end with exit
code 3.

The documents are those of compiler/m2/editions/E3/tests, whose right records are stored there, the
start documents that the repository keeps elsewhere, and that many random programs for each profile,
once with all forms and once without let, analysis and rules. The reference gives the records of all
but the first group. Few of those with all forms are covered, so they run again with an entry that
only reads its parameter or a literal. Then come wrong numbers of bytes, and values of almost
100,000 levels, the most that a start can have.

The runner of the tests also judges those of its documents that end in a result under the ordinary
observer and are covered. In the end, copies of the crate with one bug each have to differ
somewhere, as in planted_bugs.py.
"""

import gzip
import json
import random
import subprocess
import sys
import tempfile
from collections import Counter
from itertools import product
from multiprocessing import Pool
from pathlib import Path

import evaluators
from evaluators import EDITION, REFERENCE, canonical, execute, key
from generate import Generator, spell
from planted_bugs import build
from random_programs import make
from starts import elsewhere

TESTS = EDITION / "tests"
OBSERVERS = ("ordinary", "linked-exact")
RIGHT_END = (3, "NOT A PASS: nothing that ran differs, but see NOT RUN and NOT BOUND above")
# UTF-16 has the second and the third in the other order.
ODD_NAMES = ["é⊕", "～", "𝄞\u2028", "x/y", "\x7f "]
BUGS = [
    ("record/run.rs", "a run that needs more gives the lines so far",
     "let value = self.evaluate(root)?;",
     "let Ok(value) = self.evaluate(root) else {\n"
     'return self.ledger.close(("result", Out::Null), Out::Null);\n};'),
    ("record/ledger.rs", "a stop of the schedule is passed over",
     'return missing("the schedule stops this run");', ""),
    ("record/ledger.rs", "the entry stands in activation 1",
     "activation.map_or(Out::Null, number)", "number(activation.unwrap_or(1))"),
    ("record/ledger.rs", "the sample has what was available before the event",
     "Some((debit.clone(), self.available.clone()));", "Some((debit.clone(), before.clone()));"),
    ("record/ledger.rs", "a selected event that never pays has the first grant as available",
     "((Nat::ZERO, Nat::ZERO), self.available.clone());", "((Nat::ZERO, Nat::ZERO), self.grant.clone());"),
    ("record.rs", "a zero that no root reaches is not seeded",
     "(0..start.pool.len()).find(|value| values.is_zero(*value))",
     "(0..start.pool.len()).find(|value| values.is_zero(*value) && *value == input)"),
    ("record.rs", "only the first head counts for the coverage",
     "rules.iter().any(Rule::is_unconditional)", "rules.iter().take(1).any(Rule::is_unconditional)"),
    ("record.rs", "profile a3a-pair has a meaning_manifest too",
     "if start.profile == Profile::A3b {", "if start.profile != Profile::A3b || true {"),
    ("record/run.rs", "the value of a call names the event in the body that gave it",
     "next = Next::Value(Supplied { paid: call.paid, ..supplied });",
     "let _ = call.paid;\nnext = Next::Value(supplied);"),
    ("record/run.rs", "the parameters are bound by the event before the call",
     "let bound_by_commit = self.ledger.next_commit();",
     "let bound_by_commit = self.ledger.next_commit().max(2) - 1;"),
    ("record/run.rs", "after a call the activation of the callee goes on",
     "self.activation = call.caller;", "let _ = call.caller;"),
    ("record/run.rs", "an open frame stands in the activation that runs now",
     '("activation", number(frame.activation)),', '("activation", number(self.activation.number)),'),
    ("record/run.rs", "the source of a literal names a zero as its value",
     "Out::Text(self.start.pool[*value].label)", "self.values.name(*value)"),
    ("record/run.rs", "an argument of a call has its site too",
     "if !matches!(form, Form::Call { .. }) {", "if true {"),
    ("record/run.rs", "an open tuple does not say what it has read",
     'members.push(("contribution_reads", self.contributions(frame)));', ""),
    ("record/run/primitives.rs", "the right digit is read before the left one",
     "[(index, 0), (index, 1)]", "[(index, 1), (index, 0)]"),
    ("record/run/primitives.rs", "the price of a difference has the width of a sum",
     "(names, prices::sub(a, b), a, x.monus(&y))", "(names, prices::sub(a, b), m, x.monus(&y))"),
    ("record/run/primitives.rs", "both digits are read only while both exist",
     "[x, y], 0..m, None", "[x, y], 0..a.min(b), None"),
    ("record/run/primitives.rs", "digits are compared from the lowest up",
     "let sweep = (first_difference.unwrap_or(0)..m).rev();",
     "let sweep = first_difference.unwrap_or(0)..m;"),
    ("record/run/primitives.rs", "a comparison reads on after the first difference",
     "let sweep = (first_difference.unwrap_or(0)..m).rev();", "let sweep = (0..m).rev();"),
    ("record/run/primitives.rs", "a paid comparison names its position check",
     '("result_source", source("order-case", reference)),',
     '("result_source", source("order-case", reference)),\n("position_check", Out::Text("unreached")),'),
    ("record/values.rs", "an order case always holds the built-in empty tuple",
     "none],\n            empty,", "none],\n            empty: pool.len(),"),
    ("record/run/primitives.rs", "every header of a tuple says its arity",
     "Content::Tuple(fields) if is_length", "Content::Tuple(fields) if is_length || true"),
    ("record/run/primitives.rs", "the length of a tuple tests its work alone",
     "let check = Check::Pair;", "let check = Check::Work;"),
    ("record/run/primitives.rs", "an index is read whatever its width is",
     "arity > 0 && i.bits() <= bits(arity as u64)", "arity > 0"),
    ("record/run/primitives.rs", "an index is read in an empty tuple too",
     "arity > 0 && i.bits() <= bits(arity as u64)", "i.bits() <= bits(arity as u64)"),
    ("record/run/primitives.rs", "a field gets a name of its own",
     "return (event, field);", "return (event, self.values.none.max(field));"),
    ("record/ledger.rs", "the hold of the work already holds the construction",
     "let unreserved = pair(&(self.available.0.clone(), before.1.clone()));",
     "let unreserved = pair(&self.available);"),
    ("record/ledger.rs", "the quote of a sum knows its construction",
     "requested = Out::List(vec![work, Out::Null]);", "let _ = (work, &mut requested);"),
    ("record/values.rs", "a wrong kind always gives the built-in none",
     "none: entry(&is_none).unwrap_or(pool.len() + 1),", "none: entry(&is_none).map_or(pool.len() + 1, |_| pool.len() + 1),"),
    ("record/values.rs", "a constant of the pool is used without a root",
     "rooted[*entry] && equal(", "(rooted[*entry] || true) && equal("),
    ("record/values.rs", "formed values are counted from zero",
     '("formed", Out::Number((i - 1).into()))', '("formed", Out::Number((i - 2).into()))'),
    ("record/run.rs", "a case has the count of the first choice of the document",
     "self.choices.count(choice).clone()", 'self.choices.count("option").clone()'),
    ("record/run.rs", "an open case is not listed",
     "if let Form::Call { target, .. } = form {\n", "if matches!(form, Form::Case { .. }) {\ncontinue;\n}\nif let Form::Call { target, .. } = form {\n"),
    ("record/values.rs", "the contribution of a tuple is its arity",
     "Content::Tuple(_) | Content::Case { .. } => 1,",
     "Content::Tuple(fields) => fields.len() as u64,\nContent::Case { .. } => 1,"),
    ("record/ledger.rs", "what is left names the pair before the hold",
     '("unreserved", pair(&self.available))', '("unreserved", pair(&before))'),
    ("record/values.rs", "slots are counted from zero",
     "Out::Number(position.into())", "Out::Number((position - 1).into())"),
    ("record/values.rs", "a part that stands twice in a tuple is read once",
     "self.next = Some(part);",
     "let earlier = &self.values.content(holder).parts()[..*done - 1];\n"
     "self.next = Some(part).filter(|part| !earlier.contains(part));"),
    ("output.rs", "members have the order of their names in UTF-16",
     "members.sort_by_key(|(name, _)| *name);",
     "members.sort_by_key(|(name, _)| name.encode_utf16().collect::<Vec<_>>());"),
    ("main.rs", "the number of bytes is not checked",
     "if text.len().to_string() != bytes {", "if bytes.is_empty() {"),
]


def run(program, document, observer, size=None):
    """The exit code, the record, and whether a reason was given."""
    size = str(len(document)) if size is None else size
    ended = execute([program, key(document), observer, "program-stdin", size], document)
    return ended.returncode, ended.stdout, ended.stderr != b""


def covered(record):
    """Whether the evaluator writes a record like this one."""
    for line in map(json.loads, record.splitlines()):
        if line["kind"] == "private-structure":
            return False
        if line["kind"] == "private-event":
            if [*line["terminal"]] != ["commit"]:
                return False
        if line["kind"] == "public-projection" and "result" not in line["projection"]:
            return False
    return True


def wanted(code, record):
    """The kind of a right answer, and what the evaluator has to answer."""
    if code == 2:
        return "refused", (2, b"", True)
    if code != 0:
        return "THE REFERENCE GAVE NO ANSWER", None
    if not covered(record):
        return "not covered", (3, b"", True)
    kind = "result" if b'"kind":"public-projection"' in record else "report"
    return kind, (0, record, False)


def stored():
    """The cases of the tests: (group, document, observer, size, kind, wanted answer), and the names
    for the runner."""
    with gzip.open(TESTS / "records.jsonl.gz") as file:
        records = {(name, observer): record for name, observer, record in map(json.loads, file)}
    cases, names = [], []
    for row in map(json.loads, (TESTS / "expected.jsonl").read_bytes().splitlines()):
        name = row["name"]
        # The last LF of the file is not a part of the document.
        document = (TESTS / f"documents/{name}.json").read_bytes()[:-1]
        for observer in OBSERVERS:
            answer = wanted(row["answers"][observer]["exit"], records.get((name, observer), "").encode())
            cases.append(("tests", document, observer, None, *answer))
            if observer == "ordinary" and answer[0] == "result":
                names.append(name)
    return cases, names


def shorten(start, r):
    """Leaves one site in the entry, and changes everything that a covered record can show."""
    program, context = start["program"], start["context"]
    top = program["entry"]
    entry = program["definitions"][top]
    site = r.choice(["n0", *ODD_NAMES])
    literal = ["literal", r.choice([*start["pool"]])]
    entry["sites"] = {site: r.choice([literal, ["local", f"{top}.{entry['parameters'][0]}"]])}
    entry["root"] = site
    places = [(name, site) for name, definition in program["definitions"].items() for site in definition["sites"]]
    places += [(top, "entry"), (top, site)] * 4

    def event():
        return [*r.choice(places), r.choice([1, 1, 1, 2, 2, 10**25])]

    start["selection"] = event() if r.random() < 0.9 else [top, "nowhere", 0]
    stop = {"selection": event(), "after": r.choice(["before-quote", "hold", "commit"]), "cause": r.choice(ODD_NAMES)}
    context["schedule"] = stop if r.random() < 0.3 else "no-external-interruption"
    start["grant"] = {"W": r.choice([1, 2, 2, 3, 2**64, 10**40]), "C": r.choice([0, 1, 2**64 + 1])}
    admitted = start["admissions"].get(*start["offered"])
    if admitted is not None:
        handle = r.choice(["h0", *ODD_NAMES])
        start["admissions"], start["offered"] = {handle: admitted}, [handle]
    for labels, name in [(start, "batch"), (start, "start"), (context, "admission"), (context, "build"),
                         (context, "admission_map"), (context, "program")]:
        if r.random() < 0.3:
            labels[name] = r.choice(["", *ODD_NAMES])
    if isinstance(start["declarations"], list) and r.random() < 0.5:
        start["declarations"] += [["～", 1], ["𝄞", 10**30]]


class Plain(Generator):
    """Makes programs without let, analysis and rules. Then a recursion has no end, so there is
    none."""

    without = ("let",)
    recursive = False

    def __init__(self, seed, profile):
        super().__init__(seed, profile)
        self.branching = False


def compared(job):
    """The cases of one document: as it is, and with a short entry if it has other forms."""
    group, document, seed = job
    if document is None:
        document = make(*seed)
    r = random.Random(f"record/{seed}")
    cases = []
    for short in (False, True) if group != "plain" else (False,):
        if short:
            start = json.loads(document)
            shorten(start, r)
            document = spell(start, r)
        for observer in OBSERVERS:
            answer = wanted(*run(REFERENCE, document, observer)[:2])
            title = f"{group}, short entry" if short else group
            cases.append((title, document, observer, None, *answer))
        if answer[0] == "refused":
            # It can lack what a short entry needs.
            break
    return cases


def special():
    """A start that reads its parameter, with right and wrong numbers of bytes, and with deep values.
    Then a wrong kind and a comparison, with other constants of the pool in reach of the roots each
    time."""
    document = (TESTS / "documents/a-choice-name-may-be-empty.json").read_bytes()[:-1]
    n = len(document)
    for size in (n, n - 1, n + 1, f"0{n}", f"+{n}", f"{n} ", f"{n}.0", "", "x", -n, 0, n + 2**64):
        yield "number of bytes", document, "ordinary", str(size)
    start = json.loads(document)
    start["admissions"] = {"h": "v99998"}
    for wrap in (lambda inner: ["tuple", [inner]], lambda inner: ["case", "option", 2, 1, inner]):
        start["pool"] = {"v0": 0} | {f"v{i}": wrap(f"v{i - 1}") for i in range(1, 99_999)}
        yield "99,999 levels", canonical(start), "linked-exact", None

    start["pool"] = {"seven": 7, "empty": ["tuple", []], "none": ["case", "option", 2, 0, "empty"],
                     "around": ["tuple", ["none"]], "no none": ["case", "option", 2, 0, "seven"]}
    start["grant"] = {"W": 100, "C": 100}
    sites = {"n0": ["tuple", ["n1", "n4"]], "n1": ["prim", "add", ["n2", "n3"]], "n2": ["local", "d.p"],
             "n3": ["tuple", []], "n4": ["prim", "compare", ["n5", "n5"]], "n5": ["literal", "seven"]}
    unused = {"parameters": ["q"], "root": "n0", "sites": {}}
    start["program"]["definitions"] = {
        "d": {"parameters": ["p"], "root": "n0", "sites": sites}, "unused": unused}
    start["program"]["entry"] = "d"
    start["selection"] = ["d", "n0", 1]
    for offered, literal, reserved in product(start["pool"], start["pool"], [None, *start["pool"]]):
        start["admissions"] = {"h": offered}
        unused["sites"]["n0"] = ["literal", literal]
        start["builtin_pool"] = [reserved] if reserved else []
        yield "constants in reach", canonical(start), "linked-exact", None


def answered(case):
    return *case, *wanted(*run(REFERENCE, *case[1:])[:2])


def judge(job):
    program, (_, document, observer, size, _, right) = job
    return run(program, document, observer, size) == right


def main():
    programs = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    cases, names = stored()
    command = [sys.executable, "-I", "-B", "run.py", "evaluator", evaluators.RUST.resolve(), "-", *names]
    ended = subprocess.run(command, cwd=TESTS, capture_output=True, text=True)
    judged = ended.returncode, ended.stdout.splitlines()[-1]
    print(f"run.py on {len(names)} documents: exit {judged[0]}, {judged[1]}", flush=True)
    failed = judged != RIGHT_END

    jobs = [("elsewhere", document, i) for i, (_, document) in enumerate(elsewhere())]
    for group, generator in (("random", Generator), ("plain", Plain)):
        for profile in ("a3a-pair", "a3b-pair"):
            jobs += [(group, None, (seed, profile, generator)) for seed in range(programs)]
    with tempfile.TemporaryDirectory() as folder, Pool() as pool:
        crates = [Path(folder) / f"crate{i}" for i in range(len(BUGS))]
        copies = [(crate, file, right, wrong) for crate, (file, _, right, wrong) in zip(crates, BUGS)]
        cases += pool.map(answered, special(), chunksize=1)
        for some in pool.imap(compared, jobs, chunksize=8):
            cases += some
        good = pool.map(judge, [(evaluators.RUST, case) for case in cases], chunksize=32)
        tally = Counter((case[0], case[4], passed) for case, passed in zip(cases, good))
        for (group, kind, passed), count in sorted(tally.items()):
            print(f"{count:6} {'pass' if passed else 'FAIL'}  {group}: {kind}")
        for case in [case for case, passed in zip(cases, good) if not passed][:5]:
            print(*(str(part)[:3000] for part in (case[:5], run(evaluators.RUST, *case[1:4]), case[5])), sep="\n  ")
        failed |= not all(good)
        failed |= not {"result", "report", "refused", "not covered"} <= {kind for _, kind, _ in tally}

        broken = [error for error in pool.map(build, copies, chunksize=1) if error]
        if broken:
            sys.exit("\n".join(broken))
        # Every kind of case comes early in this order.
        random.Random(0).shuffle(cases)
        print("How many of the runs so far notice a bug:", flush=True)
        for crate, (file, title, _, _) in zip(crates, BUGS):
            found = tried = 0
            while not found and tried < len(cases):
                some = [(crate / "target/debug/loom-e3", case) for case in cases[tried : tried + 300]]
                found = pool.map(judge, some, chunksize=32).count(False)
                tried += len(some)
            failed |= not found
            print(f"{found:4} of {tried:5}  {'' if found else 'NOT FOUND: '}{file} {title}", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
