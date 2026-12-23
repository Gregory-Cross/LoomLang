"""old_and_new.py OLD-E3RUN NEW-E3RUN CHECKS-FOLDER SEED COUNT: the same bytes printed for edition 3, under both rules for names"""
import sys, subprocess, runpy, io, json, contextlib, tempfile, pathlib
old, new, ck, seed, count = sys.argv[1:6]
here = pathlib.Path(__file__).resolve().parent
sys.argv = [str(here/"drawn.py"), "/bin/false", new, ck, seed, count, "add", "sub", "compare"]
src = (here/"drawn.py").read_text().split("with ThreadPoolExecutor(4)")[0].replace('"a4-pair"', '"a3b-pair"')
g = {"__file__": str(here/"drawn.py"), "__name__": "x"}; exec(compile(src, "drawn", "exec"), g)
docs = g["lines"] + [l for l in (pathlib.Path(ck)/"starts.jsonl").read_text().split("\n") if l] + [l for l in (pathlib.Path(ck)/"later.jsonl").read_text().split("\n") if l]
f = pathlib.Path(tempfile.mkdtemp())/"d"; f.write_text("\n".join(docs) + "\n")
bad = 0
for flag in ([], ["--earlier"]):
    a, b = (subprocess.run([p, *flag, str(f)], capture_output=True, check=True).stdout.split(b"\n") for p in (old, new))
    d = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]; prof = [json.loads(docs[i])["context"]["descriptors"]["profile"] for i in d]
    print(flag or "today's rule", len(a)-1, "documents,", sum(b"refused" in x for x in a), "refused by the old;", len(d), "lines differ,", sum(p == "a4-pair" for p in prof), "of them of the profile a4-pair")
    bad += len(a) != len(b) or any(p != "a4-pair" for p in prof)
sys.exit(bool(bad))
