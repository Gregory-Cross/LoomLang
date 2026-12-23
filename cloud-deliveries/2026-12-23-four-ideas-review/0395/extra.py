"""Three small checks: the closed price formula of power (PROOFS.md), the two checkers rebuilt
on the signed library (CHECKER-COMPARISONS.json, matrix-extra.jsonl), smallest offset loss."""
import sys
from harness import *
L=lib('LIBRARY.json');M=lib('OFFSET-LIBRARY.json')
B=lambda x:max(1,x.bit_length()); P=lambda a,b:B(2*(a+b+2))
K=lambda x,y:B(x)+B(y)+4+4*P(B(x),B(y))+(2*B(x) if B(x)==B(y) else 0)
Su=lambda x,y:2*B(x)+B(y)+4*P(B(x),B(y))+2*(max(B(x),B(y))+1)
def U(n,a,c,extra=7): return 2+K(n,0)+(1 if n==0 else extra+Su(n,1)+run(L,'mul',(Z(c),Z(a)))[1]-12+U(n-1,a,c*a,extra))
t=Tally();bad=0
for a in(-3,2,-1,0,2**33):
    for n in(0,1,2,3,6,9):
        # guards of power: measured as power(a,n) - U; must depend on (a, width of n) only
        base=run(L,'power',(Z(a),n))[1]-U(n,a,1); same=run(L,'fromnat',(1,))[1]
        g=sum(x for x in(run(L,'power',(Z(a),0))[1]-U(0,a,1),)); dn=K(n,0)-K(0,0)
        t.see((a,n),base,g+dn); bad+=run(L,'power',(Z(a),n))[1]-U(n,a,1,6)!=g+dn
t.show('PROOFS.md recursion of power'); print('PLANT six reads instead of seven ->','CAUGHT' if bad else 'MISSED')
def conv(v):
    if isinstance(v,int): return v
    return case(v[1],v[2],conv(v[3])) if v[0]=='c' else tuple(map(conv,v[1:]))
def whole(L,v):
    x=json.loads(json.dumps(L)); d=x['program']['definitions']; e=x['program']['entry']; q=d[e]['parameters'][0]
    doc=document(L,e,(v,)); doc['program']['definitions'].update(d); doc['program']['entry']=e
    doc['pool']['whole']=None; r=doc['pool'][doc['admissions']['h']][1][0]; del doc['pool']['whole']; doc['admissions']['h']=r; doc['selection'][0]=e
    b=json.dumps(doc).encode(); p=subprocess.run([EXE['a4-pair'],'R/s','ordinary','program-stdin',str(len(b))],input=b,capture_output=True,preexec_fn=lim)
    if p.returncode: return p.stderr[:200],p.stdout[-200:]
    ls=p.stdout.splitlines(); return (str(json.loads(ls[-1])['projection']['result']),)+tuple(json.loads(ls[-2])['committed_pair'])
for c in json.load(open(D+'CHECKER-COMPARISONS.json')):
    f='MATRIX-SIGNED.json' if 'matrix' in c['key'] else 'PELL-SIGNED.json'; g=whole(lib(f),conv(c['args'])); w=c['candidate']
    print(c['key'],g,'same' if g==(w['answer'],w['W'],w['C']) else ('DIFFERENT',w['answer'],w['W'],w['C']))
for b in(2**20,2**21-1,2**21,2**21+1,2**22-1): print('-1 /',b,'primary',run(L,'div',(Z(-1),Z(b)))[1:],'offset',run(M,'div_offset',(Z(-1),Z(b)))[1:])
