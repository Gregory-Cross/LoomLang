import json
from pathlib import Path
p=Path(__file__).parent
x=json.loads(Path('q0519/page-after/sum-4.json').read_text())
x['start']='count-even'
x['pool'].update(four=4,seven=7,v7=['tuple',['zero','one','two','four','seven']])
def definition(parameters,expr):
    nodes={}
    def visit(expr):
        key='s'+str(len(nodes)+1)
        nodes[key]=None
        kind,*rest=expr
        if kind in ('literal','local'): result=[kind,*rest]
        elif kind in ('call','prim'): result=[kind,rest[0],[visit(e) for e in rest[1]]]
        elif kind=='case_of':result=[kind,visit(rest[0]),rest[1],[[tag,visit(child)] for tag,child in rest[2]],visit(rest[3])]
        elif kind=='get': result=[kind,*map(visit,rest)]
        else:raise ValueError(kind)
        nodes[key]=result
        return key
    root=visit(expr)
    return dict(parameters=parameters,root=root,sites=nodes)
def lit(k):return ['literal',k]
def loc(k):return ['local',k]
def prim(k,*children):return ['prim',k,children]
def call(k,*children):return ['call',k,children]
def compare(a,b):return prim('compare',a,b)
def case(q,tag,yes,no):return ['case_of',q,'order',[[tag,yes]],no]
i,s,t,n=map(loc,['walk.i','walk.s','walk.t','walk.n'])
a=loc('even.a')
x['program']['definitions']['walk']=definition(['i','s','t','n'],case(compare(i,n),1,s,call('walk',prim('add',i,lit('one')),prim('add',s,call('even',['get',t,i])),t,n)))
x['program']['definitions']['even']=definition(['a'],case(compare(a,lit('two')),0,case(compare(a,lit('zero')),1,lit('one'),lit('zero')),call('even',prim('sub',a,lit('two')))))
(p/'attempt-1.json').write_text(json.dumps(x,indent=2)+'\n')
