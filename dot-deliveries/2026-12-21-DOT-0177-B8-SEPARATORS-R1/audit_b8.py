#!/usr/bin/env python3
"""Algebraic, independent public projection and finite minimum audit."""
from pathlib import Path
import csv,itertools,json,sys,collections

src=Path(sys.argv[1])/'docs/spec/evaluator'; o=Path(sys.argv[2])
payload=json.loads((o/'FIXED.json').read_bytes())
programs={}; ad={}; naturals={}; source_keys=[]
for line in (src/'CASES-DIVMOD-COMPARE.md').read_text().splitlines():
 cs=[x.strip() for x in line.split('|')[1:-1]]
 if not cs:continue
 ident=cs[0]
 if ident[:1]=='v' and ident[1:].isdigit():
  naturals[ident]=int(cs[2]);assert max(1,int(cs[2]).bit_length())==int(cs[3])
 if ident[:1]=='A' and ident[1:].isdigit():ad[ident]=json.loads(cs[1][1:-1])
 if ident[:1]=='P' and ident[1:].isdigit():programs[ident]=(cs[5],json.loads(cs[6][1:-1]))
 if ident[:1]=='G' and ident[1:].isdigit():source_keys.append(ident)
assert source_keys==list(payload['cases'])==list(payload['starts'])
def width(n):return 1 if n==0 else n.bit_length()
none=('option',0,())
def val(x):
 if type(x) is int:return {'kind':'natural','value':str(x)}
 if x and type(x[0]) is str:return {'kind':'case','choice':x[0],'ordinal':x[1],'payload':val(x[2])}
 return {'kind':'tuple','fields':[val(y) for y in x]}
def parts(x):return width(x) if type(x) is int else 1

def predict(row,reverse=False,tuple_unique=False,tuple_cells=False):
 grant=row['grant']; g=row['program']; go=ad[row['map']]
 if 'h0' not in go:return {'preentry_report':{'subject':g,'alternatives':[{'kind':'admission','cause':'unresolved handle h0'}]}},None
 if 'W' not in grant:return {'preentry_report':{'subject':g,'alternatives':[{'kind':'configuration','cause':'missing grant W'}]}},None
 a=naturals[go['h0']]; w=grant['W']; c=grant['C']; picked=None; stop=None; schedule=row['schedule']
 root,nodes=programs[g]
 class Stop(Exception):pass
 def pay(site,gw,gc,at=None):
  nonlocal w,c,picked,stop
  if w<gw:stop=('allowance','work');raise Stop()
  if c<gc:stop=('allowance','construction');raise Stop()
  host_here=schedule and site==schedule['site']
  if host_here and schedule['stage']=='after_full_hold':stop=('physical',schedule['cause']);raise Stop()
  w-=gw;c-=gc
  if site=='n0':picked={'debit':[gw,gc],'available':[w,c]}
  if host_here and schedule['stage']=='after_commit':stop=('physical',schedule['cause']);raise Stop()
 def ev(site,r):
  kind,*tail=nodes[site]
  if kind=='literal':pay(site,1,0);return naturals[tail[0]]
  if kind=='local':pay(site,1,0);return r[tail[0]]
  if kind=='let':return ev(tail[1],dict(r,**{'d0.'+site:ev(tail[0],r)}))
  if kind=='case':
   ans=ev(tail[2],r);pay(site,parts(ans)+2,2);return (tail[0],tail[1],ans)
  if kind=='case_of':
   subject=ev(tail[0],r); assert subject[0]==tail[1]
   return next(ev(br[1],dict(r,**{f'd0.{site}.b{i}':subject[2]})) for i,br in enumerate(tail[2]) if br[0]==subject[1])
  if kind=='tuple':
   args=[ev(t,r) for t in tail[0]]
   priced=args
   if tuple_unique:priced=[arg for i,arg in enumerate(args) if all(nodes[tail[0][j]]!=nodes[tail[0][i]] for j in range(i))]
   sz=len(args)+1
   cell_count=(1+sum(all(nodes[tail[0][j]]!=nodes[tail[0][i]] for j in range(i)) for i in range(len(args)))) if tuple_cells else sz
   pay(site,sum(map(parts,priced))+sz,cell_count)
   return tuple(args)
  assert kind=='prim' and len(tail[1])==2
  if reverse: y=ev(tail[1][1],r); x=ev(tail[1][0],r)
  else: x=ev(tail[1][0],r); y=ev(tail[1][1],r)
  ax,by=parts(x),parts(y)
  if not(type(x) is int and type(y) is int):
   pay(site,ax+by+1,0);return none
  if tail[0]=='divmod' and y==0:
   pay(site,ax+by+4,3);return (0,x)
  p=(ax+by+2).bit_length()+1
  assert p==(2*(ax+by+2)).bit_length()
  if tail[0]=='compare':
   w_cmp=ax+by+4+4*p+((2*ax) if ax==by else 0)
   pay(site,w_cmp,2);return ('order',0 if x<y else (1 if x==y else 2),())
  assert tail[0]=='divmod' and y>0
  q=x//y;r=x-q*y
  R=(ax+4 if ax<by else ax+4)
  # R = a+4 for both arms: for a>=b, K+L = (a-b+1)+b.
  assert R==3+max(1,ax-by+1)+min(ax,by)
  c_exact=3+width(q)+width(r)
  paid=ax+by+3*R+8*p+((by+1)*(8*ax+1) if ax>=by else 0)
  pay(site,paid,c_exact);return (q,r)
 try:
  pay('entry',1,0); result={'return':val(ev(root,{'d0.p0':a}))}
 except Stop: result={'stop':{'kind':stop[0],'cause':stop[1]}}
 result.update({'actions':[],'later_readable_state':[]})
 return result,picked if picked is not None else {'debit':[0,0],'available':[w,c]}
def shape(run):
 return run.get('projection',{'preentry_report':run.get('report')})
for key,(base,linked) in payload['cases'].items():
 r=payload['starts'][key]
 want,p=predict(r)
 assert shape(base)==want,(key,shape(base),want)
 want2={**want,**({'purchased':p} if p is not None else {})}
 assert shape(linked)==want2,(key,shape(linked),want2)
 for a in linked['attempts']:
  assert a['phases'][0]=='Quote'
  assert a['after']==[x-y for x,y in zip(a['before'],a['debit'])]
  if 'Commit' in a['phases']:
   assert 'FullHold' in a['phases'] and a['phases'].index('FullHold')<a['phases'].index('Stage')<a['phases'].index('Commit')
  else:
   assert a['debit']==[0,0] and 'staged' not in a
  if a['row']=='funded' and 'SizePass' in a['phases']:assert a['phases'].index('WorkHold')<a['phases'].index('SizePass')<a['phases'].index('ConstructionCheck')
T=json.loads((o/'THRESHOLDS.json').read_bytes())
best=json.loads((o/'MINIMAL.json').read_bytes())
candidates={}
for key,row in payload['starts'].items():
 t=T['rows'][key]
 for g in ([row['grant']] if t.get('unchanged_incomplete') else [dict(W=w,C=c) for w,c in itertools.product(t['W'],t['C'])]):
  k=(row['program'],row['map'],str(row['schedule']),tuple(row['offers']),tuple(row['selection']),tuple(sorted(g.items())))
  candidates.setdefault(k,({**row,'grant':g},[]))[1].append(key)
assert len(candidates)==T['canonical_candidates']==best['candidate_count']==915
def rank(pair):
 row,ids=pair;w=row['grant'].get('W',10**18);c=row['grant'].get('C',10**18)
 return len(programs[row['program']][1]),(w+c if w<10**18 and c<10**18 else 10**18),w,row['program'],ids[0]
found=None; scanned=0;unique_holds=0
for row,keys in sorted(candidates.values(),key=rank):
 a,p=predict(row); b,q=predict(row,reverse=True); t,tp=predict(row,tuple_unique=True)
 # All exact variants of the tuple-price scenario should be equal in this family.
 assert (a,p)==(t,tp),(row,a,p,t,tp)
 for ob in (0,1):
  diff=a!=b or ob==1 and p!=q
  if diff and found is None:
   found=(scanned,row,keys,ob,a,b,p,q)
  scanned+=1
assert found is not None
num,r,keys,ob,a,b,p,q=found;cert=best['certificates']['REVERSE_OPERAND_ORDER']
assert num==cert['earlier_comparisons']==176 and keys==cert['source_keys']==['G15'] and ob==cert['observer_index']==0
assert r['grant']==cert['start']['grant']=={'W':2,'C':0}
assert a==cert['baseline'] and b==cert['altered']
print('PASS: 102 independent algebraic projections; 915 independently rekeyed starts;',
      '176 earlier equal observations; 1830 tuple-price public exhaustion checks; per-event conservation and phase order.')

assert predict(payload['starts']['G30'])[0]['stop']['cause']=='construction'
assert 'return' in predict(payload['starts']['G30'],tuple_cells=True)[0]
focused=best['focal_certificates']['R45.a/PRIOR_DEBIT_FOR_UNCOMMITTED']
assert focused['start']['program']=='P12' and focused['start']['grant']=={'W':1,'C':0}
n,p=predict(focused['start'])
assert n['stop']=={'kind':'allowance','cause':'work'}
assert p=={'debit':[0,0],'available':[0,0]}
assert focused['first_difference']=={'field':'/purchased/debit/0','baseline':0,'altered':1}
print('PASS: independent G30 construction-slot separator; P12 W=1 C=0 R45 unreached n0 sample.')
