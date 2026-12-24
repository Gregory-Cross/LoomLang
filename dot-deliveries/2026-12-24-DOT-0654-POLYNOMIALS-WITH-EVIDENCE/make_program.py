"""E4 edition candidate from bound shelf checker, direct natural operations and complete linear-factor rival."""
import pathlib,json,sys,copy,hashlib
q=pathlib.Path(sys.argv[1]);base=q/'inputs/examples/12-irreducible-polynomial/program.json'; old=json.loads(base.read_text())
t=copy.deepcopy(old)
# Pure constructor DSL; every recursive expression instance gets its own written occurrence.
def L(name):return ('local',name)
def K(name):return ('literal',name)
def C(name,*args):return ('call',name,args)
def P(op,a,b):return ('prim',op,a,b)
def G(a,i):return ('get',a,i)
def N(a):return ('length',a)
def Case(name,i,a):return ('case',name,i,a)
def O(test,a,b,c):return ('case_of',test,'order',[(0,a),(1,b),(2,c)])
def Let(name,a,b):return ('let',name,a,b)
z=K('zero');one=K('one');two=K('two');three=K('three');four=K('four')
def mkdef(name,params,e):
 sites={}; counter=0
 def emit(e,env):
  nonlocal counter
  o='n'+str(counter);counter+=1;t=e[0]
  if t=='local':node=['local',env[e[1]]]
  elif t=='literal':node=list(e)
  elif t=='call':node=['call',e[1],[emit(a,env) for a in e[2]]]
  elif t=='prim':node=['prim',e[1],[emit(e[2],env),emit(e[3],env)]]
  elif t=='get':node=['get',emit(e[1],env),emit(e[2],env)]
  elif t=='length':node=['length',emit(e[1],env)]
  elif t=='case':node=['case',e[1],e[2],emit(e[3],env)]
  elif t=='case_of':node=['case_of',emit(e[1],env),e[2],[[i,emit(a,env)] for i,a in e[3]],None]
  elif t=='let':node=['let',emit(e[2],env),emit(e[3],{**env,e[1]:name+'.'+o})]
  else:raise ValueError(e)
  sites[o]=node;return o
 root=emit(e,{p:name+'.'+p for p in params})
 return {'parameters':params,'root':root,'sites':sites}
defs=t['program']['definitions']
# Same typed natural arithmetic. q_rem is used only with positive modulus in the
# supported proof routes; native divmod's zero case is not used as a proof.
defs['nmul']=mkdef('nmul',['a','b'],P('mul',L('a'),L('b')))
defs['q_rem']=mkdef('q_rem',['n','d'],G(P('divmod',L('n'),L('d')),one))
defs['f_mmul']=mkdef('f_mmul',['a','b','p'],C('q_rem',P('mul',L('a'),L('b')),L('p')))
# Rival uses signed operations from the unchanged shelf, natural arithmetic from same E4 program.
r=copy.deepcopy(t);rd=r['program']['definitions']
# Empty coefficient chain = zero. max absolute coefficient (including leading 1).
rd['rmax']=mkdef('rmax',['f'],O(P('compare',N(L('f')),z),
 z,z,Let('a',C('size',G(L('f'),z)),Let('b',C('rmax',G(L('f'),one)),O(P('compare',L('a'),L('b')),L('b'),L('a'),L('a'))))))
rd['rEval']=mkdef('rEval',['f','x'],O(P('compare',N(L('f')),z),
 Case('zrow',0,z),Case('zrow',0,z),C('add',G(L('f'),z),C('mul',L('x'),C('rEval',G(L('f'),one),L('x'))))))
# For i=0..2R evaluate at x=i-R. If zero found, return 0; else after last return 1.
again=C('rRoots',L('f'),L('R'),P('add',L('i'),one))
rd['rRoots']=mkdef('rRoots',['f','R','i'],
 O(P('compare',L('i'),P('add',L('R'),L('R'))),
 Let('y',C('rEval',L('f'),C('mixed',L('i'),P('sub',L('R'),one))),O(C('cmp',L('y'),Case('zrow',0,z)),again,z,again)),
 Let('y',C('rEval',L('f'),C('mixed',L('i'),P('sub',L('R'),one))),O(C('cmp',L('y'),Case('zrow',0,z)),again,z,again)),
 one))
# Only degree2/3 (length3/4) and valid monic supported. Return 2 if unsupported.
run=C('rRoots',L('f'),P('add',C('rmax',L('f')),one),z)
rd['rival_main']=mkdef('rival_main',['f'],O(P('compare',C('f_monic',L('f')),one),
 two,O(P('compare',C('f_len',L('f')),three),two,run,O(P('compare',C('f_len',L('f')),four),two,run,two)),two))
r['program']['entry']='rival_main'
out=q/'author'
for name,p in [('CHECKER.json',t),('RIVAL.json',r)]:
 (out/name).write_text(json.dumps(p,separators=(',',':'),ensure_ascii=False)+'\n')
print('old',len(old['program']['definitions']),'new',len(defs),'rival',len(rd))
print('changed old defns',[n for n in defs if defs[n]!=old['program']['definitions'][n]])
