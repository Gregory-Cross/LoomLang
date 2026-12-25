import json,pathlib,sys,hashlib
p=pathlib.Path(sys.argv[1]);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='da406d607507a13d4b9e64f1aa8c6893639bc994e7dbc2513553a175229b6565'
d=json.loads(b)['program']['definitions']['loop'];S=d['sites']; lines=[]
def add(n,t):lines.append('  '+'  '*n+t)
def width(n):add(n,'first | exact hH | apply hw; simp [loopTemps]')
def args(es,n):
 if not es:add(n,'exact b_args_nil');return
 add(n,'apply b_args_cons');cert(es[0],n+1);args(es[1:],n+1)
def cert(k,n):
 a=S[k];op=a[0]
 if op=='local':add(n,'apply b_loc; rfl')
 elif op=='literal':add(n,'exact b_lit')
 elif op=='get':
  add(n,'apply b_get');cert(a[1],n+1);cert(a[2],n+1);add(n+1,'first | exact hrV | rfl');width(n+1)
 elif op=='length':
  add(n,'apply b_len');cert(a[1],n+1);width(n+1)
 elif op=='prim':
  add(n,'apply b_'+{'add':'add','sub':'sub','compare':'cmp'}[a[1]]);cert(a[2][0],n+1);cert(a[2][1],n+1);width(n+1);width(n+1)
 elif op=='call':
  f=a[1];add(n,'apply '+{'mul':'b_mul_call','isnat':'b_nat_call','eqtag':'b_eq_call'}[f]);args(a[2],n+1)
  if f=='mul':width(n+1);width(n+1)
  elif f=='isnat':width(n+1);add(n+1,'exact hH')
 else:raise Exception((k,a))
def good(k,n):
 a=S[k];op=a[0]
 if op=='let':
  add(n,'apply g_let');cert(a[1],n+1);good(a[2],n+1)
 elif op=='case_of':
  assert a[2]=='order' and [x[0] for x in a[3]]==[0,1,2] and a[4] is None
  add(n,'apply g_case3');cert(a[1],n+1)
  for j,g in a[3]:
   add(n+1,'intro guard_'+k+'_'+str(j));good(g,n+1)
 elif op=='case':
  add(n,'apply g_case');cert(a[3],n+1);add(n+1,'exact hH')
 elif op=='call':
  assert a[1] in ('loop','finish')
  add(n,'apply g_call');args(a[2],n+1)
  if a[1]=='loop':add(n+1,'obtain ⟨v,q,hq,hb⟩:=hnext (by omega)');add(n+1,'exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget (wideH B rows.length) K (.event 7);rw [budget_transfer];exact hb⟩')
  else:add(n+1,'obtain ⟨v,q,hq,hb⟩:=hfinish');add(n+1,'exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget (wideH B rows.length) K (.event 7);rw [budget_transfer];exact hb⟩')
 else:raise Exception((k,a))
# indentation tactic bullets: siblings with same indent should use `·` before first line per proof argument.
# Emit structured recursive tree with `·` ahead of each subgoal, respecting Lean indentation.
lines=[]
def node(n,t,bullet=False):
 lines.append('  '+'  '*n+('· ' if bullet else '')+t)
def cert2(k,n,bullet):
 a=S[k];o=a[0]
 if o=='local':node(n,'apply b_loc; rfl',bullet)
 elif o=='literal':node(n,'exact b_lit',bullet)
 else:
  if o=='get':f='b_get';subs=[('expr',a[1]),('expr',a[2]),('text','first | exact hrV | rfl'),('width',None)]
  elif o=='length':f='b_len (vs := [.nat m,.nat z,.nat a])';subs=[('expr',a[1]),('width',None)]
  elif o=='prim':f='b_'+{'add':'add','sub':'sub','compare':'cmp'}[a[1]];subs=[('expr',g)for g in a[2]]+[('width',None)]*2
  elif o=='call':f={'mul':'b_mul_call','isnat':'b_nat_call','eqtag':'b_eq_call'}[a[1]];subs=[('args',a[2])]+([('width',None)]*2 if a[1]=='mul' else [('width',None),('text','exact hH')] if a[1]=='isnat' else [])
  else:raise Exception(a)
  node(n,'apply '+f,bullet);nn=n+1 if bullet else n
  for typ,v in subs: sub(typ,v,nn)
def args2(es,n,bullet):
 if not es:node(n,'exact b_args_nil',bullet);return
 node(n,'apply b_args_cons',bullet);nn=n+1 if bullet else n;cert2(es[0],nn,True);args2(es[1:],nn,True)
def sub(typ,v,n):
 if typ=='expr':cert2(v,n,True)
 elif typ=='args':args2(v,n,True)
 elif typ=='width':node(n,'first | exact hH | apply hw; simp [loopTemps]',True)
 else:node(n,v,True)
def good2(k,n,bullet=False,guard=None):
 a=S[k];o=a[0]
 if guard is not None:node(n,'intro '+guard,bullet);n+=1 if bullet else 0;bullet=False
 if o=='let':node(n,'apply g_let',bullet);nn=n+1 if bullet else n;cert2(a[1],nn,True);good2(a[2],nn,True)
 elif o=='case_of':
  node(n,'apply g_case3',bullet);nn=n+1 if bullet else n;cert2(a[1],nn,True)
  for j,g in a[3]:good2(g,nn,True,'guard_'+k+'_'+str(j))
 elif o=='case':node(n,'apply g_case',bullet);nn=n+1 if bullet else n;cert2(a[3],nn,True);node(nn,'exact hH',True)
 elif o=='call':
  node(n,'apply g_call',bullet);nn=n+1 if bullet else n;args2(a[2],nn,True)
  if a[1]=='loop':node(nn,'obtain ⟨v,q,hq,hb⟩:=hnext (by omega)',True);node(nn+1,'exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget (wideH B rows.length) K (.event 7);rw [budget_transfer];exact hb⟩')
  else:node(nn,'obtain ⟨v,q,hq,hb⟩:=hfinish',True);node(nn+1,'exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget (wideH B rows.length) K (.event 7);rw [budget_transfer];exact hb⟩')
 else:raise Exception(a)
good2(d['root'],0)
print('\n'.join(lines))
