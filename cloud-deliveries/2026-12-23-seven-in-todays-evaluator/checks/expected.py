"""expected.py EVALUATOR STARTS TSV [write] : compares exit, bytes and SHA-256 of every start's record with TSV, or writes TSV."""
import json,hashlib,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
ev,st,tsv=sys.argv[1:4]
def one(a):
    s,o=a; d=json.loads(s); b=s.encode(); p=subprocess.run([ev,d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=30); e='-'
    if p.returncode==0:
        q=json.loads(p.stdout.splitlines()[-1])['projection']; e=json.dumps(q.get('stop') or q['result'],separators=(',',':')); e=e if len(e)<60 else e[:57]+'...'
    return '\t'.join([d['start'],o,str(p.returncode),str(len(p.stdout)),hashlib.sha256(p.stdout).hexdigest(),e])
with ThreadPoolExecutor(4) as t: r=list(t.map(one,[(l.strip(),o) for l in open(st,encoding='utf-8') if l.strip() for o in('ordinary','linked-exact')]))
new=['start\tobserver\texit\tbytes\tsha256 of the record\tending']+r
if sys.argv[4:]==['write']: open(tsv,'w',newline='\n').write('\n'.join(new)+'\n'); print('written',len(r))
else:
    old=open(tsv).read().splitlines(); bad=[a.split('\t')[:2] for a,b in zip(old,new) if a!=b]; print('runs',len(r),'different',len(bad)+abs(len(old)-len(new)),bad[:5]); sys.exit(bool(bad) or len(old)!=len(new))
