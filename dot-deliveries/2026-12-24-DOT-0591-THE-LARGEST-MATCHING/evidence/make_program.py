from pathlib import Path
import json
q=Path(__file__).resolve().parent
# Tiny expression constructors; every occurrence allocated a fresh site (including shared Python values).
var=lambda n:('local',n)
lit=lambda n:('literal',str(n))
prim=lambda op,a,b:('prim',op,a,b)
call=lambda n,*xs:('call',n,*xs)
get=lambda x,i:('get',x,lit(i))
ln=lambda x:('length',x)
eq=lambda a,b:call('eq',a,b)
lt=lambda a,b:call('lt',a,b)
ands=lambda *xs: xs[0] if len(xs)==1 else prim('and',xs[0],ands(*xs[1:]))
ors=lambda *xs: xs[0] if len(xs)==1 else prim('or',xs[0],ors(*xs[1:]))
neq=lambda a,b:prim('xor',eq(a,b),lit(1))
nat=lambda a:eq(a,a)
sub=lambda n:prim('sub',n,lit(1))
case0=lambda n,base,step:('case_of',prim('compare',n,lit(0)),1,base,step)
guard=lambda a,yes:('case_of',prim('compare',a,lit(1)),1,yes,lit(0))
defs={}
def plain(name,args,expr):
 sites={}
 def emit(e):
  s='s'+str(len(sites));sites[s]=None
  op=e[0]
  if op=='local':out=['local',name+'.'+e[1]]
  elif op=='literal':out=['literal','n'+e[1]]
  elif op=='prim':out=['prim',e[1],[emit(e[2]),emit(e[3])]]
  elif op=='call':out=['call',e[1],[emit(x) for x in e[2:]]]
  elif op=='get':out=['get',emit(e[1]),emit(e[2])]
  elif op=='length':out=['length',emit(e[1])]
  elif op=='case_of':out=['case_of',emit(e[1]),'order',[[e[2],emit(e[3])]],emit(e[4])]
  else:raise ValueError(e)
  sites[s]=out;return s
 root=emit(expr);defs[name]={'parameters':args,'root':root,'sites':sites}
def flagRule(name,tag):
 defs[name]={'parameters':['x'],'rules':[{'patterns':[['con','order',tag,[]]],'body':'yes'},{'patterns':[['var','other']],'body':'no'}],
             'sites':{'yes':['literal','n1'],'no':['literal','n0']}}
x,L,R,g,m,ls,rs,n,e,b,a,f=map(var,['x','l','r','g','m','ls','rs','n','e','b','a','f'])
# Every direct array must be a tuple: length returns a natural exactly then. Exact top length and L/R naturals.
fields=[get(x,i) for i in range(6)]
shape=ands(eq(ln(x),lit(6)),nat(fields[0]),nat(fields[1]),*(nat(ln(y)) for y in fields[2:]))
plain('main',['x'],guard(shape,call('verify',*fields)))
plain('verify',['l','r','g','m','ls','rs'],ands(call('allEdges',g,ln(g),L,R),call('allEdges',m,ln(m),L,R),
    call('allRange',ls,ln(ls),L),call('allRange',rs,ln(rs),R),
    call('matching',g,m,ln(m)),call('covered',g,ln(g),ls,rs),eq(ln(m),prim('add',ln(ls),ln(rs)))))
flagRule('eqResult',1);flagRule('ltResult',0)
plain('eq',['a','b'],call('eqResult',prim('compare',a,b)))
plain('lt',['a','b'],call('ltResult',prim('compare',a,b)))
plain('edgeOK',['e','l','r'],ands(eq(ln(e),lit(2)),lt(get(e,0),L),lt(get(e,1),R)))
def ix(x,n):return ('get',x,sub(n))
plain('allEdges',['x','n','l','r'],case0(n,lit(1),ands(call('edgeOK',ix(x,n),L,R),call('allEdges',x,sub(n),L,R))))
plain('allRange',['x','n','b'],case0(n,lit(1),ands(lt(ix(x,n),b),call('allRange',x,sub(n),b))))
plain('edgeEq',['e','f'],ands(eq(get(e,0),get(f,0)),eq(get(e,1),get(f,1))))
plain('edgeSeparate',['e','f'],ands(neq(get(e,0),get(f,0)),neq(get(e,1),get(f,1))))
plain('hasEdge',['x','n','e'],case0(n,lit(0),ors(call('edgeEq',ix(x,n),e),call('hasEdge',x,sub(n),e))))
plain('separate',['x','n','e'],case0(n,lit(1),ands(call('edgeSeparate',ix(x,n),e),call('separate',x,sub(n),e))))
plain('matching',['g','m','n'],case0(n,lit(1),ands(call('hasEdge',g,ln(g),ix(m,n)),call('separate',m,sub(n),ix(m,n)),call('matching',g,m,sub(n)))))
plain('hasNat',['x','n','a'],case0(n,lit(0),ors(eq(ix(x,n),a),call('hasNat',x,sub(n),a))))
plain('covered',['g','n','ls','rs'],case0(n,lit(1),ands(ors(call('hasNat',ls,ln(ls),get(ix(g,n),0)),call('hasNat',rs,ln(rs),get(ix(g,n),1))),call('covered',g,sub(n),ls,rs))))
doc={'declarations':[],'builtin_pool':[],'pool':{f'n{i}':i for i in range(7)},'program':{'entry':'main','definitions':defs}}
(q/'delivery/shelf/program.json').write_text(json.dumps(doc,indent=2)+'\n')
print([(n,len(d['sites'])) for n,d in defs.items()])
