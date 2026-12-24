"""The event record, as far as the evaluator writes it.

    LOOM_REFERENCE=PATH python3 -B record.py [PROGRAMS]

A record is covered when it is the report of a start that is not entered, or when all lines between
its events are those of lets and analyses. The evaluator has to give a covered record byte for byte,
under both observers. For a run with any other record it has to print nothing, give a reason and end
with exit code 3.

The documents are those of compiler/m2/editions/E3/tests, whose right records are stored there, the
start documents that the repository keeps elsewhere, and that many random programs for each profile,
once with all forms and once without let, analysis and rules. The reference gives the records of all
but the first group. Few of those with all forms are covered, so they run again with an entry that
only reads its parameter or a literal. The documents of the tests that run do so again with other
grants and schedules, which end the run at each of its events in every way. Then come wrong numbers
of bytes, and values of almost 100,000 levels, the most that a start can have.

The runner of the tests also judges those of its documents whose record is covered under the ordinary
observer. In the end, copies of the crate with one bug each have to differ somewhere, as in
planted_bugs.py.
"""

import gzip
import json
import random
import re
import subprocess
import sys
import tempfile
from collections import Counter
from itertools import islice, product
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
# The kinds of answers. The test needs some of each.
KINDS = {"refused", "report", "result", "cut work", "cut construction", "stop before-quote", "stop hold",
         "stop commit", "not covered"}
# The lines between events that the evaluator writes.
WRITTEN = {b"let-extension", b"analysis-enter", b"analysis-select", b"analysis-subject-cut"}
# The most events of a document at which it ends in every way.
EVENTS = 20
WIDTHS = [1, 2, 3, 4, 5, 64, 65, 130]
RIGHT_END = (3, "NOT A PASS: nothing that ran differs, but see NOT RUN and NOT BOUND above")
# UTF-16 has the second and the third in the other order.
ODD_NAMES = ["é⊕", "～", "𝄞\u2028", "x/y", "\x7f "]
BUGS = [
    ("record/run.rs", "a run that needs more gives the lines so far",
     "Err(Halt::Missing(missing)) => return Err(missing),",
     'Err(Halt::Missing(_)) => return self.ledger.close(("result", Out::Null), Out::Null),'),
    ("record/ledger.rs", "a stop of the schedule comes at the first visit already",
     ".filter(|stop| reached(&stop.target));", ".filter(|stop| stop.target.event == site);"),
    ("record/ledger.rs", "a stop at the hold comes before a refusal",
     "if stops_at(After::BeforeQuote).is_some() {", "if stop.is_some() {"),
    ("record/ledger.rs", "a refusal comes before a stop before the quote",
     "if stops_at(After::BeforeQuote).is_some() {", "if stops_at(After::BeforeQuote).is_some() && work && construction {"),
    ("record/ledger.rs", "before its quote an event has a request",
     "requested: Out::Null,", "requested: pair(price),"),
    ("record/ledger.rs", "before a quote no list of primitives is empty",
     "if !is_quoted || !pending.primitives.is_empty() {", "if !pending.primitives.is_empty() {"),
    ("record/ledger.rs", "before a quote empty lists of tuples and cases stand there too",
     "if !pending.construction.is_empty() {", "if !is_quoted || !pending.construction.is_empty() {"),
    ("record/ledger.rs", "before a quote there are no lists of loops",
     "if !is_quoted {", "if !is_quoted && false {"),
    ("record/ledger.rs", "before its quote an event has a primitive",
     "if let (true, Some((route, result_source))) = (is_quoted, event.primitive) {",
     "if let Some((route, result_source)) = event.primitive {"),
    ("record/ledger.rs", "a stop counts its own event as committed",
     '("committed_prefix", number(self.commits)),\n            ("committed_pair"',
     '("committed_prefix", number(self.next_commit())),\n("committed_pair"'),
    ("record/ledger.rs", "a stop under the hold does not give the hold back",
     "phases.release(pair(price));", ""),
    ("record/ledger.rs", "a stop under the hold finds nothing outstanding",
     '(Some("after_full_hold"), price)', '(Some("after_full_hold"), &NOTHING)'),
    ("record/ledger.rs", "a stop under the hold comes after the test of an index",
     'phases.fragments.push(fragment("HostStop", members));',
     'let position_check = event.position_check.clone();\n'
     'phases.fragments.extend(position_check.map(|members| fragment("PositionCheck", members)));\n'
     'phases.fragments.push(fragment("HostStop", members));'),
    ("record/ledger.rs", "a stopped sum has no route",
     "phases.end == End::HostStop && event.sizing.is_some();", "false;"),
    ("record/ledger.rs", "a stopped comparison has its route",
     "phases.end == End::HostStop && event.sizing.is_some();", "phases.end == End::HostStop;"),
    ("record/ledger.rs", "a stop after the Commit does not count its own event",
     '("committed_prefix", number(self.commits)),\n            ("committed_pair"',
     '("committed_prefix", number(self.commits - u64::from(stop.after == After::Commit))),\n("committed_pair"'),
    ("record/ledger.rs", "a stop after the Commit takes the place of the Commit",
     "        if paid {\n            terminal.push(", "        if paid && stop.is_none() {\n            terminal.push("),
    ("record/ledger.rs", "a stop after the Commit finds the pair outstanding",
     '(Some("after_commit"), &NOTHING)', '(Some("after_commit"), price)'),
    ("record/ledger.rs", "a stop after the Commit loses the sample",
     "if self.selected.as_ref().is_some_and(reached) {",
     "if stop.is_none() && self.selected.as_ref().is_some_and(reached) {"),
    ("record/ledger.rs", "a stop after the Commit does not end the run",
     "halt.map_or(Ok(paid_event), Err)", "halt.filter(|_| !paid).map_or(Ok(paid_event), Err)"),
    ("record/run.rs", "a call of a definition with rules can't be stopped",
     "Err(Halt::Interrupted(cause, stop)) => Err(Halt::Interrupted(cause, stop)),", ""),
    ("record/run/between.rs", "a let counts the next Commit too",
     "prefix: self.ledger.commits(), initializer", "prefix: self.ledger.next_commit(), initializer"),
    ("record/run.rs", "a let does not take the place of one that is out of scope",
     "self.slots.truncate(slot);", "let _ = slot;"),
    ("record/run/between.rs", "a let stands in the first activation",
     '("activation", number(activation.number)),\n                ("bound_at_prefix", number(*prefix)),\n'
     '                ("let_site"',
     '("activation", number(1)),\n("bound_at_prefix", number(*prefix)),\n("let_site"'),
    ("record/ledger.rs", "a line between events has the whole grant as available",
     '("available", pair(&self.available)),', '("available", pair(&self.grant)),'),
    ("record/ledger.rs", "the latest debit is that of the event alone",
     '("latest_debit", pair(&self.latest)),', '("latest_debit", pair(if paid { &self.latest } else { &NOTHING })),'),
    ("record/ledger.rs", "a stop always names the work check",
     '("phase", Out::Text(check)),', '("phase", Out::Text("WorkCheck")),'),
    ("record/ledger.rs", "a check without enough work does not look at the construction",
     '("construction_affordable", construction)', '("construction_affordable", work && construction)'),
    ("record/ledger.rs", "a cut names the construction if both are short",
     'End::Refusal { axis: "work", check: name };',
     'End::Refusal { axis: if construction { "work" } else { "construction" }, check: name };'),
    ("record/ledger.rs", "a refused size does not give the work back",
     "phases.release(first);", "let _ = first;"),
    ("record/ledger.rs", "a refused size lacks all of its width",
     '("deficit", Out::Number(deficits.1))', '("deficit", Out::Number(price.1.clone()))'),
    ("record/ledger.rs", "a pair short of construction is refused like a measured size",
     'End::Refusal { axis: "construction", check: name };',
     'End::Refusal { axis: "construction", check: "ConstructionCheck" };'),
    ("record/ledger.rs", "a refused sum asks for its real width",
     "phases.requested = Out::List(vec![Out::Number(price.0.clone()), sizing.widths.only()]);", ""),
    ("record/ledger.rs", "a refused sum lacks what its real width lacks",
     "phases.deficits = Out::List(vec![Out::Number(deficits.0), construction]);", "let _ = construction;"),
    ("record/sizing.rs", "the evidence reckons with no construction at all",
     "let deficits = self.widths.deficits(available);", "let deficits = self.widths.deficits(&Nat::ZERO);"),
    ("record/sizing.rs", "the sum of two naturals of one width can have that width",
     "if a == b && a >= 2 { a + 1 } else { m }", "m"),
    ("record/sizing.rs", "a difference is no wider than the widths differ",
     "Range::new(1, a, false)", "Range::new(1, a - b, false)"),
    ("record/sizing.rs", "the two widths of a difference are an interval",
     "Range::new(a - 1, a, true)", "Range::new(a - 1, a, false)"),
    ("record/ledger.rs", "the entry stands in activation 1",
     "activation.map_or(Out::Null, number)", "number(activation.unwrap_or(1))"),
    ("record/ledger.rs", "the sample has what was available before the event",
     "Some((price.clone(), self.available.clone()));", "Some((price.clone(), before.clone()));"),
    ("record/ledger.rs", "a selected event that never pays has the first grant as available",
     "(NOTHING, self.available.clone());", "(NOTHING, self.grant.clone());"),
    ("record.rs", "a zero that no root reaches is not seeded",
     "(0..start.pool.len()).find(|value| values.is_zero(*value))",
     "(0..start.pool.len()).find(|value| values.is_zero(*value) && *value == input)"),
    ("record.rs", "only the first head counts for the coverage",
     "rules.iter().any(Rule::is_unconditional)", "rules.iter().take(1).any(Rule::is_unconditional)"),
    ("record.rs", "profile a3a-pair has a meaning_manifest too",
     "if start.profile == Profile::A3b {", "if start.profile != Profile::A3b || true {"),
    ("record/run.rs", "the value of a call names the event in the body that gave it",
     "Next::Value(Supplied { value: supplied.value, paid, origin: None })",
     "let _ = paid;\nNext::Value(supplied)"),
    ("record/run.rs", "a none without a payment has its origin after a call too",
     "Next::Value(Supplied { value: supplied.value, paid, origin: None })",
     "Next::Value(Supplied { paid, ..supplied })"),
    ("record/run/between.rs", "an analysis does not count its visits",
     "let visit = self.ledger.visit(site);", "let visit = self.ledger.visit(site).min(1);"),
    ("record/run/between.rs", "the later lines of an analysis count the Commits of its subject too",
     '("subject_prefix_before", number(analysis.prefix)),',
     '("subject_prefix_before", number(self.ledger.commits())),'),
    ("record/run/between.rs", "a cut subject belongs to the activation that runs now",
     '("activation", number(analysis.activation)),\n            ("choice"',
     '("activation", number(self.activation.number)),\n("choice"'),
    ("record/run/between.rs", "a branch is found by its place and not by its number",
     "branches.iter().position(|branch| branch.number == *number)?",
     "number.as_u64().map(|i| i as usize).filter(|i| *i < branches.len())?"),
    ("record/run/between.rs", "a case of another choice runs the else",
     "if found == choice => {", "if found == choice || otherwise.is_some() => {"),
    ("record/run/between.rs", "the binder of a branch has the number of the branch",
     '"{definition}.{occurrence}.b{position}"',
     '"{definition}.{occurrence}.b{}", branches[position].number.to_decimal()'),
    ("record/run/between.rs", "a branch is bound when its analysis is entered",
     "position, prefix: self.ledger.commits(), subject", "position, prefix: analysis.prefix, subject"),
    ("record/run/between.rs", "a none that nothing pays for names the payment of the subject",
     "Some(analysis) => (origin, self.origin(analysis)),",
     "Some(_) => (paid_event, supplied.paid.to_out(self.start)),"),
    ("record/run.rs", "a ready argument that nothing pays for names its origin alone",
     '("prepayment", self.ready_arguments(&frame))', '("prepayment", self.completed(&frame))'),
    ("record/run.rs", "the outermost subject is cut first",
     "while let Some(waiting) = self.waiting.pop() {", "for waiting in std::mem::take(&mut self.waiting) {"),
    ("record/run.rs", "a stop of the schedule cuts no subject",
     'Err(Halt::Interrupted(cause, stop)) => return self.stopped(("cause", cause), stop),',
     'Err(Halt::Interrupted(cause, stop)) => {\nself.waiting.clear();\n'
     'return self.stopped(("cause", cause), stop);\n}'),
    ("record/run.rs", "the parameters are bound by the event before the call",
     "let bound_by_commit = self.ledger.next_commit();",
     "let bound_by_commit = self.ledger.next_commit().max(2) - 1;"),
    ("record/run.rs", "after a call the activation of the callee goes on",
     "self.activation = caller;", "let _ = caller;"),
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
     "Range::of_difference(a, b), a, x.monus(&y))", "Range::of_difference(a, b), m, x.monus(&y))"),
    ("record/run/primitives.rs", "both digits are read only while both exist",
     "[x, y], 0..m, None", "[x, y], 0..a.min(b), None"),
    ("record/run/primitives.rs", "digits are compared from the lowest up",
     "let sweep = (first_difference.unwrap_or(0)..m).rev();",
     "let sweep = first_difference.unwrap_or(0)..m;"),
    ("record/run/primitives.rs", "a comparison reads on after the first difference",
     "let sweep = (first_difference.unwrap_or(0)..m).rev();", "let sweep = (0..m).rev();"),
    ("record/ledger.rs", "a paid comparison names its position check",
     'if !paid || route != "natural-compare" {', "if true {"),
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
     "let unreserved = pair(&(left.0, available.1.clone()));", "let unreserved = pair(&left);"),
    ("record/ledger.rs", "the quote of a sum knows its construction",
     "Some(_) => Out::List(vec![Out::Number(price.0.clone()), Out::Null]),", "Some(_) => pair(price),"),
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
     '("unreserved", pair(&left))', '("unreserved", pair(available))'),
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
    done = execute([program, key(document), observer, "program-stdin", size], document)
    return done.returncode, done.stdout, done.stderr != b""


def ending(record):
    """How a record ends, or that the evaluator does not write a record like this one."""
    # In a string these quotes would have backslashes. Some records are too long to read them all.
    if not {*re.findall(rb'"transition":"([^"]*)"', record)} <= WRITTEN:
        return "not covered"
    *lines, last = record.splitlines()
    last = json.loads(last)
    if last["kind"] == "pre-entry":
        return "report"
    if "result" in last["projection"]:
        return "result"
    event = next(line for line in reversed(lines) if b'"kind":"private-event"' in line)
    stop = json.loads(event)["terminal"]["stop"]
    return f"cut {stop['axis']}" if "axis" in stop else f"stop {stop['after']}"


def wanted(code, record):
    """The kind of a right answer, and what the evaluator has to answer."""
    if code == 2:
        return "refused", (2, b"", True)
    if code != 0:
        return "THE REFERENCE GAVE NO ANSWER", None
    kind = ending(record)
    return kind, (3, b"", True) if kind == "not covered" else (0, record, False)


def stored():
    """The cases of the tests: (group, document, observer, size, kind, wanted answer), the names for
    the runner, and the documents that run, with their records."""
    with gzip.open(TESTS / "records.jsonl.gz") as file:
        records = {(name, observer): record.encode() for name, observer, record in map(json.loads, file)}
    cases, names, runs = [], [], []
    for row in map(json.loads, (TESTS / "expected.jsonl").read_bytes().splitlines()):
        name = row["name"]
        # The last LF of the file is not a part of the document.
        document = (TESTS / f"documents/{name}.json").read_bytes()[:-1]
        for observer in OBSERVERS:
            answer = wanted(row["answers"][observer]["exit"], records.get((name, observer)))
            cases.append(("tests", document, observer, None, *answer))
        if cases[-2][4] != "not covered":
            names.append(name)
        record = records.get((name, "ordinary"), b"")
        if b'"kind":"private-event"' in record:
            runs.append((document, record))
    return cases, names, runs


def ended(job):
    """The cases of a document that runs, ended at each of its first events in every way."""
    document, record = job
    start = json.loads(document)
    cases = []
    lines = map(json.loads, record.splitlines())
    events = (line for line in lines if line["kind"] == "private-event")
    for i, line in enumerate(islice(events, EVENTS)):
        if "commit" not in line["terminal"]:
            break
        event = [line["definition"], line["occurrence"], line["visit"]]
        work, construction = line["event_debit"]
        W, C = (all - left for all, left in zip(line["initial"], line["balances_before"]))
        enough = {"W": W + work, "C": C + construction}
        short = [enough | {"W": W + work - 1}, {"W": W, "C": C + i % 3}, {"W": W, "C": 10**25}]
        if construction:
            short.append({"W": 10**25, "C": C + construction - 1 - i % construction})
        ways = [("", grant) for grant in short]
        ways += [("before-quote", {"W": W, "C": C}), ("hold", enough), ("commit", enough)]
        # A refusal comes first, except before the quote.
        ways += [("hold", short[0]), ("commit", short[-1])]
        start["selection"] = event
        for after, grant in ways:
            stop = {"selection": event, "after": after, "cause": ODD_NAMES[i % len(ODD_NAMES)]}
            start["context"]["schedule"] = stop if after else "no-external-interruption"
            start["grant"] = grant
            changed = canonical(start)
            for observer in OBSERVERS:
                answer = wanted(*run(REFERENCE, changed, observer)[:2])
                cases.append(("ended at each event", changed, observer, None, *answer))
    return cases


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


def natural(width, r):
    """A natural of this width. At least half of them are the lowest."""
    lowest = 2 ** (width - 1) if width > 1 else 0
    return r.choice([lowest, r.randrange(lowest, 2**width)])


def special():
    """A start that reads its parameter, with right and wrong numbers of bytes, and with deep values.
    Then a wrong kind and a comparison, with other constants of the pool in reach of the roots each
    time. In the end sums and differences of naturals of many widths, without work for them and with
    enough, and with all sorts of construction."""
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

    start["admissions"], start["builtin_pool"] = {"h": "x"}, []
    sites = {"n1": ["local", "d.p"]}
    start["program"]["definitions"] = {"d": {"parameters": ["p"], "root": "n0", "sites": sites}}
    r = random.Random("widths")
    for operation, a, b in product(("add", "sub"), WIDTHS, WIDTHS):
        sites["n0"] = ["prim", operation, ["n1", "n2"]]
        x, y = natural(a, r), natural(b, r)
        # No two entries of the pool are equal.
        start["pool"] = {"x": x, "y": y} if x != y else {"x": x}
        sites["n2"] = ["literal", "y" if x != y else "x"]
        for construction in {0, 1, a - 1, a, a + 1, max(a, b) + 1, 10**25}:
            for work in (3, 10**25):
                start["grant"] = {"W": work, "C": construction}
                yield "sums and differences", canonical(start), "ordinary", None


def answered(case):
    return *case, *wanted(*run(REFERENCE, *case[1:])[:2])


def judge(job):
    program, (_, document, observer, size, _, right) = job
    return run(program, document, observer, size) == right


def main():
    programs = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    cases, names, runs = stored()
    command = [sys.executable, "-I", "-B", "run.py", "evaluator", evaluators.RUST.resolve(), "-", *names]
    runner = subprocess.run(command, cwd=TESTS, capture_output=True, text=True)
    judged = runner.returncode, runner.stdout.splitlines()[-1]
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
        for some in pool.imap(ended, runs, chunksize=1):
            cases += some
        for some in pool.imap(compared, jobs, chunksize=8):
            cases += some
        good = pool.map(judge, [(evaluators.RUST, case) for case in cases], chunksize=32)
        tally = Counter((case[0], case[4], passed) for case, passed in zip(cases, good))
        for (group, kind, passed), count in sorted(tally.items()):
            print(f"{count:6} {'pass' if passed else 'FAIL'}  {group}: {kind}")
        for case in [case for case, passed in zip(cases, good) if not passed][:5]:
            print(*(str(part)[:3000] for part in (case[:5], run(evaluators.RUST, *case[1:4]), case[5])), sep="\n  ")
        failed |= not all(good)
        failed |= {kind for _, kind, _ in tally} != KINDS

        broken = [error for error in pool.map(build, copies, chunksize=1) if error]
        if broken:
            sys.exit("\n".join(broken))
        # Every kind of case comes early in this order.
        random.Random(0).shuffle(cases)
        print("How many of the runs so far notice a bug:", flush=True)
        for crate, (file, title, _, _) in zip(crates, BUGS):
            found = tried = 0
            while not found and tried < len(cases):
                # Most bugs show in few runs, so it takes more of them only after a miss.
                more = cases[tried : 2 * tried + 64]
                some = [(crate / "target/debug/loom-e3", case) for case in more]
                found = pool.map(judge, some, chunksize=4).count(False)
                tried += len(some)
            failed |= not found
            print(f"{found:4} of {tried:5}  {'' if found else 'NOT FOUND: '}{file} {title}", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
