"""Plants one fault at a time in a copy of run.py and runs cases.py there: which faults does cases.py notice?

  python3 -B faults.py SET-FOLDER NEW-WORK-FOLDER OUTPUT.jsonl [NUMBER...]"""
import json, shutil, subprocess, sys, time
from pathlib import Path

FAULTS = [
    ("the endings of the set aren't compared with set.json", 'need(dict(counts) == top["endings"][rule]', 'need(True'),
    ("records without a listed run are accepted", 'need(set(records) == wanted', 'need(True'),
    ("a name may stand twice in the list", 'need(len(set(names)) == len(names)', 'need(True'),
    ("a decided record may have the member interned", """need(rule == "today" or b'"interned"' not in records[key]""", 'need(True'),
    ("the words of compiled.json may have another number of grounds", 'need(words is None or grounds(words) == grounds(e["words"])', 'need(True'),
    ("runtime/ isn't in the digest of a tree", 'for f in ("development", "integration", "machine", "runtime") for p', 'for f in ("development", "integration", "machine") for p'),
    ("the descriptors aren't in the digest of a tree", 'names += sorted(p.relative_to(m2).as_posix() for p in (m2 / "editions").glob("*/descriptor.json"))', 'pass'),
    ("`renamed` leaves the name of the start", 'for member in ("batch", "start"):', 'for member in ("batch",):'),
    ("the live record of a compiled program isn't judged", '            if not sound:', '            if False:'),
    ("a compiled program that is too late counts with what it wrote", '        if late:\n            return "none", out,', '        if False:\n            return "none", out,'),
    ("lines after the stop for the stack are accepted", 'or len(lines) != n + 3:', 'or False:'),
    ("only the first 40 letters of a refusal are compared", '    if message != words:\n        return "refused for another reason', '    if message[:40] != words[:40]:\n        return "refused for another reason'),
    ("control: standard error beside a record is accepted", '        if message:\n            return "a record, but', '        if False:\n            return "a record, but'),
    ("control: the program's digest isn't taken again", '    if digest(kind, program) != actual:', '    if False:'),
    ("both questions are asked for the same observer", '[program, key, observer, "program-stdin"', '[program, key, "ordinary", "program-stdin"'),
    ("an answer has 200 seconds", 'SECONDS = 20', 'SECONDS = 200'),
    ("the page of a compiled tree isn't compared", 'if own.exists() and sha(own.read_bytes()) != sealed:', 'if False:'),
    ("both sides are judged by the names of today", '            want, words = r[rule][o], r[rule][o].get("words")', '            want, words = r["today"][o], r["today"][o].get("words")'),
    ("a refusal in own words may have any exit but 0", '    if code != want["exit"]:\n', '    if code != want["exit"] and not (read is not None and code and want["exit"]):\n'),
    ("`check` calls a set without its page whole", '"beside its page and descriptor" if suite["placed"] else', '"beside its page and descriptor" if True else'),
]


def main(given, work, out, *chosen):
    Path(work).mkdir(parents=True)
    for n, (title, old, new) in enumerate(FAULTS, 1):
        if chosen and str(n) not in chosen:
            continue
        at = Path(work) / str(n)
        at.mkdir()
        for f in ("EDITION.md", "descriptor.json"):
            shutil.copy(Path(given) / f, at / f)
        shutil.copytree(Path(given) / "tests", at / "tests", ignore=shutil.ignore_patterns("__pycache__"))
        p = at / "tests/run.py"
        t = p.read_text(encoding="utf-8")
        assert t.count(old) == 1, (title, t.count(old))
        p.write_text(t.replace(old, new), encoding="utf-8")
        t0 = time.time()
        r = subprocess.run([sys.executable, "-B", "cases.py"], cwd=at / "tests", capture_output=True, text=True, encoding="utf-8")
        wrong = [x[6:].strip() for x in r.stdout.split("\n") if x.startswith("WRONG")]
        row = dict(n=n, fault=title, exit=r.returncode, last=r.stdout.strip().split("\n")[-1], noticed=r.returncode != 0, by=wrong[:4], seconds=round(time.time() - t0))
        with open(out, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(row, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
