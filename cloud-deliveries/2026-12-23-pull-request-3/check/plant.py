"""Plants faults in copies of the evaluator's source and builds them. The source itself is never changed.

  python3 -I -B plant.py CRATE NEW_FOLDER      builds NEW_FOLDER/<name> for each fault, and NEW_FOLDER/blind-all with all blind-* at once

rule-NN: a fault against rule NN of RULES-LIST.md; thirty.py must name that rule. blind-*: faults that the pull request's own tests don't see.
seen-*: two that I took for such faults, and that its tests do see. also-*: passes those of its tests that were run on it.
"""
import concurrent.futures as cf, os, shutil, subprocess, sys
from pathlib import Path

FAULTS = {
    "rule-01": ("nat.rs", "64 - x.leading_zeros()).max(1)", "64 - x.leading_zeros())"),
    "rule-02": ("prices.rs", "(a + b + (m + 1) + 4 * p(a, b)", "(a + b + m + 4 * p(a, b)"),
    "rule-03": ("prices.rs", "(a + b + a + 4 * p(a, b)", "(a + b + m + 4 * p(a, b)"),
    "rule-04": ("prices.rs", "if a == b { 2 * a } else { 0 }", "2 * m_of(a, b)"),
    "rule-05": ("value.rs", "Value::Tuple(_) | Value::Case(_) => 1,", "Value::Tuple(t) => t.fields.len().max(1) as u64,\nValue::Case(_) => 1,"),
    "rule-06": ("prices.rs", "(2 + index).into()", "(3 + index).into()"),
    "rule-07": ("machine.rs", "None => prices::wrong_kind(left.contribution(), right.contribution()),", "None => prices::wrong_kind(left.contribution(), 1),"),
    "rule-08": ("machine.rs", "self.pay(site, work, 0)?;\n                Ok(field.unwrap_or(&code.none).clone())", "if field.is_some() { self.pay(site, work, 0)?; } else { self.pay(site, 1, 0)?; self.pay(site, work - 1, 0)?; }\n                Ok(field.unwrap_or(&code.none).clone())"),
    "rule-09": ("prices.rs", "((1 + bits(j)).into(), bits(j))", "((1 + bits(j)).into(), if j == 0 { 0 } else { bits(j) })"),
    "rule-10": ("prices.rs", "(s + u128::from(j) + 1, j + 1)", "(s + u128::from(j) + 1, j.max(1))"),
    "rule-11": ("prices.rs", "((payload + 2).into(), 2)", "(3, payload.min(1) + 1)"),
    "rule-12": ("machine.rs", "Waiting::LetBody { body: *body, slot: *slot });", "Waiting::LetBody { body: *body, slot: *slot });\nself.pay(site as usize, 1, 0)?;"),
    "rule-13": ("machine.rs", "if !self.work.covers(work) {\n            return Err(End::Cut(Axis::Work));", "if !self.work.covers(work) {\n            return Err(End::Cut(if self.construction == Nat::ZERO { Axis::Construction } else { Axis::Work }));"),
    "rule-14": ("machine.rs", "if !self.construction.covers(construction.into()) {\n            return", "if !self.construction.covers(construction.into()) {\n            self.work.take(work);\n            return"),
    "rule-15": ("code.rs", "Operation::Primitive(*primitive, [index(*left), index(*right)])", "Operation::Primitive(*primitive, [index(*right), index(*left)])"),
    "rule-16": ("machine.rs", "let Value::Case(case) = subject else { return None };", "let Value::Case(case) = subject else { return analysis.otherwise };"),
    "rule-17": ("machine.rs", "None => value = code.none.clone(),", "None => value = code.empty.clone(),"),
    "rule-18": ("machine.rs", "rules.iter().find(matches)", "rules.iter().rev().find(matches)"),
    "rule-19": ("code.rs", "self.slot.is_some() || value.is_empty_tuple()", "self.slot.is_some() || value.is_empty_tuple() || true"),
    "rule-20": ("machine.rs", "Err(End::Failed { definition: target, arguments })", "Err(End::Failed { definition: target, arguments: arguments.into_iter().rev().collect() })"),
    "rule-21": ("document.rs", "(Some(_), Some(_)) => Err(format!(\"two binders {written:?} are in scope\")),", "(Some(slot), Some(_)) => Ok(slot),"),
    "rule-22": ("document.rs", "if *primitive == Primitive::Get || left != right {", "if left != right {"),
    "rule-23": ("document.rs", "self.outermost.get(name).filter(|_| self.rule.is_none())", "self.outermost.get(name)"),
    "rule-24": ("admission.rs", "start.work.is_none() || start.construction.is_none()", "start.work.is_none() && start.construction.is_none()"),
    "rule-25": ("admission.rs", "if !earlier.insert(*name) {", "if !earlier.insert(*name) && !BUILT_IN.iter().any(|(b, _)| b == name) {"),
    "rule-26": ("admission.rs", "outside.then_some(OUTSIDE).into_iter().chain(out_of_range.then_some(OUT_OF_RANGE))", "outside.then_some(OUTSIDE).into_iter().chain((out_of_range && !outside).then_some(OUT_OF_RANGE))"),
    "rule-27": ("admission.rs", "if count.is_some_and(|count| branch.number >= *count) {", "if count.is_some_and(|count| branch.number >= *count) && branches[..position].iter().all(|b| b.number != branch.number) {"),
    "rule-28": ("admission.rs", "if *visit == Nat::ZERO {", "if *visit == Nat::ZERO && matches!(start.find(definition, occurrence), Named::Event(_)) {"),
    "rule-29": ("admission.rs", "last.map_or(rules.len(), |i| i + 1)", "rules.len()"),
    "rule-30": ("machine.rs", "if stop == Some(After::Hold) {\n            return", "if stop == Some(After::Hold) {\n            self.work.take(work);\n            return"),
    "blind-file": ("main.rs", "Some(file) => bytes = std::fs::read(file)?,", "Some(file) => { bytes = std::fs::read(file)?; bytes.pop(); }"),
    "blind-order-of-long-numbers": ("nat.rs", "a.iter().rev().cmp(b.iter().rev())", "a.iter().rev().take(60).cmp(b.iter().rev().take(60))"),
    "seen-order-at-20": ("nat.rs", "a.iter().rev().cmp(b.iter().rev())", "a.iter().rev().take(20).cmp(b.iter().rev().take(20))"),
    "blind-borrow-of-long-numbers": ("nat.rs", "borrow = under || again;", "borrow = (under || again) && i != 60;"),
    "also-borrow-at-24": ("nat.rs", "borrow = under || again;", "borrow = (under || again) && i != 24;"),
    "blind-deep-pattern": ("code.rs", "Value::Case(case) if case.tag == *tag => value = &case.payload,", "Value::Case(case) if case.tag == *tag || std::ptr::from_ref(tag) >= std::ptr::from_ref(self.tags.get(6).unwrap_or(tag)) && self.tags.len() > 6 => value = &case.payload,"),
    "blind-field-64": ("machine.rs", "tuple.fields.get(usize::try_from(i).ok()?)", "tuple.fields.get(usize::try_from(if i < 64 { i } else { u64::MAX }).ok()?)"),
    "seen-rule-ten": ("document.rs", "middle == format!(\"r{rule}\")", "middle == format!(\"r{}\", rule % 10)"),
    # other answers to questions of REPORT.md: would the sealed set notice?
    "other-white-space": ("json.rs", "while let Some(b' ' | b'\\t' | b'\\n' | b'\\r') = self.bytes.get(self.at) {", "while let (Some(b' ' | b'\\t' | b'\\n' | b'\\r'), true) = (self.bytes.get(self.at), self.open.is_empty() && !self.nodes.is_empty()) {"),
    "other-entry": ("document.rs", "check_name(name, &place)?;", "check_name(name, &place)?;\n        if name == \"entry\" || node.object().is_some_and(|mut m| m.any(|(k, v)| k == \"rules\" && v.list().is_some_and(|mut l| l.any(|r| r.object().is_some_and(|mut o| o.any(|(k, p)| k == \"patterns\" && p.list().is_some_and(|mut q| q.any(|v| v.list().is_some_and(|mut w| w.nth(1).and_then(Node::text) == Some(\"entry\")))))))))) {\n            return wrong(place, \"named entry\");\n        }"),
    "other-walk": ("admission.rs", "visits += 1;", "visits += usize::from(!matches!(start.pool[entry].content, Content::Natural(_)));"),
}


def build(job):
    folder, crate, names = job
    shutil.copytree(crate, folder, ignore=shutil.ignore_patterns("target", "compare"))
    for n in names:
        file, right, wrong = FAULTS[n]
        p = folder / "src" / file
        s = p.read_text()
        assert s.count(right) == 1, (n, s.count(right))
        s = s.replace(right, wrong)
        if n == "rule-04":
            s = s.replace("/// The construction of the case that", "fn m_of(a: u64, b: u64) -> u64 {\n    a.max(b)\n}\n\n/// The construction of the case that")
        p.write_text(s)
    e = {**os.environ, "CARGO_PROFILE_DEV_DEBUG": "0", "CARGO_INCREMENTAL": "0", "CARGO_PROFILE_DEV_OPT_LEVEL": "1", "CARGO_BUILD_JOBS": "1"}
    p = subprocess.run(["cargo", "build", "--quiet", "--offline"], cwd=folder, env=e, capture_output=True, text=True)
    if p.returncode:
        return folder.name + "\n" + p.stderr[-1500:]
    shutil.copy(folder / "target/debug/loom-e3", folder.parent / ("bin-" + folder.name))


crate, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
out.mkdir()
jobs = [(out / n, crate, [n]) for n in FAULTS] + [(out / "blind-all", crate, [n for n in FAULTS if n[:5] == "blind"])]
with cf.ThreadPoolExecutor(4) as pool:
    wrong = [x for x in pool.map(build, jobs) if x]
print("%d built, %d not" % (len(jobs) - len(wrong), len(wrong)))
print("\n".join(wrong))
