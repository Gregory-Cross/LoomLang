"""Independent writer from validated typed row/cell plan.
Metadata extraction adapter is separate. Formatting uses public healthy
examples; row/body operations come from bound relation/runtime contracts.
"""
import re
from rule_reader import check,bind_source,parse
from invariants import local_shape,plans,unscreened
from plan_walk import certify,tail_sites,CARRIER

def q(s,profile=False):
 if s is None:return 'NULL'
 allowed=b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_. -'
 return '"'+''.join(chr(b) if not profile and b in allowed else '\\%03o'%b for b in str(s).encode())+'"'
def tag(i):return str(i)+('u' if i>=2**63 else '')
def init(x):return '{'+','.join(map(str,x))+'}'
def write(m):
 R=m['rows']; ids=m['ids'];idx={v:k for k,v in ids.items()};out=['#include "a1.h"'];emit=out.append
 def arr(typ,n,vals):emit(f'{typ} {n}[]={init(vals)};')
 T,S,P,Q=m['caps'];N=len(R)
 emit(f'ticket loom_a1_tickets[{T}]={{0}};');emit(f'uint64_t loom_a1_visits[{N}]={{0}};');emit('cell loom_a1_projection={0};')
 for typ,n,sz in [('argument_set','loom_a1_sets',S),('producer','loom_a1_positions',P),('open_subject','loom_a1_subjects',Q)]:
  if sz:emit(f'{typ} {n}[{sz}]={{0}};')
 called={r['callee'] for r in R if r['op']=='CALL'}
 for j,n in ids.items():
  if n in called:arr('static const char *const',f'formals_{j}',map(q,m['formal'][n]))
 def ints(n,v):arr('static const size_t',n,v)
 for i,r in enumerate(R):
  if r['children']:ints('args_'+str(i),r['children'])
  if r['arms']:arr('static const arm',f'arms_{i}',[init([tag(a),c,q(s)]) for a,c,s in r['arms']])
  if r['op']=='RULES':
   ts=[];hs=[];tn='tags_'+str(i)
   for head in r['heads']:
    for tags,c,s in head:
     hs.append(init([f'{tn}+{len(ts)}',len(tags),c,q(s)]));ts.extend(init(map(tag,t)) for t in tags)
   hs.append(init([f'{tn}+{len(ts)}',0,0,'NULL']));ts.append('{0,0}')
   arr('static const struct case_tag',tn,ts);arr('static const pattern',f'heads_{i}',hs)
 ints('written',m['written']+[0])
 for key in ('declared','choices'):arr('static const m1_choice',key,[init([q(a),q(str(b))]) for a,b in (m['decl'] if key=='declared' else m[key])]+['{NULL,NULL}'])
 arr('static const char *const','spoiled',['NULL'])
 if m['first']!=list(range(N)):ints('first',m['first'])
 if m['ruled']:ints('ruled',m['ruled'])
 emit('static const node nodes[]={')
 for i,r in enumerate(R):
  emit(init([q(r['occ']),q(r['site']),q(r['literal']),r['op'],0,0,r['parent'],r['position'],q(r['definition']),q(r['callee']),r['arity'],r['binding'],r['dest'],f'args_{i}' if r['children'] else 'NULL',r['formals'],r['binder'],tag(r['choice']),tag(r['alt']),f'arms_{i}' if r['arms'] else 'NULL',f'heads_{i}' if r['op']=='RULES' else 'NULL'])+',')
 emit('};')
 ptr=lambda n,c:n if c else 'NULL'
 emit('static const image program='+init([q(m['subject']),q(m['profile'],True),q(m['entry']),q(m['binder']),'nodes',N,T,'loom_a1_tickets','loom_a1_visits','&loom_a1_projection',ptr('loom_a1_sets',S),ptr('loom_a1_positions',P),S,P,'written',len(m['written']),0,4 if m['profile']=='a4-pair' else 3,'declared',len(m['decl']),'choices',len(m['choices']),'spoiled',0,'{NULL,NULL}',ptr('first',m['first']!=list(range(N))),ptr('loom_a1_subjects',Q),Q,q(m.get('screen')),ptr('ruled',m['ruled']),len(m['ruled'])])+';')
 emit('const image *a1_image(void) { return &program; }');emit('A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {');emit('volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })')
 for j in ids:
  k=f'definition_{j}'
  if k in m['bodies']:emit(f'static bool {k}(run *,activation *,size_t,cell *);')
 for k,(w,ways) in m['groups'].items():
  emit(f'static __attribute__((noinline,unused)) bool {k}(run *r,activation *caller,size_t call,cell *given) {{')
  emit(f'cell pass[{w}];');emit(f'a1_carry(r,call,given,pass,{w});');emit('do {')
  for z,(i,target) in enumerate(ways.items()):emit(('else ' if z else '')+f'if(call=={i}) {{ if(!{target}(r,caller,{i},pass)) return false; }}')
  emit('else return a1_lost(r);');emit('} while((call=r->handed));');emit('return true; }')
 # Body order is plan metadata, not inferred from candidate body bytes.
 for name,(F,_,_) in m['bodies'].items():
  top=name=='root';n=ids[0 if top else int(name[11:])];root=m['roots'][n];p=m['params'][n];bad='M1_INVALID' if top else 'false'
  again={i for i in tail_sites(m,root) if R[i]['callee']==n};hand={i for i in tail_sites(m,root) if R[i]['callee']!=n and m['profile']=='a4-pair' and not top}
  silent=set(again|hand)
  for i in list(silent):
   while R[i]['parent'] and R[R[i]['parent']]['op']=='LET' and R[i]['position']==2:i=R[i]['parent'];silent.add(i)
  if R[root]['op']=='RULES' and set(R[root]['children'])<=silent:silent.add(root)
  branch=any(r['definition']==n and r['op'] in ('ANALYSIS','RULES') for r in R)
  def step(op,i):emit(f'if(!a1_{op}(r,&f,{i})) goto stop;')
  def release(i):emit(f'if(!a1_release(r,&f,{i},false)) return {bad};')
  if top:
   emit('static __attribute__((noinline)) m1_status root(run *r) {');emit(f'cell frame[{F}]={{0}}; activation f={{.cells=frame}};')
  else:
   emit(f'static __attribute__((noinline,unused)) bool {name}(run *r,activation *caller,size_t call,cell *pass) {{');emit(f'cell frame[{F}]={{0}};');emit('activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};')
   if p==0:emit('(void)pass;')
  if branch:emit('int b;')
  if top:step('step',0)
  else:
   for i in range(p):emit(f'if(!a1_receive(r,&f,{i},pass+{i})) return false;')
   emit('a1_close(r,&f);')
  if again:emit('body:')
  def walk(i):
   r=R[i];op=r['op'];ch=r['children']
   if op=='LET':
    walk(ch[0]);step('bind',i);walk(ch[1])
    if ch[1] not in silent:release(r['binding'])
    return
   if op in ('ANALYSIS','RULES'):
    if op=='ANALYSIS':step('enter',i);walk(ch[0])
    emit(f'b=a1_{"select" if op=="ANALYSIS" else "match"}(r,&f,{i}); if(b<0) goto stop;')
    arms=ch[1:] if op=='ANALYSIS' else ch
    for k,j in enumerate(arms):
     emit(f'if(b==0) {{' if k==0 else f'}} else if(b=={k}) {{');walk(j)
     if j not in silent:
      hs=r['heads'][k] if op=='RULES' else ([r['arms'][k]] if k<len(r['arms']) else [])
      for _,c,b in reversed(hs):
       if b is not None:release(c)
    if arms:emit('}')
    return
   if op=='CALL':step('open',i)
   for j in ch:walk(j)
   if i in again|hand:
    step('tail',i);j=i
    while R[j]['parent']:
     z=R[R[j]['parent']]
     if z['op']=='LET':release(z['binding'])
     elif z['op']=='ANALYSIS' and R[j]['position']-2<len(z['arms']):release(z['arms'][R[j]['position']-2][1])
     elif z['op']=='RULES':
      for _,c,b in reversed(z['heads'][R[j]['position']-1]):
       if b is not None:release(c)
     j=R[j]['parent']
    for j in reversed(range(p)):release(j)
    if i in hand:emit(f'if(!a1_hand(r,&f,{i},pass)) goto stop;');emit('return true;')
    else:step('jump',i);emit('goto body;')
    return
   step('step',i)
   if op=='CALL':
    cs=[f'frame[{R[j]["dest"]}]' for j in ch];sp=int(branch);emit(f'{{ cell pass[{len(cs)+sp}]='+init(cs+(['{NULL,0,0}'] if sp else []))+';')
    for c in cs:emit(c+(f'=pass[{len(cs)}];' if sp else '=(cell){0};'))
    emit('A1_GUARD(stack_call,fill();)');dest=m.get('call_target',{}).get(r['callee'],f'definition_{idx[r["callee"]]}');emit(f'if(!{dest}(r,&f,{i},pass)) goto stop; }}')
   else:
    for j in reversed(ch):release(R[j]['dest'])
  walk(root)
  if root not in silent:
   step('move' if top else 'return',R[root]['dest'])
   for j in reversed(range(p)):release(j)
   if top:emit('if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }');emit('if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;')
   emit('return M1_DONE;' if top else 'return true;')
  emit('stop:');emit(f'if(r->fault) return {bad};');emit(f'for(size_t i={F};i-->0;) if(!a1_release(r,&f,i,true)) return {bad};');emit('a1_abandon(r,&f);')
  if top:emit('if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }');emit('return a1_project(r)?M1_DONE:M1_INCOMPLETE;')
  else:emit('return false;')
  emit('}')
 emit('m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }')
 def cells(n,top):
  F=m['bodies']['root' if top or n==m['entry'] else 'definition_'+str(idx[n])][0];names=[[] for _ in range(F)]
  for i,p in enumerate(['root'] if top else [n+'.'+p for p in m['source_parameters'][n]]):names[i]=[p]
  own=[r for i,r in enumerate(R) if i and r['definition']==n]
  for r in own:
   if r['op']=='LET':names[r['binding']].append(r['site'])
   for _,c,s in r['arms']:names[c].append(s)
   for h in r.get('heads',[]):
    for _,c,s in h:
     if s is not None:names[c].append(s)
  first=min(r['dest'] for r in own)
  for i in range(first,F):names[i]=[('' if top else n+'.')+'t'+str(i-first+1)]
  return [a[0] if len(a)==1 else n+'.cell.'+str(i) for i,a in enumerate(names)]
 calls={}
 for i,r in enumerate(R):
  if r['op']=='CALL':calls.setdefault(r['callee'],[]).append(i)
 for k,name in enumerate(['a1_empty','a1_full','a1_cell_name','a1_cell_full']):
  empty=k%2==0;kind='empty' if empty else 'full';suffix=',read' if empty else ''
  def ret(n):return 'return '+('read?'+q('empty read source '+n)+':'+q('empty '+n) if empty else q('full destination '+n))+';'
  def each(n,top):
   for i,z in enumerate(cells(n,top)):emit(f'if(i=={i}) '+ret(z))
  emit(f'const char *{name}('+('size_t call,' if k>=2 else '')+'size_t i'+(',bool read' if empty else '')+') {')
  if k<2:each(m['entry'],True);emit(ret('projection')+' }')
  else:
   emit(f'if(i==SIZE_MAX) return a1_{kind}(i{suffix});');emit('switch(call) {')
   for n,sites in calls.items():
    for i in sites:emit(f'case {i}:')
    each(n,False);emit('break;')
   emit(f'}} return a1_{kind}(i{suffix}); }}')
 return ('\n'.join(out)+'\n').encode()

def from_text(doc,raw):
 # Transitional adapter, not part of independent writer. Does not reuse
 # any body, diagnostics, tokens, original bytes in write().
 m=parse(raw);bind_source(doc,m);m['source_parameters']={n:d['parameters'] for n,d in doc['program']['definitions'].items()}
 unscreened(m);local_shape(m,doc);plans(m)
 result=certify(m);return write(m),result
