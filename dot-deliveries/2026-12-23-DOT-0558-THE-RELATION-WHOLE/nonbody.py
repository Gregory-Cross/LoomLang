"""Separate report-only and screened-image token reader. No evaluator import."""
import collections,hashlib,json,re,cutter,reader,static_plus
from reader import atom,nat,string,parts,tokens,children,enc
class Reject(ValueError):pass
def need(c,msg):
 if not c:raise Reject(msg)
def subject(doc):
 pr=doc['program'];defs=pr['definitions'];ids={n:i for i,n in enumerate(defs)};trees=[];lits=[]
 for n,d in defs.items():
  if 'rules'in d:raise Reject('rules')
  sites=d['sites'];idx={s:i for i,s in enumerate(sites)};records={}
  def walk(s,env):
   x=sites[s];op=x[0];ch=children(x)
   if op=='local':
    a,b,c=env[x[1]];r=['local',a,c] if a=='param' else ['local',a,idx[b]]+([c] if a=='arm' else [])
   elif op=='literal':r=x
   elif op=='call':r=['call',ids[x[1]],list(map(idx.__getitem__,ch))]
   elif op=='case':r=['case',x[1],x[2],idx[ch[0]]]
   elif op=='case_of':r=['case_of',idx[x[1]],x[2],[[a,idx[b]] for a,b in x[3]],[] if x[4] is None else [idx[x[4]]]]
   elif op=='prim':r=[x[1],*map(idx.__getitem__,ch)]
   elif op=='tuple':r=['tuple',list(map(idx.__getitem__,ch))]
   else:r=[op,*map(idx.__getitem__,ch)]
   need(s not in records or records[s]==r,'shared binding');records[s]=r
   if op=='let':walk(ch[0],env);walk(ch[1],env|{n+'.'+s:('let',s,0)})
   elif op=='case_of':
    walk(ch[0],env)
    for j,(_,b) in enumerate(x[3]):walk(b,env|{n+'.'+s+'.b'+str(j):('arm',s,j)})
    if x[4] is not None:walk(x[4],env)
   else:
    for a in dict.fromkeys(ch):walk(a,env)
  walk(d['root'],{n+'.'+p:('param',None,i) for i,p in enumerate(d['parameters'])});need(set(records)==set(sites),'disconnected')
  trees.append([n,d['parameters'],['root',idx[d['root']]],[[s,records[s]] for s in sites]])
  lits.extend([ids[n],idx[s],v[1]] for s,v in sites.items() if v[0]=='literal')
 dec=doc['declarations'];dec=[list(x) for x in (dec.items() if isinstance(dec,dict) else dec)];pool=doc['pool'];reach=set()
 def follow(k):
  if k in reach:return
  reach.add(k);v=pool[k]
  if isinstance(v,list):
   if v[0]=='tuple':
    for a in v[1]:follow(a)
   elif v[0]=='case':follow(v[4])
 for _,_,k in lits:follow(k)
 pp=[[k,['natural',v] if type(v)==int else ['binary',v[2]] if v[0]=='natural' else v] for k,v in pool.items() if k in reach];c=doc['context'];rec=['P2-2',enc([c['program'],ids[pr['entry']],trees]),dec,lits,pp,c['descriptors']['profile'],c['build'],[list(x) for x in c['descriptors'].items()],[c['admission'],c['admission_map']],[list(x) for x in doc['admissions'].items()]]
 return hashlib.sha256(enc(rec)).hexdigest()
def read(raw,doc):
 words,e=cutter.cut(raw);need(cutter.join(words,e)==raw,'roundtrip');p=reader.Cursor(words);p.expect('#include "a1.h"');tab={};heads={};image_start=None
 while True:
  h=[]
  while p.peek() not in ('=',';','{',''):h.append(p.take())
  p.expect('=');beg=p.i;x=p.group('{','}');p.expect(';');n=h[h.index('[')-1] if '['in h else h[-1];need(n not in tab,'duplicate table');tab[n]=parts(x);heads[n]=tuple(h)
  if n=='program':image_start=beg;break
 im=tab['program'];need(len(im)==31,'image columns');v=lambda i:atom(im[i]);pr=doc['program'];entry=pr['entry'];defs=pr['definitions'];need(string(v(0))==subject(doc),'P2-2 digest');need(string(v(1))==doc['context']['descriptors']['profile'] and string(v(2))==entry and string(v(3))==((entry+'.' if v(28)!='NULL' else '')+defs[entry]['parameters'][0]),'image identity')
 if v(28)!='NULL':
  label=string(v(28));need(label.startswith('analysis as a live primitive operand at '),'screen text')
  # Verify first live syntactic screen location from source reachability (not admission count).
  reached=set();pending=[entry];screens=set()
  while pending:
   n=pending.pop()
   if n in reached:continue
   reached.add(n);sites=defs[n]['sites']
   for s,x in sites.items():
    if x[0]=='call':pending.append(x[1])
    if x[0] in ('prim','get','length'):
     for k in children(x):
      while sites[k][0]=='let':k=sites[k][2]
      if sites[k][0]=='case_of':screens.add('analysis as a live primitive operand at '+n+'.'+k)
  need(label in screens,'screen source locus')
  # Replace exactly image field28 token with NULL only for closed-body grammar check.
  j=image_start+1
  for field in im[:28]:j+=len(field)+1
  need(words[j].value==v(28).encode(),'screen location');w=words[j];z=raw[:w.at]+b'NULL'+raw[w.at+len(w.value):];m=reader.read(z,doc);static_plus.check(m,doc)
  return dict(kind='screened',count=0,report=None)
 N=nat(v(5));count=nat(v(16));need(count>0 and v(6)=='1' and v(4)=='nodes' and v(7)=='loom_a1_tickets' and v(8)=='loom_a1_visits' and im[9]==tokens('&loom_a1_projection') and [v(i) for i in (10,11,12,13,14,17,18,20,22,25,26,27,28,29,30)]==['NULL','NULL','0','0','written','3','declared','choices','spoiled','NULL','NULL','0','NULL','NULL','0'],'report image pointers')
 expected={'loom_a1_tickets':tokens('ticket loom_a1_tickets[1]'),'loom_a1_visits':tokens(f'uint64_t loom_a1_visits[{N}]'),'loom_a1_projection':tokens('cell loom_a1_projection'),'written':tokens('static const size_t written[]'),'declared':tokens('static const m1_choice declared[]'),'choices':tokens('static const m1_choice choices[]'),'spoiled':tokens('static const char *const spoiled[]'),'nodes':tokens('static const node nodes[]'),'program':tokens('static const image program')};need(heads==expected,'table header')
 need(all(tab[k]==[('0',)] for k in ('loom_a1_tickets','loom_a1_visits','loom_a1_projection')),'zero storage')
 dec=doc['declarations'];dec=[tuple(x) for x in (dec.items() if isinstance(dec,dict) else dec)];builtin=[('option',2),('order',3),('truth',2)];bn={x[0] for x in builtin};times=collections.Counter(x[0] for x in dec);spoiled={k for k,vv in times.items() if vv>1 or k in bn};choices=builtin+sorted(x for x in dec if x[0] not in spoiled)
 for k,want,cnt in [('declared',dec,nat(v(19))),('choices',choices,nat(v(21)))]:
  data=tab[k];need(data[-1]==tokens('{NULL,NULL}') and len(data)==cnt+1,'choice sentinel/count');got=[(string(atom(a)),nat(string(atom(b)))) for a,b in map(parts,data[:-1])];need(got==want,'source declarations/choices')
 need(tab['spoiled'][-1]==('NULL',) and [string(atom(x)) for x in tab['spoiled'][:-1]]==sorted(spoiled) and nat(v(23))==len(spoiled),'spoiled list')
 expected_rows=[(entry,'entry','ENTRY',None)]+[(n,s,('ANALYSIS' if x[0]=='case_of' else x[1].upper() if x[0]=='prim' else x[0].upper()),x[1] if x[0]=='literal' else None) for n,d in defs.items() for s,x in d['sites'].items()]
 need(N==len(expected_rows)==len(tab['nodes']),'report row count')
 for row,(n,s,op,l) in zip(tab['nodes'],expected_rows):
  a=list(map(atom,parts(row)));need(len(a)==20 and [string(a[0]),string(a[1]),string(a[2],True),a[3],string(a[8])]==[s,n+'.'+s,l,op,n] and all(a[i]=='0' for i in (4,5,6,7,10,11,12,15,16,17)) and all(a[i]=='NULL' for i in (9,13,14,18,19)),'report row')
 roots=[i for i,x in enumerate(expected_rows) if x[3] is not None];need([nat(atom(x)) for x in tab['written']]==roots+[0] and nat(v(15))==len(roots),'report literal roots')
 report=None
 if count==1:
  a,b=map(atom,parts(im[24]));report=json.loads(string(a)+json.dumps(doc['context']['program'],ensure_ascii=False)+string(b));need(type(report)==dict and report.get('phase')=='pre-entry','report shape')
 else:need(im[24]==tokens('{NULL,NULL}'),'multi report sentinel')
 p.expect('const image *a1_image(void) {return &program;} A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {volatile unsigned char p[A1_FILL];for(size_t i=0;i<sizeof p;++i) p[i]=0xa5;}) static __attribute__((noinline)) m1_status root(run *r) {(void)r; return M1_INVALID;} m1_status a1_root(run *r) {A1_GUARD(stack_entry,fill();) return root(r);} const char *a1_empty(size_t i,bool read) {(void)i;return read?"empty read source projection":"empty projection";} const char *a1_full(size_t i) {(void)i;return "full destination projection";} const char *a1_cell_name(size_t call,size_t i,bool read) {(void)call;return a1_empty(i,read);} const char *a1_cell_full(size_t call,size_t i) {(void)call;return a1_full(i);}')
 need(not p.peek(),'extra report body');return dict(kind='report-only',count=count,report=report)
