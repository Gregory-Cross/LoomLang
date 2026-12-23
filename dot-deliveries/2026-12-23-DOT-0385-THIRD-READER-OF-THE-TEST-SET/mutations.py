from pathlib import Path
import json,hashlib,base64,lzma,io,copy,collections,re
P=Path(__file__).resolve().parent;I=P.parent/'inputs';sha=lambda b:hashlib.sha256(b).hexdigest()
enc=lambda x:json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
WORDS=set('kind activation visit source reference phase terminal Commit private-event rule-selection interned program result ordinary linked-exact batch start occurrence definition target binding choice'.split())

def pathval(x,path):
 for k in path:x=x[k]
 return x

def candidates(lines,doc):
 a={}
 def put(i,path,op='set',value=None):
  # id added through wrapper below
  return path,op,value
 def save(k,i,path,op='set',v=None):
  if k not in a:a[k]=(i,path,op,v)
 def known_width(ref):
  if not doc or not isinstance(ref,str):return None
  p=doc.get('pool',{});val=p.get(ref)
  if isinstance(val,int):return max(1,val.bit_length())
  if isinstance(val,list) and val[0]=='natural':return val[1]
  return None
 # case reference -> payload reference from document and committed formations
 payload={}
 if doc:
  for k,v in doc.get('pool',{}).items():
   if isinstance(v,list) and v[0]=='case':payload[json.dumps(k)]=v[-1]
 for i,e in enumerate(lines):
  kind=e.get('kind');event=e.get('event');occ=e.get('occurrence');phase=e.get('phase');term=e.get('terminal',{}).get('stop',{});ctx=e.get('start_context',{})
  if kind=='private-event' and occ=='entry' and e.get('activation') is None:
   save(1,i,('activation',),v=1)
   for j,f in enumerate(e.get('fragments',[])):
    if f.get('phase')=='Commit' and f.get('paid_event',{}).get('activation')==1:save(2,i,('fragments',j,'paid_event','activation'),v=0)
  if 'admitted_input' in ctx:save(3,i,('start_context','admitted_input'),v='other-reference')
  if 'entry' in ctx and ctx['entry']!='entry':save(4,i,('start_context','entry'),v='entry')
  if 'canonical_zero' in ctx:save(5,i,('start_context','canonical_zero'),'delete')
  if ctx and 'canonical_zero' not in ctx:save(6,i,('start_context','canonical_zero'),v=['canonical','natural-zero'])
  for j,f in enumerate(e.get('fragments',[])):
   q=('fragments',j);pub=f.get('publication',{});ref=pub.get('reference');h=pub.get('header',{})
   if f.get('phase')=='Commit' and pub.get('interned') is True and isinstance(ref,list) and ref[0]=='formed':save(7,i,q+('publication','reference',1),v=ref[1]+1)
   if type(pub.get('interned')) is bool:save(8,i,q+('publication','interned'),v=not pub['interned'])
   if h.get('kind')=='case' and h.get('count',0)>1 and f.get('phase')=='Commit':save(11,i,q+('publication','header','alternative'),v=(h['alternative']+1)%h['count']);payload[json.dumps(ref)]=pub.get('slots',[None])[0]
   if f.get('phase')=='PairCheck' and f.get('work_affordable') is False and 'construction_affordable' in f:save(17,i,q+('construction_affordable',),'delete')
   if f.get('phase')=='FullHold':save(18,i,q+('phase',),v='Hold');
   if f.get('phase')=='FullHold' and 'replaces' in f:save(19,i,q+('replaces',),'delete')
   if f.get('phase')=='Quote' and e.get('primitive',{}).get('route')=='wrong-kind':
    for k,h in enumerate(f.get('operand_headers',[])):
     if h.get('kind')=='case' and h.get('contribution')==1:
      w=known_width(payload.get(json.dumps(h.get('reference'))))
      if w and w>1:save(20,i,q+('operand_headers',k,'contribution'),v=w)
   for k,p in enumerate(f.get('prepayment',[])):
    t=p.get('paid_event',{});x=t.get('commit_ordinal')
    if type(x)==int and x>1:save(26,i,q+('prepayment',k,'paid_event','commit_ordinal'),v=x-1)
  if kind=='private-event' and term.get('axis')=='work' and isinstance(e.get('requested'),list):
   if e['requested'][1] is None:save(15,i,('requested',1),v=0)
   elif type(e['requested'][1]) is int and any('natural_add_price' in f or 'natural_sub_price' in f for f in e.get('fragments',[])) and isinstance(e.get('deficits'),list) and type(e['deficits'][1]) is int:save(16,i,('deficits',1),v=e['deficits'][1]+1)
  src=e.get('source',{})
  if kind=='private-event' and isinstance(src,dict):
   for k,key in ((21,'bound_at_prefix'),(22,'bound_by_commit')):
    if type(src.get(key)) is int:save(k,i,('source',key),v=src[key]+1)
  if kind=='private-structure':
   if e.get('transition')=='analysis-enter' and type(e.get('subject_prefix_before')) is int:save(23,i,('subject_prefix_before',),v=e['subject_prefix_before']+1)
   if e.get('transition')=='analysis-select':
    s=e.get('selection',{});z=e.get('subject_origin',{})
    if s.get('kind')=='branch':save(24,i,('selection','position'),v=s['position']+1)
    if isinstance(z,dict) and z.get('origin')=='Q-CaseNone' and type(z.get('visit')) is int:save(25,i,('subject_origin','visit'),v=z['visit']+1)
   if e.get('transition')=='rule-selection':
    for j,r in enumerate(e.get('rejected',[])):
     if type(r.get('failing_position')) is int:save(27,i,('rejected',j,'failing_position'),v=r['failing_position']+1)
   if e.get('transition')=='analysis-subject-cut':save(28,i,(),'line-delete')
  if term.get('after')=='hold' and 'cause'in term:save(29,i,('terminal','stop','cause'),v=term['cause']+'-wrong')
  if kind=='private-event' or kind=='private-structure':
   for k in ('definition','occurrence','target'):
    v=e.get(k)
    if v in WORDS and not (k=='occurrence' and v=='entry'):
     save(30,i,(k,),v=v+'-wrong')
  if kind=='public-projection':
   acc=e.get('private_projection_accesses',[]);slots={};compound=any(x.get('access')=='construction-header' for x in acc)
   for j,x in enumerate(acc):
    if x.get('access')=='construction-slot':
     z=enc([x.get('reference'),x.get('obtained_reference')]);v=x.get('position');
     if z in slots and v!=slots[z] and v is not None:save(9,i,('private_projection_accesses',j,'position'),v=slots[z])
     slots[z]=v
    elif x.get('access')=='natural-payload' and compound:save(10,i,('private_projection_accesses',j),'delete')
   p=e['projection']
   if 'available' in p:
    events=[t for t in lines[:i] if t['kind']=='private-event'];final=events[-1].get('settled',{}) if events else None
    # Derive final pair from grant and paid totals; exact structural projection not used.
    if events:
     grant=events[0].get('start_context',{}).get('grant',{});paid=events[-1].get('committed_pair');
     if paid and 'W'in grant and 'C'in grant:
      v=[grant['W']-paid[0],grant['C']-paid[1]]
      if v!=p['available']:save(12,i,('projection','available'),v=v)
   if p.get('selected_debit') not in (None,[0,0]):save(13,i,('projection','selected_debit'),v=[0,0])
   if e.get('observer')=='ordinary' and 'selected_debit' not in p:save(14,i,('projection','selected_debit'),v=[0,0])
 return a

def encline(x):return enc(x)+b'\n'
counts=collections.defaultdict(collections.Counter);best={};checked=collections.Counter();variant={}

def scan(cohort,name,o,raw,doc=None,docraw=None):
 if not raw:return
 try:lines=[json.loads(x) for x in raw.split(b'\n') if x]
 except ValueError:return
 checked[cohort]+=1;acts=candidates(lines,doc)
 size=sum(len(x['sites'])for x in doc['program']['definitions'].values()) if doc and 'program'in doc and 'definitions'in doc['program'] else None
 for k,(i,path,op,val) in acts.items():
  counts[cohort][k]+=1
  rank=(size if size is not None else 10**9,sha(docraw) if docraw else sha(raw),o,cohort,name)
  vkey=(cohort,k)
  if vkey in best and rank>=best[vkey][0]:continue
  old=raw.splitlines(keepends=True) # bytes split only ASCII delimiters; exact records LF
  oldline=old[i];obj=copy.deepcopy(lines[i]);clean=encline(obj)
  # Ensure serializer isn't the source of difference. The bank's lines use sorted keys; older exact recordings too.
  if clean!=oldline:
   clean=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode()
   if clean!=oldline:variant[vkey]='canonical serializer mismatch';continue
   encode=lambda e:(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n').encode()
  else:encode=encline
  if op=='line-delete':new=b''
  else:
   parent=pathval(obj,path[:-1]);kk=path[-1]
   if op=='delete':del parent[kk]
   else:parent[kk]=val
   new=encode(obj)
  assert new!=oldline;mut=b''.join(old[:i]+[new]+old[i+1:]);assert sha(mut)!=sha(raw)
  best[vkey]=(rank,dict(fault=k,cohort=cohort,name=name,observer=o,site_count=size,input_sha256=sha(docraw) if docraw else None,old_sha256=sha(raw),new_sha256=sha(mut),line=i+1,path=list(path),operation=op,new_value=val,old_line=oldline.decode(),new_line=new.decode(),input_base64=base64.b64encode(docraw).decode() if docraw else None))

def docs():
 out={}
 for f in (P/'documents').glob('*.json'):
  b=f.read_bytes()
  try:out[f.stem]=(json.loads(b),b)
  except ValueError:pass
 p=I/'cloud-deliveries/2026-12-23-review-of-the-test-set/patch/set.patch'
 for sec in p.read_bytes().split(b'\ndiff --git '):
  h=sec.split(b'\n',1)[0]
  if b'/set/documents/' not in h or b'new file mode' not in sec or b'@@ -0,0 +1 @@\n' not in sec or b'\\ No newline at end of file' in sec:continue
  b=sec.split(b'@@ -0,0 +1 @@\n',1)[1].splitlines();
  if len(b)!=1 or not b[0].startswith(b'+'):continue
  raw=b[0][1:]+b'\n';name=h.rsplit(b'/set/documents/',1)[1].decode()[:-5]
  try:out[name]=(json.loads(raw),raw)
  except ValueError:pass
 return out

def archive383():
 D=next((I/'dot-deliveries').glob('*0383*'));a={r['kind']:r for r in json.loads((D/'ARCHIVES.json').read_text())}
 def stream(kind):
  r=a[kind];b=base64.b64decode(''.join((D/x).read_text()for x in r['parts']));assert len(b)==r['compressed_bytes'] and sha(b)==r['compressed_sha256'];h=hashlib.sha256();n=0
  with lzma.LZMAFile(io.BytesIO(b),'rb') as f:
   for line in f:h.update(line);n+=len(line);yield json.loads(line)
  assert n==r['bytes']and h.hexdigest()==r['sha256'];print('0383',kind,n,'exact',flush=True)
 plan=list(stream('plan'))
 for ix,b,e,rc,err in stream('raw'):
  if rc!=0 or err or not b:continue
  n,key,ast,d,o=plan[ix];raw=base64.b64decode(b);docraw=(json.dumps(d,ensure_ascii=False,separators=(',',':'))).encode();scan('0383-small',key,o,raw,d,docraw)

def archive366():
 D=next((I/'dot-deliveries').glob('*0366*'));a=json.loads((D/'ARCHIVE-INDEX.json').read_text())
 for kind in ('corpus_records','name_records'):
  r=a[kind];b=base64.b64decode(b''.join((D/x).read_bytes().strip()for x in r['chunks']),validate=True);h=hashlib.sha256();size=0;n=0
  with lzma.LZMAFile(io.BytesIO(b),'rb') as f:
   while True:
    line=f.readline()
    if not line:break
    z=json.loads(line);h.update(line);size+=len(line);vv=[]
    for k in ('input','stdout','stderr'):
     raw=f.read(z[k+'_bytes']);assert len(raw)==z[k+'_bytes'] and sha(raw)==z[k+'_sha256'];h.update(raw);size+=len(raw);vv.append(raw)
    n+=1
    if vv[1] and not vv[2]:
     try:d=json.loads(vv[0]);scan('0366-'+kind,z['id'],z['observer'],vv[1],d,vv[0])
     except (ValueError,KeyError,AttributeError):pass
  assert n==r['records'] and size==r['raw_bytes'] and h.hexdigest()==r['sha256'];print('0366',kind,n,'exact',flush=True)

if __name__=='__main__':
 dd=docs()
 for rule in ('decided','today'):
  for name,o,raw in map(json.loads,(P.parent/'reconstructed'/('records-'+rule+'.jsonl')).open()):
   d,b=dd.get(name,(None,None));scan('set-'+rule,name,o,raw.encode(),d,b)
 archive383();archive366()
 rows=[r for rank,r in best.values()];summary=dict(checked=dict(checked),coverage={k:{str(i):v.get(i,0) for i in range(1,31)}for k,v in counts.items()},witnesses={k:sorted(i for c,i in best if c==k)for k in counts},serializer_variants=[list(k)+[v]for k,v in variant.items()]);(P/'MUTATION-SUMMARY.json').write_text(json.dumps(summary,indent=1)+'\n');(P/'MUTATION-WITNESSES.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1)+'\n');print(summary,flush=True)
