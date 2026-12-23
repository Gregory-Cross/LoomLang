"""Self-identifying answer wrappers and checked split joining."""
import pathlib,sys
import programs as A
from programs import V,L,C,P,G,T,Len,Let,Eq,Lt,Le,Add,Sub,F,Program,Model
Q=A.Q
S=A.S
def named_other(kind,N=0):
    if kind=='factor':
        p=A.make()
        a=V('a');n,x,y,rx,ry=map(V,'n x y rx ry'.split())
        payload=T(n,x,y)
        yes=F('factorization',payload)
        # Full prime proofs checked by reused tail walk.
        test=Let('rx',C('walk',G(a,L(3)),L(0),L(2),x),
             Eq(G(rx,L(0)),L(0),
                 Let('ry',C('walk',G(a,L(4)),L(0),L(2),y),
                     Eq(G(ry,L(0)),L(0),yes,F('no_second_prime_proof',T(n,x,y,ry)))),
                 F('no_first_prime_proof',T(n,x,y,rx))))
        body=Let('n',G(a,L(0)),Let('x',G(a,L(1)),Let('y',G(a,L(2)),
             Eq(p.m(x,y),n,test,F('no_factor_product',payload)))))
        p.d('entrypoint','a',body)
        return p
    p=Program('a4-pair');a=V('a')
    if kind=='matrix':
        if not 0<N*255*255<2**22:raise ValueError('base 2^22 carries: N must be 1..64')
        p.matrix(N);payload=T(L(N),G(a,L(0)),G(a,L(1)),G(a,L(2)))
        yes,no='matrix_product','no_matrix_product'
    elif kind=='poly':
        p.poly();payload=T(G(a,L(0)),G(a,L(1)),G(a,L(2)));yes,no='polynomial_product','no_polynomial_product'
    elif kind=='graph':
        p.graph(N);payload=T(L(N),G(a,L(0)),G(a,L(1)),G(a,L(2)),G(a,L(3)));yes,no='proper_three_coloring','no_coloring_certificate'
    else:raise ValueError(kind)
    p.defs['original']=p.defs.pop('entrypoint')
    p.d('entrypoint','a',Eq(C('original',a),L(1),F(yes,payload),F(no,payload)))
    return p

def named_constant(kind):
    # Read and import only bound 0444 candidate; its dependency is the same bound 0435 checker.
    d=Q/'inputs/dot-deliveries/2026-12-23-DOT-0444-A-HUNDRED-DIGITS-WITH-A-PROOF'
    import types
    src=(d/'candidate.py').read_text()
    old_line="sys.path.insert(0,str(next((PARENT/'inputs/dot-deliveries').glob('*0435*'))))"
    assert src.count(old_line)==1
    candidate=types.ModuleType('candidate');candidate.__file__=str(d/'candidate.py')
    exec(compile(src.replace(old_line,'# bound 0435 already imported explicitly'),str(d/'candidate.py'),'exec'),candidate.__dict__)
    old=candidate.make(kind)
    p=Program('a4-pair');p.defs=dict(old.defs);p.defs['original']=p.defs.pop('entrypoint')
    a,s,m,r=map(V,'a s m r'.split())
    name=kind.removeprefix('check_')
    payload=T(m,G(r,L(3)),s,G(r,L(1)),G(r,L(2)))
    body=Let('r',C('original',a),
       Eq(G(r,L(0)),L(1),F('floor_'+name,payload),
          Eq(G(r,L(0)),L(2),F('no_invalid_bracket_'+name,T(m,s,G(a,L(2)),G(a,L(3)))),
             F('no_digit_agreement_'+name,T(m,s,G(r,L(1)),G(r,L(2)))))))
    # Scale/decimal multiplier are checked before any old computation or division.
    p.d('entrypoint','a',Let('s',G(a,L(0)),Let('m',G(a,L(1)),
               Eq(s,L(0),F('no_zero_scale_'+name,T(s,m)),
                  Eq(m,L(0),F('no_zero_multiplier_'+name,T(s,m)),body)))))
    return p

def split_join(N=4):
    assert N>0 and N%2==0
    p=Program('a4-pair')
    duties=tuple([(0,i,0) for i in range(N)]+[(1,i,j) for i in range(N) for j in range(i+1,N)])
    M=len(duties)
    a,b,i,j,t,parts,k,u,z,jobs,idx,part,row,col=map(V,'a b i j t parts k u z jobs idx part row col'.split())
    # Fixed n×n equality, including row and outer length; no generic tuple-equality assumption.
    p.d('same_row','a b j',Eq(j,L(N),L(1),
        Eq(G(a,j),G(b,j),C('same_row',a,b,Add(j,L(1))),L(0))))
    p.d('same_rows','a b i',Eq(i,L(N),L(1),
        Eq(Len(G(a,i)),L(N),Eq(Len(G(b,i)),L(N),
            Eq(C('same_row',G(a,i),G(b,i),L(0)),L(1),C('same_rows',a,b,Add(i,L(1))),L(0)),L(0)),L(0))))
    p.d('same','a b',Eq(Len(a),L(N),Eq(Len(b),L(N),C('same_rows',a,b,L(0)),L(0)),L(0)))
    p.d('bits','a j',Eq(j,L(N),L(1),Lt(G(a,j),L(2),C('bits',a,Add(j,L(1))),L(0))))
    p.d('distance','a b j z',Eq(j,L(N),Eq(z,L(N//2)),
       Let('next',Eq(G(a,j),G(b,j),z,Add(z,L(1))),
           C('distance',a,b,Add(j,L(1)),V('next')))))
    p.d('duty','a idx',Let('t',G(L(duties),idx),Let('row',G(a,G(t,L(1))),
        Eq(G(t,L(0)),L(0),C('bits',row,L(0)),
            C('distance',row,G(a,G(t,L(2))),L(0),L(0)))) ))
    # Need exact disjoint ordered coverage of fixed job IDs. Failure sentinel M+1.
    p.d('part_jobs','a jobs k idx',Eq(k,Len(jobs),idx,
       Lt(idx,L(M),Eq(G(jobs,k),idx,
           Eq(C('duty',a,idx),L(1),C('part_jobs',a,jobs,Add(k,L(1)),Add(idx,L(1))),L(M+1)),
           L(M+1)),L(M+1))))
    # status code 0=success;1=missing/gap/duty;2=object mismatch.
    p.d('join','a parts k idx',
       Eq(k,Len(parts),Eq(idx,L(M),L(0),L(1)),
           Let('part',G(parts,k),
             Eq(Len(part),L(2),
               Eq(C('same',a,G(part,L(0))),L(1),
                  Let('jobs',G(part,L(1)),Lt(L(0),Len(jobs),
                     Let('next',C('part_jobs',a,jobs,L(0),idx),
                        Lt(L(M),V('next'),L(1),C('join',a,parts,Add(k,L(1)),V('next')))),L(1))),
                  L(2)),L(1)))))
    tag=V('tag')
    p.d('entrypoint','u',Let('a',G(u,L(0)),Let('parts',G(u,L(1)),
      Let('tag',C('join',a,parts,L(0),L(0)),
          Eq(tag,L(0),F('hadamard',T(L(N),a)),
             Eq(tag,L(2),F('no_split_object_mismatch',T(L(N),a)),
                F('no_split_coverage_or_duty',T(L(N),a))))))))
    return p

if __name__=='__main__':
    import pratt as H, json,copy,math
    d=Q/'delivery'
    starts=Q/'starts'
    def run(name,p,data,want):
        doc=p.document(data,name)
        r=Model(doc,cap=2000000,secs=30).run()
        assert r['status']=='RETURN' and r['result'][1]==want,(name,r)
        (starts/(name+'.json')).write_bytes(S.enc(doc))
        print(json.dumps(dict(name=name,result=r['result'],W=r['W'],C=r['C'],E=r['events'],compact_sha256=r['compact_sha256']),separators=(',',':')),flush=True)
    # Matrix2 exact product and target mutation; generator guards unsafe packing.
    a=[[1,2],[3,4]];b=[[2,1],[0,3]];c=[[2,7],[6,15]];bp=[sum(x<<(22*i) for i,x in enumerate(row)) for row in b]
    x=[a,b,c,bp];run('matrix-good',named_other('matrix',2),x,'matrix_product')
    y=copy.deepcopy(x);y[2][0][0]+=1;run('matrix-bad',named_other('matrix',2),y,'no_matrix_product')
    try:named_other('matrix',65)
    except ValueError as e:print(json.dumps({'name':'matrix65-generator','refused':str(e)}))
    else:raise AssertionError('carry guard')
    u=[i%3 for i in range(32)];v=[i%5 for i in range(32)]
    w=[sum(u[i]*v[k-i] for i in range(32) if 0<=k-i<32) for k in range(63)]
    run('poly-good',named_other('poly'),[u,v,w],'polynomial_product')
    y=w.copy();y[0]+=1;run('poly-bad',named_other('poly'),[u,v,y],'no_polynomial_product')
    N=4;cs=[9,2,4];adj=[((1<<N)-1)^cs[i%3] for i in range(N)]
    # i=3 belongs color0, consistent with cs
    run('color-good',named_other('graph',N),[adj,*cs],'proper_three_coloring')
    run('color-bad',named_other('graph',N),[adj,cs[0]^1,*cs[1:]],'no_coloring_certificate')
    run('factor-good',named_other('factor'),[35,5,7,H.make(5),H.make(7)],'factorization')
    run('factor-bad',named_other('factor'),[36,5,7,H.make(5),H.make(7)],'no_factor_product')
    for kind in ('sqrt2','phi','pi','log2','e'):
        p=named_constant(kind)
        run(kind+'-floor',p,[2**40,1000], 'floor_'+kind)
        run(kind+'-scale0',p,[0,1000], 'no_zero_scale_'+kind)
    for kind,rad in [('check_sqrt2',2),('check_phi',5)]:
        p=named_constant(kind);s=2**40;z=math.isqrt(rad*s*s)
        run(kind+'-good',p,[s,1000,z,z+1],'floor_'+kind.removeprefix('check_'))
        run(kind+'-scale0',p,[0,1000,0,1],'no_zero_scale_'+kind.removeprefix('check_'))
        run(kind+'-bad',p,[s,1000,0,1],'no_invalid_bracket_'+kind.removeprefix('check_'))
    m=[[0,0,0,0],[0,1,0,1],[0,0,1,1],[0,1,1,0]]
    other=copy.deepcopy(m);other[0]=[1-x for x in other[0]] # another valid Hadamard
    p=split_join(4);z=list(range(10))
    run('join-good',p,[m,[(m,z[:4]),(m,z[4:7]),(m,z[7:])]],'hadamard')
    run('join-mixed-valid-objects',p,[m,[(m,z[:4]),(other,z[4:])]],'no_split_object_mismatch')
    run('join-dropped-duty',p,[m,[(m,z[:4]),(m,z[5:])]],'no_split_coverage_or_duty')
    run('join-duplicate-duty',p,[m,[(m,z[:4]),(m,z[3:])]],'no_split_coverage_or_duty')
    bad=copy.deepcopy(m);bad[0][0]=1
    run('join-false-whole',p,[bad,[(bad,z[:4]),(bad,z[4:])]],'no_split_coverage_or_duty')
