"""List every guard of a program graph and remove each once; which author inputs notice?  usage: guards.py -> work/guards.json"""
import json,subprocess
from lib import *
from flat import flat
VALUE={'xor','bridge','weight','colParity','wordScan','wordProof','pow2','dot','residue','pivot','subsetParity','syndrome'}
def desc(D,s,depth=0):
    x=D['sites'][s];g=lambda z:desc(D,z,depth+1)
    k=x[0]
    if k=='local':
        b=x[1].split('.');r=b[-1]
        if len(b)==2 and b[1] not in D['parameters']:r='let('+b[1]+')'
        return r
    if k=='literal':return x[1]
    if k=='call':return x[1]+'('+','.join(map(g,x[2]))+')'
    if k=='prim':return x[1]+'('+','.join(map(g,x[2]))+')'
    if k in('length','get'):return k+'('+','.join(g(z) for z in x[1:])+')'
    return k
def guards(P,only=None):
    out=[]
    for n,D in P['definitions'].items():
        if only and n not in only:continue
        S=D['sites'];seen=set()
        def lit(s,v):return S[s][0]=='literal' and S[s][1]==v
        for s,x in S.items():
            if x[0]=='case_of' and x[2]=='truth' and lit(x[3][0][1],'false'):out.append((n,x[1],'gate'))
        # result positions of truth-valued definitions
        def tail(s,arm=''):
            x=S[s]
            if x[0]=='let':tail(x[2])
            elif x[0]=='case_of':
                for j,t in x[3]:
                    if x[2]=='truth' and j==0 and lit(t,'false'):continue
                    if lit(t,'false'):out.append((n,t,'%s.%d arm'%(x[2],j)))
                    else:tail(t)
            elif x[0]=='call' and x[1]!=n and n not in('check','plain','strong','extCheck'):out.append((n,s,'result'))
        if n not in VALUE:tail(D['root'])
    return out
if __name__=='__main__':
    rows=[json.loads(l) for l in open(B+'/arch/PREDICTIONS.jsonl')]+[json.loads(l) for l in open(A+'/EXTRA-PREDICTIONS.jsonl')]
    cs=json.load(open(A+'/reader/cases.json'))
    tp=[(r['key'],frz(r['input']),r['expected']) for r in rows]+[('reader-'+r['name'],frz(r['input']),r['expected']) for r in cs]
    tx=[(r['key'],frz(r['input']),r['expected']) for r in map(json.loads,open(A+'/EXTENSION-PREDICTIONS.jsonl'))]
    res=[]
    for w,T,only in (('p',tp,None),('x',tx,None)):
        P=PR[w];T=sorted(T,key=lambda t:len(txt(t[1])))
        def outs(prog):
            o=fast([t[1] for t in T],w,prog,0,30000000);return [int(a[0][4:]) if a[0].startswith('code') else a[0] if a[0].startswith('stop') else None for a in o]
        assert outs(None)==[t[2] for t in T]
        for n,s,kind in guards(P):
            f=B+'/m_%s_%s_%s.txt'%(w,n,s);open(f,'w').write(flat(P,[(n,s,'true')]))
            o=outs(f);bad=[(t[0],a) for t,a in zip(T,o) if a!=t[2]]
            res.append(dict(prog=w,site=n+':'+s,kind=kind,what=desc(P['definitions'][n],s),noticed=len(bad),by=bad[:3],file=f))
    json.dump(res,open(B+'/guards.json','w'),indent=0)
    for w in 'px':
        r=[x for x in res if x['prog']==w];print(w,'guards',len(r),'noticed',sum(x['noticed']>0 for x in r),'unnoticed',sum(x['noticed']==0 for x in r))
        for x in r:
            if not x['noticed']:print('  UNNOTICED',x['site'],x['kind'],x['what'])
