"""Own helpers: starts, honest certificates (built independently), the fast reader and the real evaluator with a counted stream."""
import json,subprocess,os,itertools,sys
S=os.environ['SCR']   # scratch folder: src/0363, ev/evaluator, work/0363
A=S+'/src/0363/2026-12-23-DOT-0363-CODES-THAT-CORRECT-ERRORS';B=S+'/work/0363';EXE=S+'/ev/evaluator'
CHI={'option':0,'order':1,'truth':2,'code':3}
class Case(tuple):pass          # Case((name,j,payload)); naturals int, tuples tuple
NONE=Case(('option',0,()))
def frz(x):
    if isinstance(x,dict):c=x['case'];return Case((c[0],c[1],frz(c[2])))
    return tuple(map(frz,x)) if isinstance(x,(list,)) else x
def txt(x):
    if isinstance(x,Case):return '<%d %d %s>'%(CHI[x[0]],x[1],txt(x[2]))
    return str(x) if type(x)==int else '('+' '.join(map(txt,x))+')'
PR={k:json.load(open(A+'/'+f)) for k,f in (('p','PROGRAM.json'),('x','PROGRAM-extension.json'))}
def start(obj,W=10**9,C=10**9,which='p',prog=None,key='t'):
    pool={'zero':0,'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'true':['case','truth',2,1,'empty'],'false':['case','truth',2,0,'empty']}
    n={'p':4,'x':5}[which];cnt={'option':2,'truth':2,'order':3,'code':n}
    seen={('i',i):k for i,k in enumerate(list(pool)[:7])};seen[('t',())]='empty';seen[('c','option',0,'empty')]='none';seen[('c','truth',1,'empty')]='true';seen[('c','truth',0,'empty')]='false'
    def ins(x):
        if isinstance(x,Case):p=ins(x[2]);k=('c',x[0],x[1],p);v=['case',x[0],cnt[x[0]],x[1],p]
        elif type(x)==int:k=('i',x);v=x
        else:t=[ins(y) for y in x];k=('t',tuple(t));v=['tuple',t]
        if k not in seen:seen[k]='q%d'%len(pool);pool[seen[k]]=v
        return seen[k]
    r=ins(obj)
    return {'batch':'R0363','start':key,'context':{'admission':'a','admission_map':'am','build':'b','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'codes','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':r},'offered':['input'],'grant':{'W':W,'C':C},'declarations':[['code',n]],'program':prog or PR[which],'selection':['check','entry',1],'builtin_pool':['empty','none']}
def evaluate(doc,timeout=560):
    """stream the evaluator's records: count bytes and paid events, keep only the last two lines."""
    raw=json.dumps(doc,separators=(',',':')).encode();key=doc['batch']+'/'+doc['start']
    import threading
    p=subprocess.Popen([EXE,key,'ordinary','program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=1<<20)
    threading.Thread(target=lambda:(p.stdin.write(raw),p.stdin.close()),daemon=True).start()
    n=ev=0;lastev=last=b''
    for l in p.stdout:
        n+=len(l)
        if b'"kind":"private-event"' in l:ev+=1;lastev=l
        last=l
    err=p.stderr.read();p.wait()
    pr=json.loads(last) if last else {};le=json.loads(lastev) if lastev else {}
    j=pr.get('projection',{})
    return {'exit':p.returncode,'bytes':n,'E':ev,'paid':le.get('committed_pair',[0,0]),'kind':pr.get('kind'),'out':str(j['result']) if 'result' in j else 'failure' if 'failure' in j else 'stop' if 'stop' in j else '?','err':err[:200].decode()}
def fast(objs,which='p',prog=None,cap=0,ecap=None):
    r=subprocess.run([B+'/runv',prog or B+'/'+which+'.txt',str(cap)]+([str(ecap)] if ecap else []),input='\n'.join(map(txt,objs))+'\n',capture_output=True,text=True)
    out=[(a[0],int(a[1]),int(a[2]),int(a[3]),a[4]) for a in (l.split(' ',4) for l in r.stdout.splitlines())]
    assert len(out)==len(objs),(len(out),len(objs),r.returncode,r.stderr[:300]);return out
# own constructions with bit masks (bit i of a mask = coordinate i)
def span(M):
    s=[0]
    for g in M:s+=[x^g for x in s]
    return s
def mind(M):return min((bin(x).count('1') for x in span(M) if x),default=None)
def vec(x,n):return tuple(x>>i&1 for i in range(n))
def dual(M,n):
    """dual by echelon form; returned as masks"""
    R={}
    for g in M:
        for p in sorted(R):
            if g>>p&1:g^=R[p]
        if g:
            p=(g&-g).bit_length()-1
            for q in R:
                if R[q]>>p&1:R[q]^=g
            R[p]=g
    return [sum(1<<p for p in R if R[p]>>j&1)|1<<j for j in range(n) if j not in R]
def syn(H,I):
    a=0
    for h in H:a=2*a+(sum(h>>i&1 for i in I)&1)
    return a
def strong(H,n,q,t):
    Q=[I for l in range(t+1) for I in itertools.combinations(range(n),l)];s=[syn(H,I) for I in Q]
    R=sorted(range(len(Q)),key=lambda i:s[i]);pos=[0]*len(Q)
    for a,i in enumerate(R):pos[i]=a
    return (tuple(vec(h,n) for h in H),q,t,tuple((I,s[i],pos[i]) for i,I in enumerate(Q)),tuple(R))
def wit(M,n,w):
    for c,x in enumerate(span(M)):
        if bin(x).count('1')==w:return (vec(c,len(M)),vec(x,n))
def plain(M,n,d,w=None):return (n,tuple(vec(g,n) for g in M),d,0,w or wit(M,n,d),tuple(vec(x,n) for x in span(M)))
def extm(M,n):return [g|(bin(g).count('1')&1)<<n for g in M]
