"""Independent bounded E3 evidence checks. stdin one envelope, stdout right/wrong/unknown.
No fixture ids, expected labels, generator or translation imports. 'right' = passes this
bounded observational checker, not proof of actual execution. Missing external authority
is indeterminate. Based on E3 lines 3,15–19,23–59,63–77,81–118,124–150 and card fresh rule.
"""
import sys,json,base64
def ok(b,msg):
 if not b:raise ValueError(msg)
def obj(p):
 d={}
 for k,v in p:ok(k not in d,'duplicate key');d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=obj)
def canonical(v):return (json.dumps(v,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
def key(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def nat(x):return type(x) is int and x>=0
def pair(x):return isinstance(x,list) and len(x)==2 and all(nat(v) for v in x)
def bits(x):return max(1,x.bit_length())
def plus(a,b):return [a[i]+b[i] for i in range(2)]
def minus(a,b):return [a[i]-b[i] for i in range(2)]
def no_old(x):
 if isinstance(x,dict):return 'interned' not in x and all(no_old(v) for v in x.values())
 if isinstance(x,list):return all(no_old(v) for v in x)
 return True
def value_map(d):
 pool=d['pool'];result={}
 for k,v in pool.items():
  if nat(v):r=('n',v)
  elif v[0]=='natural':r=('n',int(v[2][::-1],2))
  elif v[0]=='tuple':r=('t',v[1])
  else:r=('c',v[1],v[3],v[4])
  result[key(k)]=r
  if r==('n',0):result[key(['canonical','natural-zero'])]=r
 result[key(['builtin','empty-tuple'])]=('t',[])
 result[key(['builtin','none'])]=('c','option',0,['builtin','empty-tuple'])
 return result
def h(v):return bits(v[1]) if v[0]=='n' else 1
def price(ev,vals):
 op=ev['event'];src=ev.get('source',{})
 if op in ('entry','literal','local','call'):return [1,0],None
 args=src.get('operands',[])
 if op=='tuple' and not args:return [1,1],('t',[])
 if any('reference' not in a or key(a['reference']) not in vals for a in args):return None,None
 a=[vals[key(x['reference'])] for x in args];refs=[x['reference'] for x in args]
 if op in ('add','sub','compare') and len(a)==2:
  x,y=a
  if any(v[0]!='n' for v in a):return [h(x)+h(y)+1,0],None
  x,y=x[1],y[1];u,v=bits(x),bits(y);m=max(u,v);p=bits(2*(u+v+2))
  if op=='add':return [u+v+3*(m+1)+4*p,bits(x+y)],('n',x+y)
  if op=='sub':return [u+v+u+4*p+2*(m+1),bits(max(x-y,0))],('n',max(x-y,0))
  return [u+v+4+4*p+(2*m if u==v else 0),2],('c','order',0 if x<y else 1 if x==y else 2,None)
 if op=='tuple':return [sum(map(h,a))+len(a)+1,len(a)+1],('t',refs)
 if op=='case' and len(a)==1:return [h(a[0])+2,2],('c',src['choice'],src['alternative'],refs[0])
 if op=='get' and len(a)==2:return [h(a[0])+h(a[1])+1,0],None
 if op=='length' and len(a)==1:
  if a[0][0]=='t':n=len(a[0][1]);return [1+bits(n),bits(n)],('n',n)
  return [h(a[0])+1,0],None
 return None,None
def content(v,vals,depth=0):
 ok(depth<200,'projection depth')
 if v[0]=='n':return str(v[1])
 if v[0]=='t':return '⟨'+','.join(content(vals[key(x)],vals,depth+1) for x in v[1])+'⟩'
 return v[1]+'.'+str(v[2])+'('+content(vals[key(v[3])],vals,depth+1)+')'
def projected(ref,vals):
 v=vals[key(ref)]
 return v[1] if v[0]=='n' else content(v,vals)
def check(q):
 d=parse(base64.b64decode(q['doc_b64'],validate=True));raw=base64.b64decode(q['record_b64'],validate=True);obs=q['observer']
 ok(obs in ('ordinary','linked-exact'),'observer')
 ok(raw and raw.endswith(b'\n'),'terminal LF')
 lines=raw.split(b'\n')[:-1];rs=[parse(l) for l in lines]
 ok(b''.join(canonical(r) for r in rs)==raw,'canonical bytes')
 ok(d['context']['descriptors']['canonical']=='K0' and d['context']['descriptors']['hash']=='H0','label policy')
 for r in rs:
  ok((r['batch'],r['start'],r['observer'])==(d['batch'],d['start'],obs),'start/observer identity')
  ok(no_old(r),'forbidden interned')
 if rs[0]['kind']=='pre-entry':
  ok(len(rs)==1,'preentry alone');r=rs[0]['report'];ok(r['phase']=='pre-entry' and r['detail']==r['cause'],'preentry reason')
  ok(r['subject']=={'kind':'program','program':d['context']['program']},'preentry program identity')
  return 'unknown' if q.get('question','record')!='record' else 'right'
 ok(rs[0]['kind']=='private-event' and rs[0]['event']=='entry' and rs[0]['activation'] is None,'initial entry')
 ok(rs[-1]['kind']=='public-projection' and all(r['kind'] in ('private-event','private-structure') for r in rs[:-1]),'sole terminal projection')
 grant=[d['grant']['W'],d['grant']['C']];ok(pair(grant),'grant')
 available=grant[:];total=[0,0];count=0;visits={};formed=0;stop=None;failure=None;sel=None;open_analysis=[];vals=value_map(d)
 for ix,r in enumerate(rs[:-1]):
  ctx=r['start_context']
  ok(ctx['grant']==d['grant'] and ctx['descriptors']==d['context']['descriptors'] and ctx['entry']==d['program']['entry'] and ctx['selection']==d['selection'] and ctx['schedule']==d['context']['schedule'],'context echo')
  if r['kind']=='private-structure':
   ok(r['committed_prefix']==count and r['available']==available,'structural balance/prefix')
   tr=r['transition']
   if tr=='analysis-enter':open_analysis.append((r['site'],r['visit'],r['activation']))
   if tr in ('analysis-select','analysis-subject-cut'):
    ok(open_analysis and open_analysis.pop()==(r['site'],r['visit'],r['activation']),'analysis nesting')
    if tr=='analysis-subject-cut':ok(stop is not None and r['stop']==stop,'analysis cut copies stop')
   if tr=='rule-selection' and r.get('selection')=='unmatched':failure=r['failure']
   continue
  ok(stop is None and failure is None,'priced event after stop/failure')
  ok(r['committed_prefix_before']==count and r['balances_before']==available and r['initial']==grant,'before balance/prefix')
  site=r['site'];ok(site==r['definition']+'.'+r['occurrence'],'site identity')
  occ=r['occurrence'];defs=d['program']['definitions']
  if r['event']=='entry':ok(ix==0 and occ=='entry' and r['definition']==d['program']['entry'],'entry only once')
  else:
   s=defs[r['definition']]['sites'][occ];op=s[1] if s[0]=='prim' else s[0];ok(op==r['event'],'site operation')
  visits[site]=visits.get(site,0)+1;ok(r['visit']==visits[site],'visit sequence')
  debit=r['event_debit'];ok(pair(debit),'event debit pair')
  fs=r['fragments'];ph=[f['phase'] for f in fs];f={x['phase']:x for x in fs}
  ok(len(f)==len(fs) and 'Hold' not in ph,'phase multiplicity')
  idx={'Quote':0,'WorkCheck':1,'PairCheck':1,'WorkHold':2,'SizePass':3,'ConstructionCheck':4,'FullHold':5,'PositionCheck':6,'Stage':7,'Commit':8,'HostStop':9,'Release':10}
  ok(all(x in idx for x in ph) and [idx[x] for x in ph]==sorted(idx[x] for x in ph),'phase order')
  term=r['terminal'];com=term.get('commit');req=r['requested'];st=f.get('Stage');cp=f.get('Commit')
  if req is not None:
   ok(isinstance(req,list) and len(req)==2 and nat(req[0]) and (req[1] is None or nat(req[1])),'request pair')
   ok('Quote' in f and f['Quote']['requested'][0]==req[0] and (f['Quote']['requested'][1] is None or f['Quote']['requested'][1]==req[1]),'quote request')
   estimate,expected=price(r,vals)
   if estimate is not None:ok(req[0]==estimate[0] and (req[1] is None or req[1]==estimate[1]),'E3 price formula')
   deficits=r.get('deficits')
   if deficits is not None and req[1] is not None:
    # Arithmetic work cut reports exact deficit only when the possible construction deficits agree.
    ok(deficits[0]==max(0,req[0]-available[0]),'work deficit')
    if 'WorkHold' in f or r['event'] not in ('add','sub') or r.get('primitive',{}).get('route')=='wrong-kind':
     ok(deficits[1]==max(0,req[1]-available[1]),'construction deficit')
  else:expected=None
  if com:
   count+=1
   ok(pair(req) and debit==req and r['attempted_debit']==req and r['debit_attempted'] and r['deficits']==[0,0],'commit invoice')
   ok(st and cp and 'FullHold' in f and f['FullHold']['pair']==debit and cp['debit']==debit,'hold and commit')
   ok(cp['paid_event']==com and com['commit_ordinal']==count and com['site']==site and com['visit']==r['visit'],'commit identity')
   pub=cp['publication'];ok({k:v for k,v in st.items() if k!='phase'}==pub,'Stage/publication equality')
   ref=pub.get('reference')
   if 'natural' in pub or 'header' in pub or (r['event']=='length' and pub.get('route')=='tuple'):
    formed+=1;ok(ref==['formed',formed],'fresh formed ordinal')
    if 'natural' in pub:
     n=pub['natural'];ok(nat(n) and pub['width']==bits(n) and int(pub['binary_digits'],2)==n,'natural payload')
     v=('n',n)
    elif 'header' in pub:
     head=pub['header'];slots=pub['slots']
     if head['kind']=='tuple':ok(head['arity']==len(slots),'tuple arity');v=('t',slots)
     else:ok(head['kind']=='case' and len(slots)==1 and 0<=head['alternative']<head['count'],'case slot/tag');v=('c',head['choice'],head['alternative'],slots[0])
    else:v=('n',pub['arity'])
    if expected is not None:
     ok(v==expected or (v[0]=='c' and expected[3] is None and v[:3]==expected[:3]),'computed value')
    vals[key(ref)]=v
   if [r['definition'],occ,r['visit']]==d['selection']:sel=(debit,minus(available,debit))
  else:ok(debit==[0,0] and not cp and not st,'uncommitted event paid/staged')
  total=plus(total,debit);available=minus(available,debit)
  ok(pair(available) and r['settled']==available and r['committed_pair']==total and r['committed_prefix_after']==count,'after balance/prefix')
  ok(r['outstanding']==[0,0],'settled outstanding hold')
  if 'stop' in term:
   stop=term['stop'];ok(stop['site']==site and stop['visit']==r['visit'],'stop identity')
   if stop.get('phase')=='HostStop':
    sched=d['context']['schedule'];ok(isinstance(sched,dict) and sched['selection']==[r['definition'],occ,r['visit']] and sched['after']==stop['after'] and sched['cause']==stop['cause'],'scheduled stop')
    ok(stop['committed_prefix']==count and stop['committed_pair']==total,'host stop prefix')
    if stop['after']=='before-quote':ok(not ph and req is None and not com,'before quote')
    elif stop['after']=='hold':ok('HostStop' in f and 'Release' in f and 'FullHold' in f and not com,'hold stop')
    else:ok(stop['after']=='commit' and com,'commit stop')
 p=rs[-1]['projection'];opts=[k for k in ['result','stop','failure'] if k in p];ok(len(opts)==1,'one terminal outcome')
 ok(not open_analysis or failure is not None,'closed subjects')
 if stop:
  ok(opts==['stop'] and p['stop']==({'cause':stop['cause']} if 'cause' in stop else {'axis':stop['axis']}),'terminal stop')
 elif failure:
  ok(opts==['failure'] and p['failure']['held']==[] and p['failure']['payload']['definition']==failure['definition'],'terminal failure')
  refs=failure['argument_references']
  if all(key(x) in vals for x in refs):ok(p['failure']['payload']['arguments']==[projected(x,vals) for x in refs],'failure argument values')
 else:
  ok(opts==['result'],'terminal result')
  accesses=rs[-1]['private_projection_accesses']
  if accesses and key(accesses[0]['reference']) in vals:ok(p['result']==projected(accesses[0]['reference'],vals),'returned value')
 if obs=='ordinary':ok('selected_debit' not in p and 'available' not in p,'ordinary sample absent')
 else:
  sd,av=sel or ([0,0],available);ok(p['selected_debit']==sd and p['available']==av,'linked sample')
 return 'unknown' if q.get('question','record')!='record' else 'right'
if __name__=='__main__':
 try:
  q=parse(sys.stdin.buffer.read());print(check(q))
 except (ValueError,KeyError,TypeError,IndexError,AssertionError,OverflowError) as e:
  print('wrong');print(str(e),file=sys.stderr)
