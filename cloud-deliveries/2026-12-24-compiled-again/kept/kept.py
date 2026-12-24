"""Three real programs as compiled programs. PROPOSED as a kept test beside a4_set.py; each asks for something that no document of edition 4's set tries.
python3 -B kept.py TREE NEW_FOLDER     Linux: gcc and the stand-ins of editions/E3/tests/linux. Exit 0 and PASS, or 1.
kept.json has the bytes, lines and SHA-256 of the record for each observer. Both the evaluator and the compiled program gave them, on two builds of two people."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "tools")); import again
tree, out = sys.argv[1:]; out = pathlib.Path(out); out.mkdir(); bad = 0; due = json.loads((HERE / "kept.json").read_text())
for name, row in due.items():
    start = HERE / (name + ".json"); again.build(tree, start, out / name)
    for observer, want in row["records"].items():
        c, s = again.Child("compiled", out / name / "program", tree, start, observer), again.Stream()
        while b := again.os.read(c.p.stdout.fileno(), 1 << 16): s.take(b)
        end = c.end(); got = [s.size, s.lines, s.sha.hexdigest()]; ok = got == want and end["exit"] == 0 and end["closed"] and not end["stderr"] and again.ending(s.last) == json.dumps(row["result"], ensure_ascii=False)
        bad += not ok; print("ok    " if ok else "FAILED", name, observer, "" if ok else (got, end))
print("FAILED" if bad else "PASS"); sys.exit(bad > 0)
