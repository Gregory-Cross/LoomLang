"""Source-derived conservative paper allowance, not a kernel theorem.
Checks the exact pinned *public mathematical program* and audits loop syntax.
No runtime faults or changed source executed."""
import json,hashlib,sys,collections,functools
from pathlib import Path
PIN='468b39531f802fae1ab26cf12bf0e3960bf02aacbc49eacade285959e3f093bf'
def children(v):
 k=v[0]
 if k in ('local','literal'):return []
 if k in ('prim','call'):return v[2]
 if k in ('get','let'):return v[1:]
 if k=='length':return [v[1]]
 if k=='case':return [v[3]]
 if k=='case_of':return [v[1]]+[x[1] for x in v[3]]+([v[4]] if v[4] is not None else [])
 raise ValueError(k)
def analyse(p):
 b=Path(p).read_bytes();assert hashlib.sha256(b).hexdigest()==PIN
 d=json.loads(b)['program']['definitions'];rows={}
 for name,x in d.items():
  sites=x['sites'];counts=collections.Counter()
  def visit(k):
   counts[k]+=1
   assert counts[k]==1,(name,'not a tree',k)
   for c in children(sites[k]):visit(c)
  visit(x['root']);assert set(counts)==set(sites)
  calls=[v[1] for v in sites.values() if v[0]=='call']
  selfcalls=[(k,v) for k,v in sites.items() if v[:2]==['call',name]]
  assert len(selfcalls)<=1
  rec=bool(selfcalls);line=None
  if rec:
   root=sites[x['root']];assert root[0]=='case_of' and root[2]=='order'
   guard=sites[root[1]];assert guard[:2]==['prim','compare']
   counter,bound=[sites[k] for k in guard[2]]
   assert counter[0]==bound[0]=='local'
   lo=[a[1] for a in root[3] if a[0]==0];assert len(lo)==1
   def desc(k):return {k}.union(*(desc(c) for c in children(sites[k])))
   loc,call=selfcalls[0];assert loc in desc(lo[0])
   cp=x['parameters'].index(counter[1].split('.',1)[1]);bp=x['parameters'].index(bound[1].split('.',1)[1])
   assert sites[call[2][bp]]==bound
   inc=sites[call[2][cp]];assert inc[:2]==['prim','add']
   assert [sites[k] for k in inc[2]]==[counter,['literal','one']]
   line=dict(counter=counter[1].split('.',1)[1],bound=bound[1].split('.',1)[1],site=loc)
  rows[name]=dict(sites=len(sites),charged=sum(v[0] not in ('let','case_of') for v in sites.values()),calls=calls,loop=line)
 # polynomial coefficients (constant, M, M^2, ...); bound per loop 2M+1.
 @functools.cache
 def cost(name):
  r=rows[name];c=[r['charged']]
  for g in r['calls']:
   if g==name:continue
   q=cost(g);c.extend([0]*max(0,len(q)-len(c)))
   for i,a in enumerate(q):c[i]+=a
  if r['loop']: c=[a+2*b for a,b in zip(c+[0],[0]+c)]
  return c
 for name in rows:rows[name]['polynomial']=cost(name)
 assert cost('check')==[1945,4098,1776]
 return rows
def M_of(v):
 if isinstance(v,int) and type(v)==int and v>=0:return max(10,v)
 assert isinstance(v,(list,tuple))
 return max(10,len(v),*(M_of(x) for x in v))
def bound(M):
 B=max(1,(4*M+4).bit_length());k=1776*M*M+4098*M+1946
 return k*(5*B+4*((4*B+4).bit_length())+3),k*(B+1)
if __name__=='__main__':print(json.dumps(analyse(sys.argv[1]),indent=2))
