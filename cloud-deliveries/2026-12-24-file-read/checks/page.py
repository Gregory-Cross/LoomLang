"""What a start document of a4-pair says, by 01-rules.md. says(bytes) gives its meaning, or raises Bad(rule)."""
import sys, re
sys.setrecursionlimit(100000)
class Bad(Exception): pass
def bad(r): raise Bad(r)
OPS=set('add sub compare mul divmod shl shr and or xor'.split())
class Obj(list): pass       # pairs in written order
class Str(bytes): pass
def scalar(b,i):            # T5: length of the scalar at i, by the table of well-formed UTF-8
    c=b[i]
    if c<0x80: return 1
    for lo,hi,n,a,z in ((0xC2,0xDF,2,0x80,0xBF),(0xE0,0xE0,3,0xA0,0xBF),(0xE1,0xEC,3,0x80,0xBF),(0xED,0xED,3,0x80,0x9F),
                        (0xEE,0xEF,3,0x80,0xBF),(0xF0,0xF0,4,0x90,0xBF),(0xF1,0xF3,4,0x80,0xBF),(0xF4,0xF4,4,0x80,0x8F)):
        if lo<=c<=hi:
            t=b[i+1:i+n]
            if len(t)==n-1 and a<=t[0]<=z and all(0x80<=x<=0xBF for x in t[1:]): return n
    bad('T5')
def text(b):
    if len(b)>8_000_000: bad('T1')
    def ws(i):
        while i<len(b) and b[i] in b' \t\n\r': i+=1
        return i
    def string(i):
        if b[i:i+1]!=b'"': bad('T9')
        j=i+1
        while True:
            if j>=len(b): bad('T4')
            if b[j]==0x22: return Str(b[i+1:j]),j+1
            if b[j]<0x20 or b[j]==0x5C: bad('T4')
            j+=scalar(b,j)
    def val(i,d):
        i=ws(i); c=b[i:i+1]
        if c==b'"': return string(i)
        if c in (b'[',b'{'):
            if d==64: bad('T10')
            out=[] if c==b'[' else Obj(); end=b']' if c==b'[' else b'}'; seen=set()
            i=ws(i+1)
            if b[i:i+1]==end: return out,i+1
            while True:
                if c==b'{':
                    k,i=string(ws(i))
                    if k in seen: bad('T9')
                    seen.add(k); i=ws(i)
                    if b[i:i+1]!=b':': bad('T9')
                    v,i=val(i+1,d+1); out.append((k,v))
                else:
                    v,i=val(i,d+1); out.append(v)
                i=ws(i); e=b[i:i+1]
                if e==end: return out,i+1
                if e!=b',': bad('T8')
                i+=1
        m=re.compile(rb'0|[1-9][0-9]*').match(b,i)
        if m: return natural(m.group()),m.end()
        if b[i:i+4]==b'null': return None,i+4
        bad('T7')
    if b[ws(0):ws(0)+1]!=b'{': bad('T2')
    v,i=val(0,0)
    if ws(i)!=len(b): bad('T2')
    return v
def natural(t):
    n=0
    for k in range(0,len(t),4000): p=t[k:k+4000]; n=n*10**len(p)+int(p)
    return n
def rec(x,names,r,opt=''):
    if type(x) is not Obj: bad(r)
    d=dict(x); n={k.encode() for k in names.split()}
    if not n<=set(d) or not set(d)<=n|{k.encode() for k in opt.split()}: bad(r)
    return {k.decode():v for k,v in d.items()}
def st(x,r):
    if type(x) not in (Str,bytes): bad(r)
    return bytes(x)
def nat(x,r):
    if type(x) is not int: bad(r)
    return x
def lst(x,r,n=None):
    if type(x) is not list or n is not None and len(x)!=n: bad(r)
    return x
def mp(x,r):
    if type(x) is not Obj: bad(r)
    return {bytes(k):v for k,v in x}
def name(x,r='P3'):
    x=st(x,r)
    if not x or b'.' in x: bad(r)
    return x
def values(pool):
    done={}; open_=set()
    def go(l):
        if l in done: return done[l]
        if l not in pool or l in open_: bad('V3')
        open_.add(l); e=pool[l]
        if type(e) is int: v=e
        else:
            lst(e,'V1')
            if not e or type(e[0]) is not Str: bad('V1')
            f=bytes(e[0])
            if f==b'natural':
                lst(e,'V1',3); w=nat(e[1],'V1'); s=st(e[2],'V1')
                if w<1 or len(s)!=w or set(s)-set(b'01') or s[-1:]!=b'1' and s!=b'0': bad('V2')
                v=int(s[::-1],2) if len(s)<4000 else int(s[::-1].decode(),2)
            elif f==b'tuple': lst(e,'V1',2); v=('tuple',)+tuple(go(st(q,'V1')) for q in lst(e[1],'V1'))
            elif f==b'case': lst(e,'V1',5); v=('case',st(e[1],'V1'),nat(e[2],'V1'),nat(e[3],'V1'),go(st(e[4],'V1')))
            else: bad('V1')
        open_.discard(l); done[l]=v; return v
    for l in pool: go(l)
    if len(set(done.values()))!=len(done): bad('V4')
    return done
def pattern(p):
    lst(p,'P10')
    if not p or type(p[0]) is not Str: bad('P10')
    if p[0]==b'var': lst(p,'P10',2); return ('var',name(p[1]))
    if p[0]!=b'con': bad('P10')
    lst(p,'P10',4); q=lst(p[3],'P10')
    if len(q)>1: bad('P10')
    return ('con',st(p[1],'P10'),nat(p[2],'P10'),pattern(q[0]) if q else None)
def pvars(p): return [p[1]] if p[0]=='var' else pvars(p[3]) if p[3] else []
def definition(d,x,defs,vals,prof):
    x=rec(x,'parameters sites','P2','root rules')
    if ('root' in x)==('rules' in x): bad('P2')
    ps=[name(p) for p in lst(x['parameters'],'P2')]; sites=mp(x['sites'],'P2')
    for s in list(sites): name(s)
    if len(set(ps))!=len(ps) or b'entry' in ps or b'entry' in sites or set(ps)&set(sites): bad('P3')
    seen=set()
    def go(s,scope):        # (form, its site, the rest)
        t=node(s,scope); return (t[0],d+b'.'+s)+t[1:]
    def node(s,scope):
        s=st(s,'P4')
        if s not in sites or s in seen: bad('P6')
        seen.add(s); e=lst(sites[s],'P4')
        if not e or type(e[0]) is not Str: bad('P4')
        f=bytes(e[0]).decode('latin1')
        size=dict(local=2,literal=2,call=3,let=3,tuple=2,case=4,case_of=5,prim=3,length=2,get=3)
        if len(e)!=size.get(f): bad('P4')
        if f=='local':
            hit=[b for n,b in scope if n==st(e[1],'P4')]
            if len(hit)!=1: bad('P8')
            return ('local',hit[0])
        if f=='literal':
            if st(e[1],'P4') not in vals: bad('P4')
            return ('literal',vals[bytes(e[1])])
        if f=='call':
            c=st(e[1],'P9'); a=lst(e[2],'P9')
            if c not in defs or not a or len(a)!=len(lst(rec(defs[c],'parameters sites','P2','root rules')['parameters'],'P2')): bad('P9')
            return ('call',c)+tuple(go(q,scope) for q in a)
        if f=='let': i=go(e[1],scope); return ('let',i,go(e[2],scope+[(d+b'.'+s,('let',s))]))
        if f=='tuple': return ('tuple',)+tuple(go(q,scope) for q in lst(e[1],'P4'))
        if f=='case': return ('case',st(e[1],'P4'),nat(e[2],'P4'),go(e[3],scope))
        if f=='case_of':
            u=go(e[1],scope); c=st(e[2],'P4'); bs=[]
            for i,b in enumerate(lst(e[3],'P4')):
                lst(b,'P4',2)
                bs.append((nat(b[0],'P4'),go(b[1],scope+[(d+b'.'+s+b'.b%d'%i,('branch',s,i))])))
            return ('case_of',u,c,tuple(bs),None if e[4] is None else go(e[4],scope))
        if f=='prim':
            op=st(e[1],'P5').decode('latin1'); a=lst(e[2],'P5',2)
            if op not in OPS or prof!=b'a4-pair' and op not in ('add','sub','compare'): bad('P5')
            l=go(a[0],scope)
            if a[0]==a[1]: return ('prim',op,l,l)
            return ('prim',op,l,go(a[1],scope))
        if f=='length': return ('length',go(e[1],scope))
        return ('get',go(e[1],scope),go(e[2],scope))
    if 'root' in x: body=('root',go(x['root'],[(d+b'.'+p,('param',p)) for p in ps]))
    else:
        rs=[]
        for i,r in enumerate(lst(x['rules'],'P2')):
            r=rec(r,'patterns body','P2'); pt=[pattern(p) for p in lst(r['patterns'],'P2')]
            vs={v for p in pt for v in pvars(p)}
            rs.append((tuple(pt),go(r['body'],[(d+b'.r%d.'%i+v,('rule',i,v)) for v in sorted(vs)])))
        body=('rules',tuple(rs))
    if seen!=set(sites): bad('P6')
    return tuple(ps),body
def says(b):
    top=rec(text(b),'batch start context pool admissions offered builtin_pool grant declarations program selection','M1')
    st(top['batch'],'M1'); st(top['start'],'M1')
    c=rec(top['context'],'admission admission_map build descriptors export program schedule scope','M2')
    ds=rec(c['descriptors'],'canonical hash profile','M2')
    for k in 'admission admission_map build program'.split(): st(c[k],'M2')
    if (c['export'],c['scope'],ds['canonical'],ds['hash'])!=(b'b',b'serial-root',b'K0',b'H0'): bad('M2')
    prof=st(ds['profile'],'M3')
    if prof not in (b'a4-pair',b'a3b-pair',b'a3a-pair'): bad('M3')
    g=rec(top['grant'],'','M4','W C'); [nat(v,'M4') for v in g.values()]
    vals=values(mp(top['pool'],'V1'))
    adm={h:st(l,'V6') for h,l in mp(top['admissions'],'V6').items()}
    if any(l not in vals for l in adm.values()): bad('V6')
    off=st(lst(top['offered'],'V6',1)[0],'V6')
    for l in lst(top['builtin_pool'],'V7'):
        if st(l,'V7') not in vals: bad('V7')
    dc=top['declarations']
    dc=[(bytes(k),nat(n,'V8')) for k,n in dc] if type(dc) is Obj else [(st(lst(p,'V8',2)[0],'V8'),nat(p[1],'V8')) for p in lst(dc,'V8')]
    for k,_ in dc:
        if any(m in k.decode() for m in '.(),⟨⟩'): bad('V8')
    p=rec(top['program'],'entry definitions','P1'); defs=mp(p['definitions'],'P1'); [name(d) for d in defs]
    prog={d:definition(d,x,defs,vals,prof) for d,x in defs.items()}
    en=st(p['entry'],'P1')
    if en not in prog or prog[en][1][0]!='root' or len(prog[en][0])!=1: bad('P1')
    def sel(x,r): lst(x,r,3); return st(x[0],r),st(x[1],r),nat(x[2],r)
    sel(top['selection'],'M6'); sch=c['schedule']
    if type(sch) is Str:
        if sch!=b'no-external-interruption': bad('M5')
        sch=None
    else:
        o=rec(sch,'selection after cause','M5'); q=sel(o['selection'],'M5')
        if o['after'] not in (b'before-quote',b'hold',b'commit') or type(o['cause']) is not Str or q[2]==0 or q[0] not in defs: bad('M5')
        node=mp(rec(defs[q[0]],'parameters sites','P2','root rules')['sites'],'P2').get(q[1])
        if q[1]==b'entry':
            if q[0]!=en: bad('M5')
        elif node is None or node[0] in (b'let',b'case_of'): bad('M5')
        sch=(q,bytes(o['after']),bytes(o['cause']))
    return dict(entry=en,program=prog,input=vals[adm[off]] if off in adm else None,W=g.get('W'),C=g.get('C'),
                declarations=dc,schedule=sch,profile=prof)
if __name__=='__main__':
    for f in sys.argv[1:]:
        try: m=says(open(f,'rb').read()); print(f,'says',m['entry'],m['W'],m['C'],len(m['program']))
        except Bad as e: print(f,'bad',e)
