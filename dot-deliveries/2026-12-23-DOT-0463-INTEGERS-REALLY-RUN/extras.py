import pathlib,json,itertools,sys,hashlib,time
from programs import *
from checker import *
from run import run,native,wire
Q=pathlib.Path(__file__).resolve().parent.parent
def reader_doc(plan,a,b,label):
 # Author-side wire adaptor: expands repeated written occurrences to trees.
 # No change to independent arithmetic or branches.
 p=Prog('rows');p.val(0);p.val(1);nodes={};ids=itertools.count()
 def rec(old,env):
  id='r'+str(next(ids));node=plan['sites'][old];kind=node[0]
  if kind=='local':
   local=node[1].split('.',1)[1]
   if '.b' in local:
    binder,branch=local.split('.b')
    local=env[binder]+'.b'+branch
   n=['local','difference.'+local]
  elif kind=='UNSPECIFIED_CATALOGUE_REF':n=['literal',p.val(plan['catalogue'][node[1]])]
  elif kind=='prim':n=['prim',node[1],[rec(x,env)for x in node[2]]]
  elif kind=='get':n=['get',rec(node[1],env),rec(node[2],env)]
  elif kind=='case_of':n=['case_of',rec(node[1],env),node[2],[[tag,rec(body,{**env,old:id})]for tag,body in node[3]],None]
  else:raise ValueError(node)
  nodes[id]=n;return id
 root=rec(plan['root'],{});p.defs['difference']={'parameters':['x'],'root':root,'sites':nodes}
 d=p.doc(tuple(p.number(x)for x in (a,b)),label);d['program']['entry']='difference';d['selection']=['difference',root,1];return d
def apps():
 # actual certificate checker: return a natural truth code 0 or 1 comparing claimed signed result by integer compare
 for correct in (True,False):
  p=lib('rows');v=V('p')
  def cell(i):return G(v,i)
  # determinant expansion six products, independent fixed 3x3 matrix
  import itertools
  term=[]
  for perm in itertools.permutations(range(3)):
   x=C('mul',C('mul',cell(perm[0]),cell(3+perm[1])),cell(6+perm[2]))
   if sum(perm[i]>perm[j] for i in range(3)for j in range(i+1,3))%2:x=C('neg',x)
   term.append(x)
  result=term[0]
  for x in term[1:]:result=C('add',result,x)
  p.d('entrypoint','p',eq(C('compare',result,cell(9)),L(1),L(1),L(0)))
  yield p.doc(tuple(p.number(x)for x in (-2,3,4,5,-1,2,7,8,-3,301 if correct else 300)),f'det-{correct}'),int(correct)
  p=lib('rows')
  # compare each gcd/factor witness field, require all independently generated factors.
  z=V('z');test=L(1)
  for i in range(3):
   test=eq(C('compare',G(z,i),cell(i+2)),L(1),test,L(0))
  p.d('entrypoint','p',Let('z',C('gcd',cell(0),cell(1)),test))
  yield p.doc(tuple(p.number(x)for x in (-84,30,6,-14 if correct else -13,5)),f'gcd-{correct}'),int(correct)
  p=lib('rows')
  result=cell(3)
  for i in (2,1,0):result=C('add',C('mul',result,cell(4)),cell(i))
  p.d('entrypoint','p',eq(C('compare',result,cell(5)),L(1),L(1),L(0)))
  yield p.doc(tuple(p.number(x)for x in (-3,2,-5,7,-4,-539 if correct else -538)),f'poly-{correct}'),int(correct)
def cases(kind):
 if kind=='apps': yield from apps()
 elif kind=='reader':
  plan=json.loads((Q/'reader/PLAN.json').read_text());pred=json.loads((Q/'reader/PREDICTIONS.json').read_text())
  for i,c in enumerate(pred):
   signed=lambda z:z['payload']if z['tag']==0 else -z['payload']-1
   yield reader_doc(plan,signed(c['left']),signed(c['right']),f'reader-{i}'),c['expected_natural']
 elif kind=='prices':
  for mode in ('rows','sign-size'):
   for a,b in ((0,0),(-1,1),(-17,6),(17,-6),(-18,-6),(2**64,-(2**63+1))):
    for op in OPS[:-1]:
     yield start(mode,a,b,op),expected(a,b,mode)[OPS.index(op)]
if __name__=='__main__':
 kind=sys.argv[1]
 for d,e in cases(kind):
  st,out=run(d,e)
  if kind=='apps' and st.get('ok'):st.update(native(d,out))
  print(json.dumps(dict(label=d['start'],expected=e,**st),ensure_ascii=False),flush=True)
  # store all extra starts individually as compact JSONL, not main 2289 repeated programs.
  with (Q/f'{kind}-starts.jsonl').open('a')as f:f.write(wire(d).decode()+'\n')
