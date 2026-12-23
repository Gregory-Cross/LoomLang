"""0340 review: own judge (from the theorem's statement), own price interpreter (from EDITION.md E3-b/E3-c),
own document builder and streaming runner of the reference evaluator. Imports nothing of the author's."""
import json,re,subprocess,os
EVAL=os.environ.get('LOOM_EVAL','evaluator'); PROG=os.environ.get('LOOM_0340','.')
class Cs(tuple): __slots__=()          # a case value (choice,number,payload)
NONE=Cs(('option',0,()));YES=Cs(('truth',1,()));NO=Cs(('truth',0,()))
def load(n): return json.load(open(os.path.join(PROG,n)))
def isn(x): return type(x) is int
def ist(x): return type(x) is tuple
def bl(x): return x.bit_length() or 1
def hh(x): return bl(x) if isn(x) else 1
LIT={'n0':0,'n1':1,'n2':2,'e':(),'none':NONE,'yes':YES,'no':NO}
class Cut(Exception): pass
def price_prim(op,x,y):
    a,b=bl(x),bl(y);m=max(a,b);T=4*bl(2*(a+b+2))
    if op=='add': z=x+y;return a+b+(m+1)+T+2*(m+1),bl(z),z
    if op=='sub': z=x-y if x>y else 0;return a+b+a+T+2*(m+1),bl(z),z
    return a+b+3+T+1+(2*m if a==b else 0),2,Cs(('order',(x>y)-(x<y)+1,()))
def run(prog,inp,W=None,C=None):
    """explicit stack; returns (kind,value,w,c,events). Order of tests: work first, then construction."""
    defs=prog['definitions'];w=c=ev=0;vals=[];st=[]
    def pay(a,b=0):
        nonlocal w,c,ev
        if W is not None and w+a>W: raise Cut('work')
        if C is not None and c+b>C: raise Cut('construction')
        w+=a;c+=b;ev+=1
    try:
        pay(1);e=prog['entry'];st.append((0,e,defs[e]['root'],{e+'.'+defs[e]['parameters'][0]:inp}))
        while st:
            f=st.pop()
            if f[0]==0:
                _,d,s,env=f;n=defs[d]['sites'][s];k=n[0]
                if k=='local': pay(1);vals.append(env[n[1]])
                elif k=='literal': pay(1);vals.append(LIT[n[1]])
                elif k=='let': st.append((1,d,s,env));st.append((0,d,n[1],env))
                elif k=='case_of': st.append((2,d,s,env));st.append((0,d,n[1],env))
                else:
                    ch={'call':lambda:n[2],'tuple':lambda:n[1],'prim':lambda:n[2],'get':lambda:n[1:],'length':lambda:n[1:]}[k]()
                    st.append((3,n,len(ch)))
                    for q in reversed(ch): st.append((0,d,q,env))
            elif f[0]==1:
                _,d,s,env=f;env=dict(env);env[d+'.'+s]=vals.pop();st.append((0,d,defs[d]['sites'][s][2],env))
            elif f[0]==2:
                _,d,s,env=f;n=defs[d]['sites'][s];v=vals.pop()
                if type(v) is Cs and v[0]==n[2]:
                    for q,(j,b) in enumerate(n[3]):
                        if j==v[1]: env=dict(env);env[f'{d}.{s}.b{q}']=v[2];st.append((0,d,b,env));break
                    else: st.append((0,d,n[4],env))
                else: vals.append(NONE)
            else:
                _,n,j=f;a=vals[len(vals)-j:];del vals[len(vals)-j:];k=n[0]
                if k=='call': pay(1);g=defs[n[1]];st.append((0,n[1],g['root'],{n[1]+'.'+p:v for p,v in zip(g['parameters'],a)}))
                elif k=='tuple': pay(sum(map(hh,a))+j+1,j+1);vals.append(tuple(a))
                elif k=='length':
                    t=a[0]
                    if ist(t): pay(1+bl(len(t)),bl(len(t)));vals.append(len(t))
                    else: pay(hh(t)+1);vals.append(NONE)
                elif k=='get':
                    t,i=a
                    if ist(t) and isn(i) and i<len(t): pay(2+bl(i));vals.append(t[i])
                    else: pay(hh(t)+hh(i)+1);vals.append(NONE)
                else:
                    if isn(a[0]) and isn(a[1]): x,y,z=price_prim(n[1],*a);pay(x,y);vals.append(z)
                    else: pay(hh(a[0])+hh(a[1])+1);vals.append(NONE)
        return 'result',vals[0],w,c,ev
    except Cut as x: return 'stop',str(x),w,c,ev
def judge(v):
    """the statement: v=(parts,word), parts a multiset of positive naturals with sum n=len(word)>=1, word a
    permutation of 1..n with that cycle type and inversion number = major index"""
    if not(ist(v) and len(v)==2 and ist(v[0]) and ist(v[1])): return False
    p,w=v;n=len(w)
    if n<1 or not all(isn(x) and x>=1 for x in p) or sum(p)!=n: return False
    if not all(isn(x) and 1<=x<=n for x in w) or len(set(w))!=n: return False
    inv=sum(1 for j in range(n) for i in range(j) if w[i]>w[j]); maj=sum(i+1 for i in range(n-1) if w[i]>w[i+1])
    if inv!=maj: return False
    seen=[0]*n;L=[]
    for i in range(n):
        k=0
        while not seen[i]: seen[i]=1;i=w[i]-1;k+=1
        if k: L.append(k)
    return sorted(L)==sorted(p)
def text(v):
    if isn(v): return v
    def g(x): return str(x) if isn(x) else f'{x[0]}.{x[1]}({g(x[2])})' if type(x) is Cs else '⟨'+','.join(map(g,x))+'⟩'
    return g(v)
def doc(prog,inp,W=10**9,C=10**9,sel=('d','entry',1)):
    pool={'n0':0,'n1':1,'n2':2,'e':['tuple',[]],'none':['case','option',2,0,'e'],'yes':['case','truth',2,1,'e'],'no':['case','truth',2,0,'e']}
    idx={0:'n0',1:'n1',2:'n2',():'e',NONE:'none',YES:'yes',NO:'no'}
    CN={'option':2,'order':3,'truth':2}
    def put(v):
        key=v if isn(v) else (type(v).__name__,tuple(v)) if v not in idx else v
        if key in idx: return idx[key]
        ent=v if isn(v) else ['case',v[0],CN[v[0]],v[1],put(v[2])] if type(v) is Cs else ['tuple',[put(x) for x in v]]
        lab='q%d'%len(pool);pool[lab]=ent;idx[key]=lab;return lab
    r=put(inp);g={}
    if W is not None:g['W']=W
    if C is not None:g['C']=C
    return json.dumps({'batch':'R0340','start':'x','context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},
      'pool':pool,'builtin_pool':['e','none'],'admissions':{'h':r},'offered':['h'],'grant':g,'declarations':[],'program':prog,'selection':list(sel)},separators=(',',':')).encode()
DEB=re.compile(rb'"event_debit":\[(\d+),(\d+)\]')
def native(prog,inp,W=10**9,C=10**9,obs='ordinary',timeout=600):
    b=doc(prog,inp,W,C)
    f=__import__('tempfile').TemporaryFile();f.write(b);f.seek(0)
    p=subprocess.Popen([EVAL,'R0340/x',obs,'program-stdin',str(len(b))],stdin=f,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=1<<20)
    w=c=ev=by=0;last=b''
    for l in p.stdout:
        by+=len(l);last=l
        m=DEB.search(l)
        if m and l.find(b'"kind":"private-event"')>=0:
            x,y=int(m[1]),int(m[2]);w+=x;c+=y;ev+=x>0
    err=p.stderr.read();rc=p.wait()
    if rc: return 'exit%d'%rc,err[:300].decode(),w,c,ev,by
    pr=json.loads(last)['projection']
    if 'result' in pr: return 'result',pr['result'],w,c,ev,by
    if 'stop' in pr: return 'stop',pr['stop'].get('axis'),w,c,ev,by
    return 'other',pr,w,c,ev,by
def partitions(n,hi=None):
    hi=hi or n
    if n==0: yield ();return
    for k in range(min(n,hi),0,-1):
        for r in partitions(n-k,k): yield (k,)+r
