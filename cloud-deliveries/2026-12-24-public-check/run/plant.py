"""One wrong expected answer in a scratch copy of E4's tests, and one wrong number on a page of docs/start. usage: plant.py CLONE EVALUATOR SCRATCH"""
import hashlib, json, lzma, pathlib, shutil, subprocess, sys
C, E, W = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]); shutil.rmtree(W, ignore_errors=True); W.mkdir(parents=True)
sha = lambda b: hashlib.sha256(b).hexdigest(); T = W/"tests"; shutil.copytree(C/"compiler/m2/editions/E4/tests", T)
def run(what, *a):
    q = subprocess.run([sys.executable, "-B", *map(str, a)], capture_output=True, text=True); print(f"{what}: exit {q.returncode}"); print("   " + "\n   ".join((q.stdout + q.stderr).strip()[-900:].splitlines()))
CMD = ["--cmd", E + " {key} {observer} program-stdin {bytes}"]; name = "gap03"
# 1. only the digest in expected.tsv
f = T/"expected.tsv"; old = f.read_text(encoding="utf-8"); rows = old.splitlines(True); k = next(i for i, l in enumerate(rows) if l.startswith(name + "\tordinary\t")); c = rows[k].rstrip("\n").split("\t")
rows[k] = "\t".join(c[:4] + [("0" if c[4][0] != "0" else "1") + c[4][1:]]) + "\n"; f.write_text("".join(rows), encoding="utf-8", newline="")
run("one digest in expected.tsv changed, seal as it was", T/"run.py", *CMD)
# 2. a wrong answer that is consistent: record, expected.tsv and SHA256SUMS (the seal is bypassed here in scratch only)
recs = [json.loads(l) for l in lzma.decompress((T/"records.jsonl.xz").read_bytes()).decode().split("\n")[:-1]]
for r in recs:
    if r[0] == name:
        a, b = r[2], r[2].replace('"committed_pair":[', '"committed_pair":[1', 1); assert a != b; r[2] = b
        rows = [l if not l.startswith(f"{name}\t{r[1]}\t") else "\t".join(l.split("\t")[:3] + [str(len(b.encode())), sha(b.encode())]) + "\n" for l in rows]
f.write_text("".join(rows), encoding="utf-8", newline=""); (T/"records.jsonl.xz").write_bytes(lzma.compress("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs).encode()))
s = T/"SHA256SUMS"; s.write_text("".join(f"{sha((T/l.split('  ')[1]).read_bytes())}  {l.split('  ')[1]}\n" for l in s.read_text().splitlines()), newline="")
run("check of the set sealed anew", T/"run.py", "--check"); run("one wrong record for both observers, sealed anew", T/"run.py", "--set", "large", *CMD)
# 3. a page
D = W/"clone"; shutil.copytree(C, D, ignore=shutil.ignore_patterns(".git", "frozen")); p = D/"docs/start/RUN.md"; t = p.read_text(encoding="utf-8"); assert t.count("Paid in all: 36 work and 3 construction.") == 1
p.write_text(t.replace("Paid in all: 36 work and 3 construction.", "Paid in all: 37 work and 3 construction."), encoding="utf-8"); run("RUN.md says 37 work", D/"docs/start/check_pages.py"); p.write_text(t, encoding="utf-8")
# 4. an evaluator whose build is refused, since a source isn't the locked one
p = D/"reference/ocaml/src/program.ml"; t = p.read_text(encoding="utf-8"); p.write_text(t.replace("Or -> x lor y", "Or -> x lxor y"), encoding="utf-8"); run("the build from a changed source", D/"reference/ocaml/linux-quickstart.py", W/"b", "build")
