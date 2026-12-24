"""Makes the ten runs in runs/ and holds their records against the frozen answers.   python3 -B ten.py TREE EVALUATOR NEW_FOLDER"""
import csv, hashlib, json, pathlib, subprocess, sys
T, ev, out = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]); out.mkdir()
SET = T / "compiler/m2/editions/E4/tests"
TEN = [("divmod-0-1-F", "ordinary"), ("mul-0-7", "linked-exact"), ("nine-units", "ordinary"), ("or-0-0-C", "ordinary"), ("shl-0-0-W", "ordinary"), ("shr-far-H", "ordinary"),
       ("unmatched-mul-l", "ordinary"), ("report-no-C", "ordinary"), ("refuses-true", "ordinary"), ("MixA", "linked-exact")]
docs = {json.loads(l)["start"]: l + b"\n" for l in (SET / "starts.jsonl").read_bytes().split(b"\n")[:-1]}
want = {(r["name"], r["observer"]): r for r in csv.DictReader((SET / "expected.tsv").open(encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)}
bad = 0
for n, (name, observer) in enumerate(TEN, 1):
    f = out / f"{n:02}-{name}"; start = out / "one.json"
    start.write_bytes(docs[name] if name in docs else (T / f"compiler/m2/editions/E3/mixed/{name}.json").read_bytes())
    subprocess.run([sys.executable, "-B", str(T / "docs/start/run_sheet.py"), "run", str(f), str(start), observer, "--", ev, "{key}", "{observer}", "program-stdin", "{bytes}"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    s = json.loads((f / "run.json").read_bytes()); w = want.get((name, observer))
    said = "no frozen answer of edition 4" if w is None else "as frozen" if (s["exit"], s["record"]["bytes"], s["record"]["sha256"]) == (int(w["exit"]), int(w["bytes"]), w["sha256"]) else "NOT AS FROZEN"
    bad += said == "NOT AS FROZEN"; print(f.name, observer, "exit", s["exit"], s["record"]["bytes"], "bytes", said); start.unlink()
sys.exit(bad)
