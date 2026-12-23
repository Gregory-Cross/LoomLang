"""Independent small E3 price/meaning model for *only* emitted forms."""
from collections import Counter
def width(n):return max(1,n.bit_length())
def isnum(x):return type(x)==int
NONE=('case','option',0,())
def iscase(x):return isinstance(x,tuple) and len(x)==4 and x[0]=='case'
def istuple(x):return isinstance(x,tuple) and not iscase(x)
def model(doc):
    pool=doc['pool']; definitions=doc['program']['definitions']; tally=Counter();W=C=E=0
    def charge(row,w,c):
        nonlocal W,C,E
        assert w>0 and c>=0
        if W+w>doc['grant']['W'] or C+c>doc['grant']['C']:raise RuntimeError('model grant reached')
        W+=w;C+=c;E+=1;tally[row]+=1
    def h(x):return width(x) if isnum(x) else 1
    def read(k):
        v=pool[k]
        if isnum(v):return v
        if v[0]=='tuple':return tuple(read(k) for k in v[1])
        if v[0]=='case':return ('case',v[1],v[3],read(v[4]))
        raise ValueError(v)
    def evaldef(f,args):
        d=definitions[f];env=dict(zip((f+'.'+x for x in d['parameters']),args,strict=True))
        def site(s,env):
            k,*a=d['sites'][s]
            if k=='literal':charge('literal',1,0);return read(a[0])
            if k=='local':charge('local',1,0);return env[a[0]]
            if k=='let':
                v=site(a[0],env)
                return site(a[1],dict(env,**{f+'.'+s:v}))
            if k=='length':
                t=site(a[0],env)
                if not istuple(t):charge('length.bad',h(t)+1,0);return NONE
                j=len(t);charge('length',1+width(j),width(j));return j
            if k=='get':
                t=site(a[0],env);i=site(a[1],env)
                if istuple(t) and isnum(i) and i<len(t):
                    charge('get.in',2+width(i),0);return t[i]
                charge('get.bad',h(t)+h(i)+1,0);return NONE
            if k=='prim':
                op=a[0];x,y=[site(q,env) for q in a[1]]
                if not(isnum(x) and isnum(y)):charge(op+'.bad',h(x)+h(y)+1,0);return NONE
                A,B=width(x),width(y);m=max(A,B);p=width(2*(A+B+2))
                if op=='compare':
                    charge('compare',A+B+3+4*p+1+(2*m if A==B else 0),2)
                    return ('case','order',0 if x<y else 1 if x==y else 2,())
                if op in ('add','sub'):
                    v=x+y if op=='add' else max(x-y,0)
                    charge(op,A+B+(m+1 if op=='add' else A)+4*p+2*(m+1),width(v));return v
                raise ValueError(op)
            if k=='case_of':
                v=site(a[0],env)
                for tag,body in a[2]:
                    if iscase(v) and v[1]==a[1] and v[2]==tag:return site(body,env)
                return site(a[3],env) if iscase(v) and v[1]==a[1] else NONE
            if k=='call':
                vals=[site(x,env) for x in a[1]]
                charge('call',1,0);return evaldef(a[0],vals)
            raise ValueError(k)
        if 'rules' in d:
            for j,rule in enumerate(d['rules']):
                pat=rule['patterns'][0];v=args[0]
                if pat[0]=='var':
                    return site(rule['body'],{f+'.r'+str(j)+'.'+pat[1]:v})
                if pat[0]=='con' and iscase(v) and v[1]==pat[1] and v[2]==pat[2] and v[3]==():
                    return site(rule['body'],{})
            raise ValueError('unmatched')
        return site(d['root'],env)
    charge('entry',1,0);out=evaldef(doc['program']['entry'],[read(doc['admissions']['input'])])
    return dict(output=out,W=W,C=C,E=E,rows=dict(tally))
