"""Test 3: shows that the comparisons can fail.

    LOOM_REFERENCE=PATH python3 -B planted_bugs.py

It copies the crate to a temporary folder, plants one bug at a time there, builds the copy, and
counts the cases in which its answer differs from the reference's. Every bug has to be found, and
the copy without a bug must not differ at all. The crate itself is never changed. The cases are
random programs, faulty documents, texts for the reader, and the small documents of small_cases.py.
A bug gets those that can reach its file, and no more of a kind once it has made enough differences
there. Like the small documents, each is read from standard input and from a file.

Then it runs the controls of checks.json. Each changes the price of one event by one, and says
which start of the edition notices that, and how.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

import evaluators
import random_programs
import reader
import refusals
import small_cases

BUGS = [
    ("prices.rs", "the width p of the counts is taken too small",
     "bits(2 * (a + b + 2))", "bits(2 * (a + b + 1))"),
    ("prices.rs", "sub charges the width of the right operand twice",
     "(a + b + a + 4 * p(a, b)", "(a + b + b + 4 * p(a, b)"),
    ("prices.rs", "comparing equal widths does not pay for the scan",
     "if a == b { 2 * a }", "if a == b { 0 }"),
    ("prices.rs", "every index has width one",
     "(2 + index).into()", "(2 + index.min(1)).into()"),
    ("prices.rs", "a length always has width one",
     "((1 + bits(j)).into(), bits(j))", "((1 + bits(j)).into(), 1)"),
    ("nat.rs", "zero has width zero",
     "u64::from(64 - x.leading_zeros()).max(1)", "u64::from(64 - x.leading_zeros())"),
    ("nat.rs", "a comparison looks at the first 3,200 binary digits alone",
     "a.iter().rev().cmp(b.iter().rev())", "a.iter().rev().take(50).cmp(b.iter().rev().take(50))"),
    ("nat.rs", "a difference that is much shorter than its operands keeps zeros in front",
     "while limbs.last() == Some(&0) {", "if limbs.last() == Some(&0) {"),
    ("nat.rs", "a balance that is equal to the price is not enough",
     "u128::from(*x) >= amount", "u128::from(*x) > amount"),
    ("machine.rs", "construction is tested before work",
     "return Err(End::Cut(Axis::Work));",
     "let fits = self.construction.covers(build().0.into());\n"
     "return Err(End::Cut(if fits { Axis::Work } else { Axis::Construction }));"),
    ("machine.rs", "a stop at the hold does not wait for the test of construction",
     "if stop == Some(After::BeforeQuote) {",
     "if stop == Some(After::BeforeQuote) || stop == Some(After::Hold) && self.work.covers(work) {"),
    ("machine.rs", "a call that fails is not paid",
     "self.pay(site as usize, 1, 0)?;\n                            break self.enter(*target, arguments.len())?;",
     "let first = self.enter(*target, arguments.len())?;\n"
     "self.pay(site as usize, 1, 0)?;\nbreak first;"),
    ("machine.rs", "the last rule that matches is taken",
     "rules.iter().find(matches)", "rules.iter().rev().find(matches)"),
    ("machine.rs", "a case without a branch gives none, not the else",
     'Err(_) => Some(analysis.otherwise.expect("without an else every case has a branch")),',
     "Err(_) => None,"),
    ("machine.rs", "a tuple has no field from index 64 on",
     "i.as_u64().and_then(", "i.as_u64().filter(|i| *i < 64).and_then("),
    ("machine.rs", "a case of another choice takes the else",
     "if self.code.tags[case.tag as usize].choice != analysis.choice {",
     "if self.code.tags[case.tag as usize].choice != analysis.choice && analysis.otherwise.is_none() {"),
    ("code.rs", "a constructor pattern without a subpattern takes any payload",
     "value.is_empty_tuple()", "true"),
    ("code.rs", "a head is compared with a value only six constructors deep",
     "in &self.tags {", "in self.tags.iter().take(6) {"),
    ("admission.rs", "an analysis behind a let is no analysis as an operand",
     "site = body;", "site = body;\nbreak;"),
    ("admission.rs", "the rules after a head of variables count as live",
     "last.map_or(rules.len(), |i| i + 1)", "last.map_or(rules.len(), |_| rules.len())"),
    ("admission.rs", "the paths from the reserved labels give one ground together",
     "grounds.count += total - 1;", ""),
    ("admission.rs", "a declaration is not both a repeat and a built-in",
     "if !earlier.insert(*name) {", "if !earlier.insert(*name) && !name.starts_with('o') {"),
    ("document.rs", "a binder stays in scope after its body",
     "self.open[site - self.first] = None;", ""),
    ("document.rs", "the pool may hold a content twice",
     "if !contents.insert(&entry.content) {", "if !contents.insert(&entry.content) && false {"),
    ("document.rs", "the label of the canonical form may be any text",
     '(canonical, "/context/descriptors/canonical", "K0"),', ""),
    ("document.rs", "the label of the hash may be any text",
     '(hash, "/context/descriptors/hash", "H0"),', ""),
    ("json.rs", "65 arrays and objects may be open at once",
     "self.open.len() == MOST_OPEN", "self.open.len() > MOST_OPEN"),
    ("json.rs", "an object may repeat a member name",
     "object.names.insert(&self.text[name])", "object.names.insert(&self.text[name]) || true"),
    ("json.rs", "a repeated name is refused after its closing quote",
     "self.at -= 1;", ""),
    ("json.rs", "a wrong byte inside a character is refused at the start of the character",
     "self.at += character_start(&self.bytes[self.at..]);", "character_start(&self.bytes[self.at..]);"),
    ("json.rs", "a pointer counts the items of a list from one",
     "count - container.first", "count - container.first + 1"),
    ("json.rs", "a pointer keeps the slash of a name",
     """.replace('/', "~1")""", ""),
    ("main.rs", "standard input is read even if a file is named",
     "Some(file) => bytes = std::fs::read(file)?,", "Some(_) => _ = io::stdin().read_to_end(&mut bytes)?,"),
]
PROGRAMS, DOCUMENTS, TEXTS = 300, 1200, 1500
# The kinds of cases for the files that judge a document. The other files get the random programs.
KINDS = {"json.rs": [1, 2], "document.rs": [1], "admission.rs": [1]}
# Every file gets the small documents, except the longest. A copy takes too long for those.
SMALL, LONG = 3, 100_000
ENOUGH = 20

# For the price controls: the price of the selected event changes by what the environment says.
CHANGED_PRICE = ("machine.rs", "the price of the selected event is changed", """
        if !self.work.covers(work) {
            return Err(End::Cut(Axis::Work));
        }
        let (construction, built) = build();
""", """
        let changes = std::env::var("CHANGES").expect("changes of work and construction");
        let mut changes = changes.split(' ').map(|c| if selected { c.parse().unwrap() } else { 0i64 });
        let work = work.checked_add_signed(changes.next().unwrap().into()).unwrap();
        if !self.work.covers(work) {
            return Err(End::Cut(Axis::Work));
        }
        let (construction, built) = build();
        let construction = construction.checked_add_signed(changes.next().unwrap()).unwrap();
""")
UNIT_ROWS = {"top.entry": "entry", "literal.read": "literal", "local.read": "local", "call.ordinary": "call"}
# With free entry the first read is refused instead, and nothing is paid either way. Only the event
# record tells the two apart.
NOT_VISIBLE = [["top.entry", 0, -1, "Entry"]]


def program(job):
    return [case[1:4] for case in random_programs.cases(job)]


def refusal(seed):
    return [case[1:4] for case in refusals.cases(seed)]


def broken_text(seed):
    return [case[1:4] for case in reader.cases(seed)]


def small(number):
    _, document, linked, _ = small_cases.CASES[number]
    return [(document, linked, evaluators.reference(document, linked)[0])] if len(document) < LONG else []


def build(job):
    """A copy of the crate with one bug, or with none."""
    crate, file, right, wrong = job
    shutil.copytree(evaluators.CRATE, crate, ignore=shutil.ignore_patterns("target", "compare"))
    if file:
        source = crate / "src" / file
        text = source.read_text()
        if text.count(right) != 1:
            return f"{file} has the text to replace {text.count(right)} times: {right}"
        source.write_text(text.replace(right, wrong))
    quicker = {"CARGO_PROFILE_DEV_DEBUG": "0", "CARGO_INCREMENTAL": "0"}
    made = subprocess.run(["cargo", "build", "--quiet"], cwd=crate, env=os.environ | quicker,
                          capture_output=True, text=True)
    return made.stderr if made.returncode else None


def differs(job):
    binary, (document, linked, answer) = job
    # A bug can turn a loop that ends into one that does not.
    evaluators.RUST, evaluators.PATIENCE = binary, 3
    return small_cases.here(document, linked) != answer


def differences(pool, binary, cases):
    """How many of the first runs differ, and how many runs these are."""
    found = 0
    for first in range(0, len(cases), 400):
        some = cases[first : first + 400]
        found += sum(pool.imap_unordered(differs, ((binary, case) for case in some), chunksize=16))
        if found >= ENOUGH:
            break
    return found, first + len(some)


def notices(job):
    """Whether a start of the edition notices a price that is off by one, in the way that
    checks.json predicts."""
    binary, file, (group, axis, change, _, effect) = job
    evaluators.RUST = binary
    document = json.loads((evaluators.EDITION / file).read_bytes())
    if group in UNIT_ROWS:
        # These starts select another event, so the event of the row is selected here.
        definition = document["program"]["entry"]
        forms = document["program"]["definitions"][definition]["sites"] | {"entry": ["entry"]}
        site = next(site for site, form in forms.items() if form[0] == UNIT_ROWS[group])
        document["selection"] = [definition, site, 1]
    answers = []
    for changes in ([0, 0], [change * (axis == 0), change * (axis == 1)]):
        os.environ["CHANGES"] = " ".join(map(str, changes))
        answers.append(evaluators.rust(evaluators.canonical(document), True))
    before, after = answers
    cut = {"axis": ["work", "construction"][axis]}
    if effect == "return instead of refusal":
        return before.get("stop") == cut and after["end"] == "returned"
    if effect == "refusal instead of return":
        return before["end"] == "returned" and after.get("stop") == cut
    return before != after


def main():
    bugs = [(None, "no bug", None, None), *BUGS]
    checks = json.loads((evaluators.EDITION / "checks.json").read_bytes())
    controls = checks["unit_perturbations"]["cases"]
    seeds = [(seed, profile) for profile in ("a3a-pair", "a3b-pair") for seed in range(PROGRAMS)]
    missed = 0
    with tempfile.TemporaryDirectory() as folder, Pool() as pool:
        copies = [*bugs, CHANGED_PRICE]
        crates = [Path(folder) / f"crate{i}" for i in range(len(copies))]
        jobs = [(crate, file, right, wrong) for crate, (file, _, right, wrong) in zip(crates, copies)]
        broken = [error for error in pool.map(build, jobs, chunksize=1) if error]
        if broken:
            sys.exit("\n".join(broken))
        cases = [
            [case for some in pool.map(make, jobs, chunksize=8) for case in some]
            for make, jobs in ((program, seeds), (refusal, range(DOCUMENTS)), (broken_text, range(TEXTS)),
                               (small, range(len(small_cases.CASES))))
        ]
        print("Differences in random programs, faulty documents, texts for the reader and small documents:")
        for crate, (file, title, _, _) in zip(crates, bugs):
            kinds = [*KINDS.get(file, [0]), SMALL] if file else range(len(cases))
            found = {i: differences(pool, crate / "target/debug/loom-e3", cases[i]) for i in kinds}
            passed = any(count for count, _ in found.values()) == bool(file)
            missed += not passed
            note = "" if passed else "NOT FOUND: " if file else "WRONG: "
            columns = [f"{found[i][0]:4} of {found[i][1]:4}" if i in found else " " * 12 for i in range(len(cases))]
            print(*columns, f" {note}{file or ''} {title}", flush=True)
        binary = crates[-1] / "target/debug/loom-e3"
        jobs = [(binary, checks["examples"][control[3]]["file"], control) for control in controls]
        noticed = pool.map(notices, jobs)
    print("Bugs not found, or differences without a bug:", missed)
    print(f"Prices off by one: {sum(noticed)} of {len(controls)} noticed as checks.json predicts")
    unnoticed = [control[:4] for control, seen in zip(controls, noticed) if not seen]
    print("Not noticed:", unnoticed, "as expected" if unnoticed == NOT_VISIBLE else "WRONG")
    missed += unnoticed != NOT_VISIBLE
    sys.exit(1 if missed else 0)


if __name__ == "__main__":
    main()
