"""genuine.py REPO TOOL EVALUATOR : start documents of the repository through the tool, in process; the record against a plain pipe. Stops after 50 s."""
import sys, json, pathlib, subprocess, tempfile, time, collections, random, concurrent.futures as cf
P=pathlib.Path; repo,tool,ev=map(P,sys.argv[1:4]); sys.path.insert(0,str(tool)); sys.dont_write_bytecode=True; import run_sheet as r; r.print=lambda *a: None
S=[]; seen=set()
for f in repo.rglob("*.json"):
    b=f.read_bytes()
    if len(b)<4_000_000 and b'"context"' in b and b'"grant"' in b and b'"batch"' in b:
        try: d=json.loads(b)
        except ValueError: continue
        if type(d) is dict and {"batch","start","context","grant"}<=d.keys() and "program" in d and b not in seen: seen.add(b); S.append((f,b))
random.Random(8).shuffle(S); t0=time.time(); T=P(tempfile.mkdtemp())
def one(a):
    i,(f,b)=a
    if time.time()-t0>50: return "not reached"
    o=("ordinary","linked-exact")[i%2]; s,why,_=r.run(f,T/str(i),ev,o); p=subprocess.run([str(ev),r.key(b),o,"program-stdin",str(len(b))],input=b,capture_output=True)
    same=(T/str(i)/"record.jsonl").read_bytes()==p.stdout and (T/str(i)/"stderr.txt").read_bytes()==p.stderr and s["exit"]==p.returncode
    c=r.check(T/str(i),ev)[0]["ended"]; return f"{s['ended']} exit {p.returncode}" + ("" if same and c==s["ended"] else " FAULT "+str(f))
with cf.ThreadPoolExecutor(3) as e: C=collections.Counter(e.map(one,enumerate(S)))
print(len(S),"starts",dict(C))
