"""Take away guards / branches one at a time: every case_of on order in the 78 definitions is replaced by each of its arms; every zrow kind rule body by #one.
For each: does the author's 5000+2016 direct inputs + 5 review controls notice (value wrong)? do mine?  usage: mut.py LIB out.json"""
import sys,json,copy,random
from interp import *;from oracle import *;from gen import G
def unpack(a): return a if type(a) is int else K(a[1],a[2],unpack(a[3])) if a[0]=='case' else tuple(map(unpack,a[1]if len(a)==2 and type(a[1]) is list and a[1] and type(a[1][0]) is list and 0 else a[1:]))
def main():
    lib=json.load(open(sys.argv[1]));D=lib['program']['definitions'];ops=list(ARITY)
    calls=lambda d:{s[1] for s in D[d]['sites'].values() if s[0]=='call'}
    def clo(d):
        t=[d];q=set()
        while t:
            x=t.pop()
            if x not in q:q.add(x);t+=calls(x)
        return q
    reach={o:clo(o) for o in ops}
    au=[(r['op'],unpack(r['args'])) for f in('new','distinct') for r in json.load(open('auth_%s.json'%f))]
    au+=[(json.loads(l)['op'],unpack(json.loads(l)['args'])) for l in open(sys.argv[3])]
    g=G(9);mine=[(o,g.args(o,k)) for o in ops for k in['small','edge','bad','bad']*(40 if o!='frac_solve' else 15)]
    m0=M(lib,cap=200000)
    for nm,s in(('author',au),('mine',mine)):
        n=sum(not same(m0.call(o,list(x)),expect(o,list(x))) for o,x in s);print(nm,len(s),'mismatch on unchanged library',n)
    from proposed import P as PR
    prop=[(o,x) for o,x,_ in PR];assert all(same(m0.call(o,x),e) and same(expect(o,x),e) for o,x,e in PR)
    def light(s):
        r=[]
        for o,x in s:
            m0.call(o,list(x))
            if m0.E<12000:r.append((o,x))
        return r
    au,mine=light(au),light(mine);print('kept under 12000 events',len(au),len(mine))
    exp={id(s):[expect(o,list(x)) for o,x in s] for s in(au,mine,prop)}
    muts=[]
    for d,v in D.items():
        if d in('main','frac_z_main'): continue
        for n,x in v['sites'].items():
            if x[0]=='case_of' and x[2]=='order':
                for i,(j,b) in enumerate(x[3]): muts.append((d,n,'arm%d'%j,b))
        for i,r in enumerate(v.get('rules',[])):
            if v['sites'][r['body']][0]=='call' and d.endswith('isint'): muts.append((d,'rule%d'%i,'one',None))
    out=[]
    for d,n,w,b in muts:
        L2=dict(lib);P=dict(D);v=copy.deepcopy(D[d]);P[d]=v
        if n[:4]=='rule': b=v['rules'][int(n[4:])]['body'];v['sites'][b]=['literal','one']
        else: v['sites'][n]=v['sites'][b]; 
        if n[:4]!='rule' and v['sites'][n][0]=='case_of':  # branch binders are named by site: rename
            s=json.dumps(v).replace('"%s.%s.b'%(d,b),'"%s.%s.b'%(d,n));P[d]=json.loads(s)
        elif n[:4]!='rule' and v['sites'][n][0]=='let':
            s=json.dumps(v).replace('"%s.%s"'%(d,b),'"%s.%s"'%(d,n));P[d]=json.loads(s)
        m=M({'program':{'definitions':P},'pool':lib['pool']},cap=30000);row=[d,n,w]
        for s in(au,mine,prop):
            hit=None
            for (o,x),e in zip(s,exp[id(s)]):
                if d not in reach[o]: continue
                try: ok_=same(m.call(o,list(x)),e)
                except (Unmatched,Cap,RecursionError): ok_=False
                if not ok_: hit=(o,show(tuple(x))[:200]);break
            row.append(hit)
        out.append(row)
    json.dump(out,open(sys.argv[2],'w'))
    print('mutants',len(out),'proposed notices of those the author misses',sum(r[3] is None and r[5] is not None for r in out),'author notices',sum(r[3] is not None for r in out),'mine notices',sum(r[4] is not None for r in out))
    for r in out:
        if r[3] is None: print(r)
if __name__=="__main__": big(main)
