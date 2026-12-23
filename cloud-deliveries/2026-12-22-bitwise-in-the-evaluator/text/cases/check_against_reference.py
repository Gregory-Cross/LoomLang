"""Compare evaluate.py, with E3's own forms, byte for byte with the project's reference evaluator.

python3 -B check_against_reference.py EVALUATOR [RANDOM]     EVALUATOR is a build of reference/ocaml. RANDOM starts are tried on each of the
two E3 profiles, besides the start files of E3. A start on which the reference gives a pre-entry report for a ground that evaluate.py
does not judge is counted as `other ground`, not as agreement.
"""
import collections
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
import evaluate
from random_starts import make

ROOT = Path(__file__).resolve().parents[4]


def one(job):
    evaluator, name, start, observer = job
    data = (json.dumps(start, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    p = subprocess.run([evaluator, start["batch"] + "/" + start["start"], observer, "program-stdin", str(len(data))], input=data, capture_output=True)
    text = p.stdout.decode()
    if p.returncode == 0 and '"kind":"pre-entry"' in text:
        cause = json.loads(text)["report"]["cause"]
        if cause not in ("missing-required-grant", "unadmitted-handle", "visit-zero", "unknown-occurrence", "structural-selection"):
            return "other ground", name, []
    code, lines = evaluate.run(start, observer, E3=True)
    if p.returncode or code:
        return ("both refuse" if p.returncode == code == 2 else "DIFFERENT"), name, [p.stderr.decode()[:300], str(lines)[:300]]
    if "".join(x + "\n" for x in lines) != text:
        first = next((i for i, (x, y) in enumerate(zip(lines, text.splitlines())) if x != y), -1)
        return "DIFFERENT", name, [first]
    kinds = []
    for line in lines:
        e = json.loads(line)
        kinds.append(e["kind"] if e["kind"] != "private-event" else "%s %s" % (e["event"], e["phase"]))
    return "agree", name, kinds


def main():
    evaluator, count = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    starts = []
    for f in sorted((ROOT / "compiler/m2/editions/E3").glob("*/*.json")):
        starts.append((f.stem, json.loads(f.read_text(encoding="utf-8"))))
    trials = json.loads((ROOT / "compiler/m2/editions/E3/byte-cases.json").read_text(encoding="utf-8"))
    starts += [(x["offer"]["start"], x["offer"]) for k in ("reports", "interruptions") for x in trials[k]]
    starts += [("a3b " + x["start"], x) for x in json.loads((ROOT / "reference/ocaml/a3b-program-starts.json").read_text(encoding="utf-8"))]
    files = len(starts)
    for i in range(count):
        starts.append(("random a3a %d" % i, make(i, ("add", "sub", "compare"), "a3a-pair", big=i % 5 == 0)))
        starts.append(("random a3b %d" % i, make(i, ("add", "sub", "compare"), "a3b-pair", big=i % 5 == 0)))
    jobs = [(evaluator, n, s, o) for n, s in starts for o in ("ordinary", "linked-exact")]
    verdicts, kinds, wrong = collections.Counter(), collections.Counter(), []
    with ProcessPoolExecutor(4) as pool:
        for verdict, name, more in pool.map(one, jobs, chunksize=40):
            verdicts[verdict] += 1
            if verdict == "agree":
                kinds.update(more)
            elif verdict == "DIFFERENT":
                wrong.append((name, more))
    print("%d start files and %d random starts, each under both observers" % (files, len(starts) - files))
    print("runs: " + ", ".join("%s %d" % x for x in sorted(verdicts.items())))
    print("lines that agree, by kind: " + ", ".join("%s %d" % x for x in sorted(kinds.items())))
    for x in wrong[:12]:
        print(x)
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
