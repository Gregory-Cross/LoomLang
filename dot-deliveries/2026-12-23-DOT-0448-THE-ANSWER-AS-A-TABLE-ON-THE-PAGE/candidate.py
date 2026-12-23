"""Candidate terminal writer using the bound 0406 evaluator unchanged before projection."""
import baseline as B
import answer as A
import json,copy,sys
CAP=2_000_000
def key(ref):return json.dumps(ref,ensure_ascii=False,separators=(',',':'))
def wire(lines):return ''.join(B.line(x) for x in lines).encode('utf8')
def access(ob,ref,root,kind,**extra):
 return dict(access=kind,phase='Projection',observer=ob,reference=ref,**({'failure_argument':root} if root else {}),**extra)
def project(roots,ob,failure):
 # Explicit DFS: build a distinct physical-reference graph and its access order.
 nodes=[];index={};seen={};reads=[]
 def visit(v,root):
  r=key(v.r);fresh=r not in index
  if not fresh:
   if seen[r] is not v: # equal ref must mean same body; conservative model check
    raise ValueError('distinct bodies with a reused reference')
   return index[r]
  j=len(nodes);index[r]=j;seen[r]=v;nodes.append(None)
  if v.n is not None:
   reads.append(access(ob,v.r,root,'natural-payload'));nodes[j]=['n',str(v.n)]
  else:
   reads.append(access(ob,v.r,root,'construction-header'))
   cs=[]
   for i,u in enumerate(v.s,1):
    reads.append(access(ob,v.r,root,'construction-slot',position=i,obtained_reference=u.r))
    cs.append(visit(u,root))
   nodes[j]=['t',cs] if v.h['kind']=='tuple' else ['c',v.h['choice'],str(v.h['alternative']),cs[0]]
  return j
 rs=[visit(v,i if failure else None) for i,v in enumerate(roots,1)]
 return A.canonical(nodes,rs),[v.r for v in roots],reads
class Run(B.Run):
 def run(self):
  if len(self.grounds)>1:raise ValueError(str(len(self.grounds))+' pre-entry faults')
  if self.grounds:self.emit(dict(kind='pre-entry',report=self.grounds[0]));return self.lines
  d=self.entry;self.act=1;b=d+'.'+self.defs[d]['parameters'][0];binding=dict(binder=b,bound_by_commit=1,reference=self.input.r)
  p=dict(public_actions=[],later_readable_state={});rs=[];reads=[]
  try:
   self.event(d,'entry',None,'entry',dict(binder=b,handle=self.d['offered'][0],reference=self.input.r),1,0,dict(activation=1,definition=d,bindings=[binding]))
   v,_,_=self.eval(d,self.defs[d]['root'],1,{b:(self.input,binding)});p['result'],rs,reads=project([v],self.ob,False)
  except B.Stop as z:
   if z.fail:
    target,values=z.fail;a,rs,reads=project(values,self.ob,True);p['failure']=dict(held=[],payload=dict(definition=target,arguments=a))
   else:p['stop']={k:z.s[k] for k in ('axis','cause') if k in z.s}
  if self.ob=='linked-exact':p['selected_debit'],p['available']=self.sample or ([0,0],self.av)
  self.emit(dict(kind='public-projection',projection=p,private_projection_roots=rs,private_projection_accesses=reads));return self.lines
def evaluate(raw,observer):
 try:return 0,Run(B.parse(raw),observer).run()
 except (ValueError,KeyError,TypeError,IndexError,RecursionError,AttributeError):return 2,[]
def terminal_graph(line):
 """Independent structural validator of the proposed terminal line; not a source-semantics checker."""
 if line['kind']!='public-projection':return None
 p=line['projection'];rr=line['private_projection_roots'];reads=line['private_projection_accesses'];ob=line['observer']
 if 'stop'in p:
  if rr or reads:raise ValueError('stop roots/access')
  return None
 fail='failure'in p
 tab=p['failure']['payload']['arguments'] if fail else p['result']
 A.check(A.wire(tab),limit=16_000_000)
 _,tags,rows,roots=tab
 if len(rr)!=len(roots) or (not fail and len(rr)!=1):raise ValueError('roots')
 bodies={};active=set();i=0
 def take(expect):
  nonlocal i
  if i>=len(reads) or reads[i]!=expect:raise ValueError('access shape/order')
  i+=1
 def visit(ref,j,n):
  nonlocal i
  k=key(ref);row=rows[j]
  if k in active:raise ValueError('physical cycle')
  if k in bodies:
   if bodies[k][0]!=j:raise ValueError('body row drift')
   return
  active.add(k);children=[]
  if row[0]=='n':take(access(ob,ref,n,'natural-payload'))
  else:
   take(access(ob,ref,n,'construction-header'))
   slots=row[1] if row[0]=='t' else [row[2]]
   for pos,cj in enumerate(slots,1):
    if i>=len(reads):raise ValueError('missing slot')
    child=reads[i]['obtained_reference']
    take(access(ob,ref,n,'construction-slot',position=pos,obtained_reference=child))
    children.append(child);visit(child,cj,n)
  bodies[k]=(j,children);active.remove(k)
 for n,(r,j) in enumerate(zip(rr,roots),1):visit(r,j,n if fail else None)
 if i!=len(reads):raise ValueError('surplus access')
 return tab,bodies,fail
def legacy_estimate(line):
 """Exact access count, conservative bytes upper bound incl JSON escaping."""
 g=terminal_graph(line)
 if not g:return 0,0
 tab,bodies,fail=g
 _,tags,rows,roots=tab
 # Use row lengths and reference-specific path counts; bound every old access template.
 count={}
 def cnt(ref):
  k=key(ref)
  if k not in count:
   j,children=bodies[k];count[k]=1+len(children)+sum(cnt(a) for a in children)
  return count[k]
 nr=sum(cnt(r) for r in line['private_projection_roots'])
 maxa=max((len(B.line(x).encode())+40 for x in line['private_projection_accesses']),default=0)
 lengths=A.sizes(tab);render=sum(lengths[j] for j in roots)
 # JSON scalar string escaping at most ×2 for allowed strings. Allow unchanged line length as context estimate.
 return nr,nr*(maxa+1)+2*render+len(B.line(line).encode())+1024
def to_legacy(line,cap=CAP):
 g=terminal_graph(line)
 if line['kind']!='public-projection':return copy.deepcopy(line)
 out=copy.deepcopy(line);roots_ref=out.pop('private_projection_roots');p=out['projection']
 if not g:return out
 nr,size=legacy_estimate(line)
 if size>cap:raise OverflowError(f'legacy preflight {size} > {cap}')
 tab,bodies,fail=g;_,tags,rows,roots=tab;reads=[]
 def rec(ref,n):
  j,children=bodies[key(ref)]
  if rows[j][0]=='n':reads.append(access(out['observer'],ref,n,'natural-payload'))
  else:
   reads.append(access(out['observer'],ref,n,'construction-header'))
   for pos,child in enumerate(children,1):
    reads.append(access(out['observer'],ref,n,'construction-slot',position=pos,obtained_reference=child));rec(child,n)
 def val(i,j):
  s=A.expand(tab,i,cap).decode();return int(s) if rows[j][0]=='n' else s
 vs=[val(i,j) for i,j in enumerate(roots)]
 if fail:p['failure']['payload']['arguments']=vs
 else:p['result']=vs[0]
 for i,ref in enumerate(roots_ref,1):rec(ref,i if fail else None)
 out['private_projection_accesses']=reads;assert len(reads)==nr
 if len(B.line(out).encode())>cap:raise OverflowError('actual legacy line cap')
 return out
if __name__=='__main__':
 rc,rows=evaluate(sys.stdin.buffer.read(),sys.argv[1]);sys.stdout.buffer.write(wire(rows));sys.exit(rc)
