#!/usr/bin/env python3
"""Plant faults in scratch copies of the Lean text and show what finds each of them.

    faults.py EVALUATOR STARTS WORKDIR [--only NAME] [--summary FILE]

For each fault the package is copied to WORKDIR and one piece of text is replaced. Then it is built. Each
theorem in which Lean reports an error is noted, and its proof is replaced by `sorry`, until the text
builds; so the list shows every theorem that the fault breaks, given the ones before it. At last the
evaluator with the fault runs through compare_names.py. A fault counts as found if a theorem or a test
failed. The control without a fault must pass both."""
import argparse, collections, json, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
RUN, NAMED, TRANSLATE = (f"LoomE3/Names/{f}.lean" for f in ("Run", "Named", "Translate"))
FAULTS = {
    "control": None,
    "counter moves on a refused event": (RUN,
        ".stop ⟨.cut ⟨s, v, q.row, .work, q.work, q.lo, q.hi, b, q.operands⟩ ops, b, t, m⟩",
        ".stop ⟨.cut ⟨s, v, q.row, .work, q.work, q.lo, q.hi, b, q.operands⟩ ops, b, t, r.2.2⟩"),
    "counter stands still at a stop after commit": (RUN,
        "stopped .commit ⟨0, 0⟩ b' (x :: t) r.2.2", "stopped .commit ⟨0, 0⟩ b' (x :: t) m"),
    "a rule reads a name: con0 wants the admitted empty tuple itself": (RUN,
        "| .con0 c j, .case _ c' j' (.tuple _ []) => if c = c' ∧ j = j' then some [] else none",
        "| .con0 c j, .case _ c' j' (.tuple (.doc _) []) => if c = c' ∧ j = j' then some [] else none"),
    "a formed zero keeps the name of the document's zero": (NAMED,
        "  form n _ := (.formed n, none, n + 1)",
        "  form n k := if k = .nat 0 then (.doc .zero, none, n) else (.formed n, none, n + 1)"),
    "two values get one number": (NAMED,
        "  form n _ := (.formed n, none, n + 1)", "  form n _ := (.formed (n / 2 + 1), none, n + 1)"),
    "translation forgets the values of the document": (TRANSLATE,
        "  | [] => ⟨D.table, [], []⟩", "  | [] => ⟨⟨1, []⟩, [], []⟩"),
    "translation keys a tuple by the new names of its fields": (TRANSLATE,
        "    let r := oldRule.form T.table (key.rename T.name)", "    let r := oldRule.form T.table key"),
    "old counter moves on a hit too": (NAMED,
        "    | some a => (a, some true, T)", "    | some a => (a, some true, { T with next := T.next + 1 })"),
}
START = re.compile(r"^(?:@\[[^\]]*\] )?theorem (\S+)", re.M)


def theorem_at(text, line):
    """The theorem around this line, or None."""
    offset = sum(len(l) + 1 for l in text.split("\n")[:line - 1])
    heads = [m for m in START.finditer(text) if m.start() <= offset + 1]
    return heads[-1].group(1) if heads else None


def stub(path, name):
    """Replace the proof of this theorem by sorry; say whether that was possible."""
    text = path.read_text(encoding="utf-8")
    head = next(m for m in START.finditer(text) if m.group(1) == name)
    stop = re.compile(r"\n(?=\n|end\b|termination_by|theorem |/--)").search(text, head.end())
    end = stop.start() if stop else len(text)
    body = text[head.start():end]
    cut = re.search(r"\n  \| ", body)
    by = re.search(r" :=(?: by)?(?=\n)| := by (?=\w)| := (?=\S+$)", body)
    if cut and (not by or cut.start() < by.start()):
        body = body[:cut.start()] + " := sorry"
    elif by:
        body = body[:by.start()] + " := sorry"
    else:
        return False
    rest = text[end:]
    rest = re.sub(r"\Atermination_by.*\ndecreasing_by.*", "", rest.lstrip("\n")) if rest.lstrip("\n").startswith("termination_by") else rest
    path.write_text(text[:head.start()] + body + "\n" + rest, encoding="utf-8")
    return True


def plant(name, evaluator, starts, work):
    place = work / re.sub(r"\W+", "-", name)
    shutil.copytree(HERE, place, ignore=shutil.ignore_patterns("results", "decimal-text"))
    if FAULTS[name]:
        file, old, new = FAULTS[name]
        text = (place / file).read_text(encoding="utf-8")
        assert text.count(old) == 1, f"{name}: the text to replace occurs {text.count(old)} times"
        (place / file).write_text(text.replace(old, new), encoding="utf-8")
    broken = []
    for _ in range(40):
        done = subprocess.run(["lake", "build", "Names", "e3names", "e3run"], cwd=place, capture_output=True, text=True)
        if done.returncode == 0:
            break
        errors = re.findall(r"^error: (LoomE3/Names/\w+\.lean):(\d+):\d+: (.*)", done.stdout, re.M)
        if not errors:
            return name, broken, "does not build: " + done.stdout[-600:], None
        hit = {}
        for file, line, message in errors:
            hit.setdefault(file, []).append((int(line), message))
        moved = False
        for file, places in hit.items():
            # all lines are looked up before the first proof is replaced, since that moves the lines
            text = (place / file).read_text(encoding="utf-8")
            for name_ in dict.fromkeys(theorem_at(text, line) for line, _ in sorted(places)):
                if name_ and name_ not in broken and stub(place / file, name_):
                    broken.append(name_)
                    moved = True
        if not moved:
            return name, broken, f"cannot go on after {errors[0]}", None
    else:
        return name, broken, "40 rounds were not enough", None
    test = subprocess.run([sys.executable, str(HERE / "scripts/compare_names.py"), evaluator, starts, "--need", "none",
                           "--lean", str(place / ".lake/build/bin/e3names"), "--e3run", str(place / ".lake/build/bin/e3run")],
                          capture_output=True, text=True)
    lines = test.stdout.splitlines() or [test.stderr[-600:]]
    return name, broken, lines[0], [l.strip()[:260] for l in lines if "difference:" in l]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("evaluator")
    a.add_argument("starts")
    a.add_argument("work", type=Path)
    a.add_argument("--only")
    a.add_argument("--summary")
    a.add_argument("--jobs", type=int, default=3)
    a = a.parse_args()
    a.work.mkdir(parents=True)
    names = [n for n in FAULTS if not a.only or a.only in n]
    with ThreadPoolExecutor(a.jobs) as pool:
        rows = list(pool.map(lambda n: plant(n, a.evaluator, a.starts, a.work), names))
    ok, out = True, []
    for name, broken, test, kinds in rows:
        failed = kinds is not None and " 0 starts with a difference" not in test
        good = (not broken and kinds is not None and not failed) if name == "control" else bool(broken or failed)
        ok &= good and kinds is not None
        out.append({"fault": name, "theorems": broken, "test": test, "kinds": kinds, "as_expected": good})
        print(f"{'ok ' if good else 'BAD'} {name}\n    theorems that fail: {', '.join(broken) or 'none'}\n    test: {test}")
        for k in kinds or []:
            print(f"      {k}")
    if a.summary:
        Path(a.summary).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
