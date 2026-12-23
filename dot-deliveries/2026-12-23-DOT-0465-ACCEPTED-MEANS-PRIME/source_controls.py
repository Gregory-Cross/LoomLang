"""Run bound 0435 source's funded value model (not actual Loom evaluator)."""
import pathlib, sys
q=pathlib.Path(__file__).resolve().parent.parent
src=q/'inputs/dot-deliveries/2026-12-23-DOT-0435-CERTIFICATES-WITH-SEVEN-OPERATIONS'
sys.path.insert(0,str(src))
import checker as S
import controls as C

def run(kind, data, want, plant=False):
    p=S.Program('a4-pair')
    getattr(p,kind)()
    if plant:
        if kind=='prime':
            name='prime_step'
            old=S.Lt(S.V('n'),p.m(S.V('q'),S.V('q')))
            new=S.Lt(p.m(S.V('q'),S.V('q')),S.V('n'))
        else:
            name='entrypoint'; a=S.V('a')
            lhs=p.m(S.G(a,S.L(1)),S.G(a,S.L(2))); rhs=S.G(a,S.L(0))
            old=S.Eq(lhs,rhs); new=S.If(lhs,rhs,(0,2),S.L(1),S.L(0))
        params,body=p.defs[name]
        count=0
        def walk(t):
            nonlocal count
            if t==old:
                count+=1
                return new
            return tuple(walk(x) for x in t) if isinstance(t,tuple) else t
        p.defs[name]=(params,walk(body))
        assert count==1
    doc=p.document(data,'DOT0465')
    z=S.Model(doc,cap=100000,secs=5).run()
    assert z['status']=='RETURN' and z['result']==int(want),(data,z)
    print(kind,plant,data,z['result'],z['events'],z['W'],z['C'],z['compact_sha256'])
for n,rows,want in C.tests:
    run('prime',[rows,n],want)
run('prime',[[(15,7,14)],15],False)
run('prime',[[(15,7,14)],15],True,True)
run('factor',[4,2,2,[],[]],True)
run('factor',[21,3,7,[(3,1,2)],[(3,1,2),(7,2,3)]],True)
run('factor',[22,3,7,[(3,1,2)],[(3,1,2),(7,2,3)]],False)
run('factor',[21,3,7,[(3,1,1)],[(3,1,2),(7,2,3)]],False)
run('factor',[5,2,2,[],[]],False)
run('factor',[5,2,2,[],[]],True,True)
