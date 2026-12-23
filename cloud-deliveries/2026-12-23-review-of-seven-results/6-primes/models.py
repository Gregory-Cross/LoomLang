"""usage: models.py DELIVERY. The author's eight wrong mathematical definitions, written again by me; compares the lists of MATH-MODELS.json.
Then the 9 guards whose loss in the real program makes a false statement possible, on the old 307 and on all 320 inputs."""
import json,sys
from interp import *;from quick import *;import faults,corpus
nat=lambda x:type(x) is int
def ok(n,c,m):
    if not(nat(n) and n>=2 and type(c) is K and c.ch=='pcert'): return False
    if c.t==0: return (n==2 or m=='all_leaves') and c.v==()
    if n==2 or type(c.v) is not tuple or len(c.v)!=2: return False
    g,fs=c.v
    if not(nat(g) and 1<g<n and type(fs) is tuple and fs): return False
    l=a=1
    for r in fs:
        if type(r) is not tuple or len(r)!=4: return False
        q,e,t,ch=r
        if not(all(map(nat,(q,e,t))) and l<q<n and 0<e<n and 0<t<n): return False
        if m!='wrong_quotient' and q*t!=n-1 or m!='fermat_only' and pow(g,t,n)==1 or m!='trust_child' and not ok(q,ch,m): return False
        a*=q**e;l=q
        if a>n-1: return False
    return (m=='partial_product' or a==n-1) and (m=='order_only' or pow(g,n-1,n)==1)
def ans(x,m):
    n,c=x
    if not nat(n) or type(c) is not K: return 'refused'
    if c.t==0: return 'prime' if ok(n,c.v,m) else 'refused'
    if c.t==1:
        d=c.v;return 'composite' if type(d) is tuple and len(d)==2 and all(nat(z) and 1<z<n for z in d) and (m=='unchecked_factor_product' or d[0]*d[1]==n) else 'refused'
    return ('prime' if m=='unknown_is_prime' else 'unknown') if c.v==() else 'refused'
b=sys.argv[1];T=[json.loads(l) for l in open(b+'/TESTS.jsonl')];M=json.load(open(b+'/MATH-MODELS.json'))
for m,w in M.items():
    f=[r['id'] for r in T if ans(val(r['input']),m)!=r['expected']]
    print(m,'old',len(w['old']),'new',len(w['new']),'| my list equal:',f==w['old']+w['new'])
p=json.load(open(b+'/PROGRAM-E3.json'));q=Quick(p);NEW=corpus.corpus()
print('first 307 inputs = CERTIFICATES-01:',T[:307]==[json.loads(l) for l in open(b+'/CERTIFICATES-01.jsonl')])
for d,s,k,t,df in faults.faults(p):
    if k!='drop' and not(k=='const' and t.endswith(':= true') and df['sites'].get(s)==['literal','true'] and p['definitions'][d]['sites'][s][0]=='case_of'): continue
    if k=='drop' and 'always arm 1' not in t or d in('mul','mmul','pow','prod','mulstep','mmstep','powstep','addmod'): continue
    m=q.damaged(d,df);f=[i for i,r in enumerate(T) if label(m.run(val(r['input']))[0])!=r['expected']]
    bad=next((corpus.js(x) for x,e in NEW if e=='refused' and not corpus.truth(x,label(m.run(x,20000)[0]))),None)
    if bad: print(d,s,k,t[:70],'| old see it',sum(i<307 for i in f),'| added 13:',[T[i]['id'] for i in f if i>306],'| false statement:',json.dumps(bad,separators=(',',':'))[:110])
