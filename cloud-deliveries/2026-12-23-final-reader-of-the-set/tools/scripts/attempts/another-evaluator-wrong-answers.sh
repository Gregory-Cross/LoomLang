# the evaluator is not the one of the commit, and wrong answers are stored that fit it (a literal costs 2)
Q=$G/wrong; cat > $G/wrong.py <<X
import subprocess,sys
p=subprocess.run(sys.argv[1:],input=sys.stdin.buffer.read(),capture_output=True)
sys.stdout.buffer.write(p.stdout.replace(b"\"unreached\"",b"\"unreach3d\"")); sys.stdout.flush(); sys.stderr.buffer.write(p.stderr); sys.stderr.flush(); sys.exit(p.returncode)
X
sh $S/wrap.sh $Q $G/wrong.py $G/ref
python3 - $E/tests <<X
import sys,json; sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True
import run; from pathlib import Path
h=Path(sys.argv[1]); rec=[json.loads(l) for l in run.gzip.decompress((h/"records.jsonl.gz").read_bytes()).decode().split("\n")[:-1]]
for r in rec: r[2]=r[2].replace("\"unreached\"","\"unreach3d\"")
(h/"records.jsonl.gz").write_bytes(run.pack("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rec).encode())); t={(a,b):c for a,b,c in rec}
rows=[json.loads(l) for l in open(h/"expected.jsonl",encoding="utf-8")]
for r in rows:
    for o,e in r["answers"].items():
        if (r["name"],o) in t: e["sha256"]=run.sha(t[r["name"],o].encode())
open(h/"expected.jsonl","w",encoding="utf-8").write("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))
X
