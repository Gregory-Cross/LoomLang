"""Independent non-active report image writer. No compiler answer input."""
import json,hashlib,re
from judge import validate,evaluate,ok
def enc(x):
 if type(x)==list:return b'L'+str(len(x)).encode()+b':'+b''.join(map(enc,x))
 b=x if type(x)==bytes else str(x).encode()
 return b'A'+str(len(b)).encode()+b':'+b

def subject(doc,v):
 defs=v['defs'];entry=v['entry'];tar={n:i for i,n in enumerate(defs)};trees=[];literals=[]
 for n,d in defs.items():
  ss=d['sites'];idx={s:i for i,s in enumerate(ss)};records={};cc=v['childs'][n]
  def visit(s,env):
   k=ss[s][0];x=ss[s];ch=cc[s]
   if k=='local':
    a,b,c=env[x[1]];rec=['local',a,c] if a=='param' else ['local','rule',b,c] if a=='rule' else ['local',a,idx[b]]+([c] if a=='arm' else [])
   elif k=='literal':rec=x
   elif k=='call':rec=['call',tar[x[1]],list(map(idx.__getitem__,ch))]
   elif k=='case':rec=['case',x[1],x[2],idx[ch[0]]]
   elif k=='case_of':rec=['case_of',idx[x[1]],x[2],[[j,idx[b]] for j,b in x[3]],[] if x[4] is None else [idx[x[4]]]]
   elif k=='prim':rec=[x[1],*map(idx.__getitem__,ch)]
   elif k=='tuple':rec=['tuple',list(map(idx.__getitem__,ch))]
   else:rec=[k,*map(idx.__getitem__,ch)]
   records[s]=rec
   if k=='let':visit(ch[0],env);visit(ch[1],env|{n+'.'+s:('let',s,0)})
   elif k=='case_of':
    visit(ch[0],env)
    for j,(_,r) in enumerate(x[3]):visit(r,env|{n+'.'+s+'.b'+str(j):('arm',s,j)})
    if x[4] is not None:visit(x[4],env)
   else:
    for r in dict.fromkeys(ch):visit(r,env)
  if 'root'in d:
   visit(d['root'],{n+'.'+p:('param',None,i) for i,p in enumerate(d['parameters'])});form=['root',idx[d['root']]]
  else:
   for k,z in enumerate(d['rules']):
    env={}
    for j,p in enumerate(z['patterns']):
     while p[0]=='con':
      p=p[3][0] if p[3] else None
      if p is None:break
     if p is not None:env.setdefault(n+'.r'+str(k)+'.'+p[1],('rule',k,j))
    visit(z['body'],env)
   form=['rules',[[r['patterns'],idx[r['body']]] for r in d['rules']]]
  trees.append([n,d['parameters'],form,[[s,records[s]] for s in ss]])
  for s,x in ss.items():
   if x[0]=='literal':literals.append([tar[n],idx[s],x[1]])
 pool=doc['pool'];closure=set();work=[x[2] for x in literals]
 while work:
  k=work.pop()
  if k in closure:continue
  closure.add(k);work.extend(v['deps'][k])
 pp=[]
 for k,x in pool.items():
  if k not in closure:continue
  if type(x)==int:x=['natural',x]
  elif x[0]=='natural':x=['binary',x[2]]
  pp.append([k,x])
 c=doc['context'];prof=v['profile']
 rec=['P2-3' if prof=='a4-pair' else 'P2-2',enc([c['program'],tar[entry],trees]),[list(a) for a in v['decl']],literals,pp,prof,c['build'],[list(x) for x in c['descriptors'].items()],[c['admission'],c['admission_map']],[list(x) for x in doc['admissions'].items()]]
 return hashlib.sha256(enc(rec)).hexdigest()
def quote(x):
 if x is None:return 'NULL'
 allowed=b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_. -'
 return '"'+''.join(chr(b) if b in allowed else '\\%03o'%b for b in str(x).encode())+'"'
def init(x):return '{'+','.join(map(str,x))+'}'
def writer(d):
 v=validate(d);j=evaluate(d,static=True);ok(j['kind'] in ('MULTI','REPORT'),'not a static program ground')
 entry=v['entry'];prof=v['profile'];decl=v['decl'];builtin=[('option',2),('order',3),('truth',2)];bset={a for a,_ in builtin};seen=set();spoiled=set()
 for n,c in decl:
  if n in bset or n in seen:spoiled.add(n)
  seen.add(n)
 choices=builtin+sorted((a,b) for a,b in decl if a not in spoiled and a not in bset);out=['#include "a1.h"'];e=out.append
 def arr(typ,n,vals):e(f'{typ} {n}[]={init(vals)};')
 rows=[(entry,'entry',None,'ENTRY')];written=[]
 for n,z in v['defs'].items():
  for s,x in z['sites'].items():
   k=x[0];op=x[1].upper() if k=='prim' else 'ANALYSIS' if k=='case_of' else k.upper()
   if k=='literal':written.append(len(rows))
   rows.append((n,s,x[1] if k=='literal' else None,op))
 N=len(rows);e('ticket loom_a1_tickets[1]={0};');e(f'uint64_t loom_a1_visits[{N}]={{0}};');e('cell loom_a1_projection={0};')
 arr('static const size_t','written',written+[0])
 for name,vs in [('declared',decl),('choices',choices)]:arr('static const m1_choice',name,[init([quote(a),quote(b)]) for a,b in vs]+['{NULL,NULL}'])
 arr('static const char *const','spoiled',[quote(n) for n in sorted(spoiled)]+['NULL'])
 e('static const node nodes[]={')
 for n,s,l,op in rows:e(init([quote(s),quote(n+'.'+s),quote(l),op,0,0,0,0,quote(n),'NULL',0,0,0,'NULL','NULL',0,0,0,'NULL','NULL'])+',')
 e('};')
 if j['kind']=='REPORT':
  report=j['report'];text=json.dumps(report,ensure_ascii=False,sort_keys=True,separators=(',',':'));target=json.dumps(d['context']['program'],ensure_ascii=False,separators=(',',':'))
  prefix='"subject":{"kind":"program","program":';i=text.rfind(prefix);ok(i>=0,'report subject template');i+=len(prefix);ok(text[i:i+len(target)]==target,'report value')
  static=init([quote(text[:i]),quote(text[i+len(target):])])
 else:static='{NULL,NULL}'
 e('static const image program='+init([quote(subject(d,v)),quote(prof),quote(entry),quote(v['parameters'][entry][0]),'nodes',N,1,'loom_a1_tickets','loom_a1_visits','&loom_a1_projection','NULL','NULL',0,0,'written',len(written),j['count'],4 if prof=='a4-pair' else 3,'declared',len(decl),'choices',len(choices),'spoiled',len(spoiled),static,'NULL','NULL',0,'NULL','NULL',0])+';')
 out.extend(['const image *a1_image(void) { return &program; }','A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {','volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })','static __attribute__((noinline)) m1_status root(run *r) { (void)r; return M1_INVALID; }','m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }','const char *a1_empty(size_t i,bool read) { (void)i; return read?"empty read source projection":"empty projection"; }','const char *a1_full(size_t i) { (void)i; return "full destination projection"; }','const char *a1_cell_name(size_t call,size_t i,bool read) { (void)call; return a1_empty(i,read); }','const char *a1_cell_full(size_t call,size_t i) { (void)call; return a1_full(i); }'])
 return ('\n'.join(out)+'\n').encode(),j
