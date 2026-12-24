"""Freeze complete typed corpus and mutation witnesses before panel execution."""
import copy,json,math
from pathlib import Path
import make_program as MP
from make_program import *
from produce import cert,input_of,probable_prime,raw,make_start
def prime_small(n):return n>=2 and all(n%q for q in range(2,math.isqrt(n)+1))
def change(d,find,repl):
    count=0
    def go(x):
        nonlocal count
        if x==find:
            count+=1;return repl
        return tuple(go(y) for y in x) if type(x) is tuple else x
    old=MP.defs[d]; MP.defs[d]=(old[0],go(old[1]))
    try:
        assert count==1,(d,find,count)
        return MP.build()
    finally:MP.defs[d]=old
def bad(n):
    p=cert(n);return p
def alter(data,f):
    x=copy.deepcopy(data);f(x);return x
def root(data):return data[1][-1]
def cases():
    # prioritize every prime below 2000; composite reference certs then negatives and mutations.
    for n in range(2,2000):
        if prime_small(n):yield f'prime-{n}',cert(n),'prime','prime',None
    for n in range(4,2000):
        if not prime_small(n):yield f'composite-{n}',cert(n,True),'not-shown','composite',None
    for n in (561,1105,1729,2465,2821,6601,8911):
        yield f'carmichael-{n}',cert(n,True),'not-shown','carmichael',None
    # 12 distinct malformed-certificate categories x five positive roots
    for n in (7,11,13,19,31):
        c=cert(n)
        for label,op in [
          ('wrong-root',lambda d:d.__setitem__(0,d[0]+1)),
          ('input-extra',lambda d:d.append(9)),
          ('node-extra',lambda d:root(d).append(9)),
          ('row-extra',lambda d:root(d)[2][0].append(9)),
          ('g-zero',lambda d:root(d).__setitem__(1,0)),
          ('g-one',lambda d:root(d).__setitem__(1,1)),
          ('g-too-large',lambda d:root(d).__setitem__(1,d[0]+root(d)[1])),
          ('multiplicity-zero',lambda d:root(d)[2][0].__setitem__(1,0)),
          ('multiplicity-too-many',lambda d:root(d)[2][0].__setitem__(1,root(d)[2][0][1]+1)),
          ('forward-index',lambda d:root(d)[2][0].__setitem__(0,len(d[1])-1)),
          ('delete-factor',lambda d:root(d)[2].pop()),
          ('leaf-bad',lambda d:d[1][0].__setitem__(1,2))]:
            yield f'wrong-{label}-{n}',alter(c,op),'not-shown','wrong',None
    # Type/shape edges, empty nodes and n=0,1.
    for i,c in enumerate(([0,[]],[1,[]],[2,[[2,1,[]]]],[2,[[2,1,[[]]]]],[2,2],[7,[[7,3,2]]],[7,[[7,[],[]]]],[[],[]],[7,[[2,1,[]],[7,3,[[[],1]]]]])):
        yield f'edge-{i}',c,('prime' if i==2 else 'not-shown'),'edge',None
    # Separate large cases; complete recursion only.
    for b in (31,61,89,127):
        try:c=cert(2**b-1)
        except ValueError as exc:
            yield f'large-unbuilt-{b}',None,str(exc),'unbuilt',None;continue
        yield f'large-{b}',c,'prime','large',None
def mutants():
    c=cert(7); d=cert(3);d[0]=4;d[1].append([4,3,[[1,1]]])
    future=[13,[[7,3,[[1,1],[2,1]]],[2,1,[]],[3,2,[[1,1]]],[13,2,[[1,2],[2,1]]]]]
    # label, targeted definition and expression, replacement, witness, frozen mutated result
    items=[
      ('root-not-bound','verify',EQ(L('n'),G(('get',L('p'),sub(L('m'))),0)),T,alter(c,lambda x:x.__setitem__(0,9)),'prime'),
      ('top-arity','verify',EQ(LEN(L('x')),TWO),T,c+[0],'prime'),
      ('generator-range','node',LT(L('g'),L('n')),T,alter(c,lambda x:root(x).__setitem__(1,10)),'prime'),
      ('full-order','node',EQ(F('pow',L('g'),sub(L('n')),L('n'),O),O),T,d,'prime'),
      ('partial-order','rows',NOT(EQ(F('pow',L('g'),G(L('d'),0),L('n'),O),O)),T,alter(cert(9,True),lambda x:root(x).__setitem__(1,1)),'prime'),
      ('residual','rows',EQ(L('r'),O),T,[9,[[9,8,[]]]],'prime'),
      ('row-order','rows',LT(L('prev'),L('q')),T,alter(c,lambda x:root(x)[2].reverse()),'prime'),
      ('prior-index','rows',LT(L('ix'),L('i')),T,future,'prime'),
      ('base-g','node',EQ(L('g'),O),T,[2,[[2,0,[]]]],'prime'),
      ('base-rows','node',EQ(LEN(L('fs')),Z),T,[2,[[2,1,[[0,1]]]]],'prime'),
      ('node-arity','node',EQ(LEN(L('v')),C('3')),T,alter(c,lambda x:root(x).append(0)),'prime'),
      ('row-arity','rows',EQ(LEN(L('f')),TWO),T,alter(c,lambda x:root(x)[2][0].append(0)),'prime'),
      ('node-check','nodes',F('node',L('p'),L('i'),('get',L('p'),L('i'))),T,[9,[[9,1,[]]]],'prime'),
      ('pow-accumulator','pow',mod(mul(L('a'),L('g')),L('n')),L('a'),c,'not-shown'),
      ('wrong-base','node',EQ(L('n'),TWO),EQ(L('n'),add(TWO,TWO)),[4,[[4,1,[]]]],'prime'),
    ]
    for name,df,old,new,data,pred in items:
        yield 'mutant-'+name,data,pred,'mutant',change(df,old,new)
if __name__=='__main__':
    out=Path(__file__).parents[2]
    with (out/'CORPUS.jsonl').open('w') as f:
        for key,data,expected,kind,program in (*cases(),*mutants()):
            # Mutation programs generated deterministically; record program digest, not 15 duplicate trees.
            import hashlib
            pd=hashlib.sha256(raw(program or MP.build())).hexdigest()
            f.write(json.dumps(dict(key=key,data=data,expected=expected,kind=kind,program_sha256=pd),separators=(',',':'))+'\n')
