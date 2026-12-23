"""Bound 0435 AST builder, with named answer formation and tail Pratt loops."""
import pathlib, sys, inspect, textwrap
Q=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(Q/'inputs/dot-deliveries/2026-12-23-DOT-0435-CERTIFICATES-WITH-SEVEN-OPERATIONS'))
import checker as S
from pratt import REASON
V,L,C,P,G,T,Len,Let,Eq,Lt,Le,Add,Sub = S.V,S.L,S.C,S.P,S.G,S.T,S.Len,S.Let,S.Eq,S.Lt,S.Le,S.Add,S.Sub
F=lambda name,payload:('caseform',name,payload)
# Exact audited extension of the source AST encoder. Only add case node serialization.
s=textwrap.dedent(inspect.getsource(S.Program.document))
old="elif typ=='tuple':z=['tuple',[gen(a,e)for a in t[1]]]"
new=old+"\n   elif typ=='caseform':z=['case',t[1],0,gen(t[2],e)]"
# Indent from actual source after dedent (assert exact once).
assert s.count(old)==1
s=s.replace(old,new)
ns=dict(S.__dict__); exec(compile(s,'bound-0435/document-extension','exec'),ns)
class Program(S.Program):
    def document(self,data,key,W=10**15,C=10**12):
        d=ns['document'](self,data,key,W,C)
        choices=sorted({x[1] for v in d['program']['definitions'].values()
                        for x in v['sites'].values() if x[0]=='case'})
        d['declarations']=[[name,1] for name in choices]
        d['batch']='DOT0466'
        return d
class Model(S.Model):
    def eval(self,name,i,e):
        s=self.doc['program']['definitions'][name]['sites'][i]
        if s[0]=='case':
            x=self.eval(name,s[3],e)
            self.pay('case.form',S.h(x)+2,2,forms=1)
            return ('named',s[1],s[2],x)
        return super().eval(name,i,e)

def make():
    p=Program('a4-pair');m=p.m;rem=p.rem
    a,e,n,z,rows,i,j,refs,last,prod,r,ref,q,k,target,prev=map(V,'a e n z rows i j refs last prod r ref q k target prev'.split())
    p.d('pow_tail','a e n z',Eq(e,L(0),z,
        Let('next_z',Eq(p.bitand(e,L(1)),L(0),z,rem(m(z,a),n)),
            C('pow_tail',rem(m(a,a),n),p.shr(e,L(1)),n,V('next_z')))))
    p.d('prime_at','rows ref',Eq(ref,L(0),L(2),G(G(rows,Sub(ref,L(1))),L(0))))
    # Factor branch result code; every recursive call is final.
    tail=C('factors',rows,i,n,a,refs,Add(j,L(1)),ref,V('newprod'))
    order=Let('div',p.dv(Sub(n,L(1)),q),
            Eq(G(V('div'),L(1)),L(0),
              Eq(C('pow_tail',a,G(V('div'),L(0)),n,L(1)),L(1),L(6),tail),L(3)))
    nextstep=Eq(j,L(0),order,Eq(ref,last,tail,order))
    p.d('factors','rows i n a refs j last prod',
        Eq(j,Len(refs),Eq(prod,Sub(n,L(1)),L(0),L(3)),
          Let('ref',G(refs,j),
            Lt(i,ref,L(2),Lt(ref,last,L(2),
              Let('q',C('prime_at',rows,ref),
                Let('newprod',m(prod,q),
                  Lt(Sub(n,L(1)),V('newprod'),L(3),nextstep))))))))
    p.d('row','rows i n a refs prev',
        Lt(prev,n,Lt(L(1),a,Lt(a,n,
            Eq(C('pow_tail',a,Sub(n,L(1)),n,L(1)),L(1),
              C('factors',rows,i,n,a,refs,L(0),L(0),L(1)),L(5)),L(4)),L(4)),L(2)))
    # (reason, offending row n). At a shape failure use previous certified n.
    p.d('walk','rows i prev target',
        Eq(i,Len(rows),Eq(prev,target,T(L(0),target),T(L(1),prev)),
          Let('r',G(rows,i),
            Eq(Len(r),L(3),
              Let('n',G(r,L(0)),
                Let('code',C('row',rows,i,n,G(r,L(1)),G(r,L(2)),prev),
                  Eq(V('code'),L(0),C('walk',rows,Add(i,L(1)),n,target),T(V('code'),n)))),
              T(L(7),prev)))))
    a=V('input');v=V('result')
    # Every named failure payload carries (requested target, row).
    body=F(REASON[7],T(target,G(v,L(1))))
    for code in reversed(range(1,7)):
        body=Eq(G(v,L(0)),L(code),F(REASON[code],T(target,G(v,L(1)))),body)
    body=Eq(G(v,L(0)),L(0),F('prime',target),body)
    p.d('entrypoint','input',Let('target',G(a,L(0)),Let('result',C('walk',G(a,L(1)),L(0),L(2),target),body)))
    return p

def model_case(p,target,rows,cap=100000,secs=10):
    d=p.document([target,rows],f'prime-{target}')
    r=Model(d,cap=cap,secs=secs).run()
    return d,r
