"""usage: refrun.py WORK SRC365. The 40 starts on the reference evaluator, every paid event summed by site, against the ledger."""
import sys,json,csv,subprocess,re,collections as C
from ev import *
from panel import load
W,X=sys.argv[1:3]
exp=C.defaultdict(lambda:C.defaultdict(lambda:[0,0,0]))
for r in csv.DictReader(open(W+'/SITES.tsv'),delimiter='\t'):
    if r['site']!='entry':
        for i,k in enumerate('WCE'):exp[r['card'],r['key']][r['definition']+'.'+r['site']][i]+=int(r[k])
def ref(g,x,pool,dec,name='x',selection=None):
    d=document(g,x,name=name,P=pool,decl=dec)
    b=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
    p=subprocess.Popen(['bash','-c','ulimit -s unlimited; exec "$@"','x',W+'/ref/evaluator','R/'+name,'ordinary','program-stdin',str(len(b))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    p.stdin.write(b);p.stdin.close();acc=C.defaultdict(lambda:[0,0,0]);size=0;last=b''
    for l in p.stdout:
        size+=len(l);last=l
        if b'"kind":"private-event"' in l:
            w,c=re.search(rb'"event_debit":\[(\d+),(\d+)\]',l).groups()
            s=re.findall(rb'"site":"([^"]*)","source"|"requested":\[\d+,\d+\],"settled":\[\d+,\d+\],"site":"([^"]*)"',l)
            s=[a or b_ for a,b_ in s][-1].decode()
            a=acc[s];a[0]+=int(w);a[1]+=int(c);a[2]+=1
    return acc,size,last,p.stderr.read()
if __name__=='__main__':
    import time
    S,_=load(X);t0=time.time();ok=0;only=sys.argv[3:] 
    for n,k,f,g,pool,x,dec in S:
        if only and k not in only:continue
        a,size,last,err=ref(g,x,pool,dec,k)
        a={q:z for q,z in a.items()if not q.endswith('.entry')};s=a==exp[n,k];ok+=s
        print(n,k,[sum(z[i]for z in a.values())for i in range(3)],size>>20,'MiB','every site equal'if s else('DIFFERENT',len(a),len(exp[n,k]),last[:300],err[:200],list(a)[:3]),round(time.time()-t0),'s',flush=True)
    print('equal at every site',ok)
