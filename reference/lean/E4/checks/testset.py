#!/usr/bin/env python3
"""Check 9: `e4run` beside the frozen records of the test set of edition 4, compiler/m2/editions/E4/tests.

    testset.py [--pages ROOT] [--lean E4RUN]      ROOT: another copy of the repository, in which the set is looked up

No evaluator is run. Each record is cut down to what this text models, as check 5 does it: events, prices, names, digits read, end, balances,
sample. A document that is refused counts as answered if it is refused here; the set doesn't say why. Exit 1 on any difference, if a document
couldn't be compared, or if there is no set."""
import argparse, collections, json, lzma, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
import compare as C                        # the one of this folder
import later as L


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--pages", type=Path, default=L.HERE.parents[3])
    p.add_argument("--lean", default=str(L.HERE.parent / ".lake/build/bin/e4run"))
    a = p.parse_args()
    folder = a.pages / "compiler/m2/editions/E4/tests"
    if not (folder / "starts.jsonl").is_file():
        print(f"there is no test set in {folder}: install edition 4 first, or name a copy of the repository that has it with --pages")
        return 1
    starts = (folder / "starts.jsonl").read_bytes().split(b"\n")[:-1]
    exits = {tuple(l.split("\t")[:2]): int(l.split("\t")[2]) for l in (folder / "expected.tsv").read_text(encoding="utf-8").split("\n")[1:] if l}
    with lzma.open(folder / "records.jsonl.xz", "rt", encoding="utf-8", newline="\n") as f:
        records = {(n, o): t.encode() for n, o, t in map(json.loads, f)}

    def one(name, file):
        """What the answer to one start shows, and how it differs. Each start is a file of its own, so white space in it does no harm."""
        try:
            out = subprocess.run([a.lean, str(file)], capture_output=True, timeout=60)
        except subprocess.TimeoutExpired:
            return "not compared", "over 60 seconds"
        answers = out.stdout.split(b"\n")[:-1]
        if out.returncode or len(answers) != 1:
            return "not compared", f"exit {out.returncode}, {len(answers)} answers"
        ours = json.loads(answers[0])
        theirs = {o: C.answer(exits[name, o], records[name, o], "", o) for o in C.OBSERVERS}
        read = "run" in theirs["ordinary"]
        theirs = C.both(theirs["ordinary"], theirs["linked-exact"])
        for o in C.OBSERVERS:
            if "refused" in ours[o] and ours[o]["refused"].startswith("internal"):
                return "not compared", ours[o]["refused"]
            if "refused" in ours[o] or "grounds" in ours[o]:
                ours[o] = {"refused": True}
            if ours[o] != theirs[o]:
                return "different", o + C.difference(ours[o], theirs[o])
        if read and ours.get("digits") != L.ranges(C.lines_of(records[name, "ordinary"])):
            return "different", "digits read"
        return "same, " + (theirs["ordinary"]["run"]["end"]["kind"] if read else next(iter(theirs["ordinary"]))), ""

    with tempfile.TemporaryDirectory() as tmp:
        todo = []
        for i, l in enumerate(starts):
            file = Path(tmp) / str(i)
            file.write_bytes(l + b"\n")
            todo.append((json.loads(l)["start"], file))
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            rows = [(n, *r) for (n, _), r in zip(todo, pool.map(lambda t: one(*t), todo))]
    count = collections.Counter(r[1] for r in rows)
    wrong = [r for r in rows if not r[1].startswith("same")]
    print(f"test set: {len(rows)} documents, " + ", ".join(f"{k} {n}" for k, n in sorted(count.items())))
    print("\n".join("  " + ": ".join(r) for r in wrong), end="\n" if wrong else "")
    return 1 if wrong or len(rows) < 100 or len(exits) != 2 * len(rows) else 0


if __name__ == "__main__":
    sys.exit(main())
