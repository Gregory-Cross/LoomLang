"""page0415.py EVALUATOR 0415-FOLDER : runs its 40 starts under both observers and compares each line with its records, naming every
member that differs. An own check of the comparer: the first record with one digit changed must show a difference."""
import json,subprocess,sys,pathlib,collections
ev,d=sys.argv[1],pathlib.Path(sys.argv[2])
def diff(a,b,p=''):
    if type(a)!=type(b): yield p,a,b
    elif isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if k not in a: yield p+'/'+k,'<absent>',b[k]
            elif k not in b: yield p+'/'+k,a[k],'<absent>'
            else: yield from diff(a[k],b[k],p+'/'+k)
    elif isinstance(a,list):
        if len(a)!=len(b): yield p+'/#',a,b
        else:
            for i,(x,y) in enumerate(zip(a,b)): yield from diff(x,y,p+'/'+str(i))
    elif a!=b: yield p,a,b
n=eq=0; kinds=collections.Counter(); ex={}; ends=collections.Counter()
for f in sorted((d/'starts').glob('*.json')):
    raw=f.read_bytes().strip(); s=json.loads(raw)
    for o in('ordinary','linked-exact'):
        r=subprocess.run([ev,s['batch']+'/'+s['start'],o,'program-stdin',str(len(raw))],input=raw,capture_output=True)
        want=(d/'records'/f'{f.stem}-{o}.jsonl').read_bytes(); n+=1
        A=[json.loads(l) for l in want.splitlines()]; B=[json.loads(l) for l in r.stdout.splitlines()]
        ends[(r.returncode,json.dumps(B[-1]['projection'].get('stop','result')) if B else r.stderr.decode()[:120])]+=1
        if r.stdout==want: eq+=1; continue
        ds=list(diff(A,B))
        if not ds: ds=[('bytes only','','')]
        for p,a,b in ds:
            key='/'.join('*' if q.isdigit() else q for q in p.split('/')); kinds[key]+=1; ex.setdefault(key,(f.stem,o,p,json.dumps(a)[:200],json.dumps(b)[:200]))
print('runs',n,'equal bytes',eq); print(ends)
for k,c in kinds.most_common(40): print(c,k,'| page',ex[k][3],'| evaluator',ex[k][4],'|',ex[k][0],ex[k][1],ex[k][2])
ctl=A; x=json.loads(json.dumps(A)); x[0]['balances_before'][0]+=1; assert len(list(diff(A,x)))==1
