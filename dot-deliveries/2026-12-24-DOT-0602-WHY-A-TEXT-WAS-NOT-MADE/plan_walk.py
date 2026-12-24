"""Finite cell-role abstract interpretation of admitted source-bound row plans.
No compiler/emitter import; no execution of C.
"""
from rule_reader import check,Reject

CARRIER={'LET','ANALYSIS','RULES'}
def tail_sites(m,root):
 r=m['rows'][root]
 if r['op'] in CARRIER:
  return set().union(*(tail_sites(m,j) for j in r['children'][0 if r['op']=='RULES' else 1:]))
 return {root} if r['op']=='CALL' else set()

def certify(m):
 rows=m['rows']; summary={}
 for name,(F,_,_) in m['bodies'].items():
  top=name=='root'; n=m['ids'][0 if top else int(name[11:])]
  root=m['roots'][n]; P=m['params'][n]
  param={i:('param',i) for i in range(P)}
  tails={j for j in tail_sites(m,root) if rows[j]['callee']==n or (m['profile']=='a4-pair' and not top)}
  chart={'success':0,'transfers':0,'branches':0,'prefixes':0}
  def range_(c):check(type(c)==int and 0<=c<F,'cell range')
  def take(s,c,role):
   range_(c);check(c in s and s[c]==role,'read/release role');return s.pop(c)
  def put(s,c,role):
   range_(c);check(c not in s,'occupied write');s[c]=role
  def loop(i,s,role,binders):
   r=rows[i];op=r['op'];ch=r['children'];d=r['dest'];chart['prefixes']+=1
   if op=='LET':
    a,b=ch;s=loop(a,s,('value',a),binders)
    check(s is not None,'tail initializer');take(s,rows[a]['dest'],('value',a));v=('let',i);put(s,r['binding'],v)
    t=loop(b,s,role,{**binders,r['binding']:v})
    if t is not None:take(t,r['binding'],v)
    return t
   if op in ('ANALYSIS','RULES'):
    arms=ch if op=='RULES' else ch[1:]
    if op=='ANALYSIS':
     a=ch[0];s=loop(a,s,('value',a),binders);check(s is not None,'tail subject');take(s,rows[a]['dest'],('value',a))
    join=[]
    for k,j in enumerate(arms):
     t=s.copy();bound={}
     hs=r['heads'][k] if op=='RULES' else ([r['arms'][k]] if k<len(r['arms']) else [])
     for idx,(_,c,label) in enumerate(hs):
      if label is not None:
       v=(op,i,k,idx);put(t,c,v);bound[c]=v
     chart['branches']+=1;t=loop(j,t,role,binders|bound)
     if t is None:continue
     for c,v in bound.items():take(t,c,v)
     join.append(t)
    if op=='ANALYSIS' and len(arms)==len(r['arms']):
     t=s.copy();put(t,d,role);join.append(t)
    if not join:return None
    check(all(t==join[0] for t in join),'join role disagreement');return join[0]
   if op=='LOCAL':
    c=r['binding'];range_(c);check(c in binders and s.get(c)==binders[c],'local lexical role')
   for j in ch:
    s=loop(j,s,('value',j),binders);check(s is not None,'tail operand')
   if i in tails:
    for j in ch:take(s,rows[j]['dest'],('value',j))
    for c,v in binders.items():take(s,c,v)
    check(not s,'transfer leaves live cells')
    target=r['callee'];check(len(ch)==m['params'][target],'handover arity')
    # Handover allocates target frame, self jump restores exact parameter map.
    # Every target body is checked separately against parameter roles.
    chart['transfers']+=1;return None
   if op=='CALL':
    for j in ch:take(s,rows[j]['dest'],('value',j))
    put(s,d,role)
   else:
    put(s,d,role)
    for j in reversed(ch):take(s,rows[j]['dest'],('value',j))
   return s
  s=loop(root,param.copy(),('return',root),param)
  if s is not None:
   take(s,rows[root]['dest'],('return',root))
   for c,v in param.items():take(s,c,v)
   check(not s,'normal finish leaves cells');chart['success']+=1
  summary[name]=chart
 return summary
