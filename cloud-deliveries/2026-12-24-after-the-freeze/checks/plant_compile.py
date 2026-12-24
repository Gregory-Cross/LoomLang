"""plantc.py REPO EVALUATOR: my own faults in linux-compile.py and a4_real, each must make its test fail"""
import shutil,subprocess,sys,tempfile,pathlib
from concurrent.futures import ThreadPoolExecutor
R,E=map(pathlib.Path,sys.argv[1:3])
F=[("linux-compile.py","control","",""),
("linux-compile.py","equal length is enough","if n and a.held[:n] != b.held[:n]:","if n and len(a.held[:n]) != len(b.held[:n]):"),
("linux-compile.py","an exit other than 0 is fine","ending(self.tail) if self.exit == 0 else None","ending(self.tail)"),
("linux-compile.py","one record may be longer",'if longer: return "DIFFERENT"','if longer and 0: return "DIFFERENT"'),
("linux-compile.py","nothing compared is SAME",'"BOTH REFUSED, nothing compared"','"SAME"'),
("linux-compile.py","always exit 0",'sys.exit(0 if word == "SAME" else 1)','sys.exit(0)'),
("m2/development/a4_real.json","a program gone",None,None)]
def one(f):
    with tempfile.TemporaryDirectory() as t:
        t=pathlib.Path(t); shutil.copytree(R/"compiler",t/"compiler",ignore=shutil.ignore_patterns("frozen","E1","E2")); shutil.copytree(R/"docs/start",t/"docs/start")
        p=t/"compiler"/f[0]; s=p.read_text(encoding="utf-8")
        if f[2] is None:
            import json; d=json.loads(s); d.pop(next(iter(d))); p.write_text(json.dumps(d)); c=[sys.executable,"-B",str(t/"compiler/m2/development/a4_real.py"),str(t/"o"),str(E)]
        else:
            assert not f[2] or s.count(f[2])==1,f; p.write_text(s.replace(f[2],f[3]) if f[2] else s,encoding="utf-8"); c=[sys.executable,"-B",str(t/"compiler/linux_compile_test.py"),str(E)]
        q=subprocess.run(c,capture_output=True,text=True,timeout=100); return f"{'passes ' if q.returncode==0 else 'noticed'} {f[1]}: {(q.stdout+q.stderr).strip().splitlines()[-1][:120]}"
with ThreadPoolExecutor(3) as x: print("\n".join(x.map(one,F)))
