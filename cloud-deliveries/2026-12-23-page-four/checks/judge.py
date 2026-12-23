"""judge.py EVALUATOR : runs the 508 documents of set-for-seven for both observers against expected.tsv"""
import sys,json,subprocess,hashlib,concurrent.futures as F
ev=sys.argv[1]; D=sys.argv[2]
exp={}
for l in open(D+'/expected.tsv'):
    p=l.rstrip('\n').split('\t')
    exp[(p[0],p[1])]=p[2:]
docs=[l for l in open(D+'/starts.jsonl','rb')]
def go(a):
    l,o=a; d=json.loads(l)
    r=subprocess.run([ev,d['batch']+'/'+d['start'],o,'program-stdin',str(len(l))],input=l,capture_output=True)
    return d['start'],o,r.returncode,len(r.stdout),hashlib.sha256(r.stdout).hexdigest()
bad=[]; n=0
with F.ThreadPoolExecutor(4) as x:
    for s,o,c,ln,h in x.map(go,[(l,o) for l in docs for o in('ordinary','linked-exact')]):
        n+=1; e=exp.get((s,o))
        if e is None or [str(c),str(ln),h]!=e: bad.append((s,o,c,e and e[0]))
print(n,'runs',len(bad),'different',len({b[0] for b in bad}),'documents'); print(sorted({b[0] for b in bad})[:200])
