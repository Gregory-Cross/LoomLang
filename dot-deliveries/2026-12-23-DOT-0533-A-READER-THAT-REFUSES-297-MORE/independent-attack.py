import pathlib,json,lzma,hashlib,copy,collections,sys
from reader import read,wire
root=pathlib.Path(__file__).resolve().parents[1]; tests=root/'work/compiler/m2/editions/E4/tests'; sha=lambda b:hashlib.sha256(b).hexdigest()
docs=(tests/'starts.jsonl').read_bytes().split(b'\n')[:-1]
names=[l.split(b'\t')[0].decode() for l in (tests/'SET.tsv').read_bytes().split(b'\n')[1:] if l]
assert len(docs)==len(names)==552
starts=dict(zip(names,docs))
expected={}
for l in (tests/'expected.tsv').read_text().splitlines()[1:]:
 n,o,e,b,h=l.split('\t');expected[n,o]=(int(e),int(b),h)
def variants(rows):
 # each mutation independent, one earliest eligible location only
 found=set()
 def once(name,i,fn):
  if name in found:return
  found.add(name); xs=copy.deepcopy(rows);fn(xs,i);return (name,i+1,xs)
 def by(x,p):return next(z for z in x['fragments'] if z['phase']==p)
 def change_stage(xs,i,f):
  z=by(xs[i],'Stage');f(z);by(xs[i],'Commit')['publication']={k:v for k,v in z.items() if k!='phase'}
 for i,x in enumerate(rows):
  if x.get('kind')=='private-event':
   fs={f['phase']:f for f in x['fragments']}
   if x.get('event_debit')==[1,0]:
    y=once('numeric_bool_debit',i,lambda xs,i:xs[i].__setitem__('event_debit',[True,False])); 
    if y:yield y
   if 'PositionCheck' in fs and fs['PositionCheck'].get('accesses'):
    y=once('index_read_delete',i,lambda xs,i:by(xs[i],'PositionCheck').__setitem__('accesses',[]))
    if y:yield y
    y=once('index_read_wrong_value',i,lambda xs,i:by(xs[i],'PositionCheck')['accesses'][0].__setitem__('value',by(xs[i],'PositionCheck')['accesses'][0]['value']+1))
    if y:yield y
   if x.get('event')=='get' and 'Stage' in fs and fs['Stage'].get('accesses'):
    y=once('get_slot_deleted_mirrored',i,lambda xs,i:change_stage(xs,i,lambda z:z.__setitem__('accesses',[])))
    if y:yield y
    y=once('get_slot_index_wrong_mirrored',i,lambda xs,i:change_stage(xs,i,lambda z:z['accesses'][0].__setitem__('index',z['accesses'][0]['index']+1)))
    if y:yield y
    y=once('get_route_wrong_mirrored',i,lambda xs,i:change_stage(xs,i,lambda z:z.__setitem__('route','out-of-range')))
    if y:yield y
   if 'Stage' in fs and 'natural' in fs['Stage'] and x.get('event') in ('add','sub','mul','shl','shr','and','or','xor'):
    y=once('arithmetic_new_member_mirrored',i,lambda xs,i:change_stage(xs,i,lambda z:z.__setitem__('invented',0)))
    if y:yield y
    if i+1==len(rows)-1 and rows[-1].get('projection',{}).get('result')==fs['Stage']['natural'] and fs['Stage']['natural']>=2:
     def ar(xs,i):
      def update(z):
       z['natural']^=1;z['binary_digits']=format(z['natural'],'b')
      change_stage(xs,i,update);xs[-1]['projection']['result']^=1
     y=once('arithmetic_wrong_samewidth_suffix',i,ar)
     if y:yield y
   if 'stop' in x.get('terminal',{}) and 'limiting_scope' in x['terminal']['stop']:
    # avoid analysis-subject-cut duplicating stop witness, mirror copies if present
    def stop(xs,i):
     old=copy.deepcopy(xs[i]['terminal']['stop']);xs[i]['terminal']['stop']['limiting_scope']='other'
     for z in xs[i+1:]:
      if z.get('stop')==old:z['stop']['limiting_scope']='other'
    y=once('scope_wrong',i,stop)
    if y:yield y
   if i>=1 and 'Stage' in fs and 'Commit' in fs:
    def swap(xs,i):
     a=xs[i]['fragments'];j=next(j for j,f in enumerate(a) if f['phase']=='Stage');a[j],a[j+1]=a[j+1],a[j]
    y=once('swap_phases',i,swap)
    if y:yield y
   if i>=1 and i+1<len(rows)-1:
    y=once('line_delete',i,lambda xs,i:xs.pop(i))
    if y:yield y
    y=once('line_duplicate',i,lambda xs,i:xs.insert(i,copy.deepcopy(xs[i])))
    if y:yield y
    y=once('line_reorder',i,lambda xs,i:xs.__setitem__(slice(i,i+2),xs[i:i+2][::-1]))
    if y:yield y
  if x.get('transition')=='rule-selection' and x.get('rejected'):
   y=once('rule_rejected_delete',i,lambda xs,i:xs[i].__setitem__('rejected',[]))
   if y:yield y
  if x.get('transition')=='analysis-select' and x.get('accesses'):
   y=once('analysis_access_delete',i,lambda xs,i:xs[i].__setitem__('accesses',[]))
   if y:yield y
  if x.get('kind')=='public-projection':
   y=once('projection_extra_member',i,lambda xs,i:xs[i].__setitem__('invented',0))
   if y:yield y
counts=collections.Counter();small={};seen=set()
# bound to <=30 shortest eligible cases per attack; scan all archive, test shortest order.
candidates=[]
with lzma.open(tests/'records.jsonl.xz','rt') as f:
 for l in f:
  n,o,s=json.loads(l);b=s.encode()
  e,sz,h=expected[n,o];assert (len(b),sha(b))==(sz,h)
  if not b or e!=0:continue
  candidates.append((len(b),n,o,b))
# avoid large memory copying: archive records are ~few MB; input cap external
for size,n,o,b in sorted(candidates,key=lambda x:(x[0],x[1],x[2])):
 if n not in starts:continue
 if read(starts[n],b,o)[0]!='YES':continue
 rows=[json.loads(l) for l in b.split(b'\n')[:-1]]
 for name,line,xs in variants(rows):
  if counts[name,'attempted']>=30:continue
  mutated=b''.join(wire(x) for x in xs);assert mutated!=b
  verdict=read(starts[n],mutated,o)
  counts[name,'attempted']+=1;counts[name,verdict[0]]+=1
  if verdict[0]=='YES' and name not in small:small[name]={'case':n,'observer':o,'line':line,'lines':len(rows),'bytes':size,'healthy_sha256':sha(b),'mutated_sha256':sha(mutated)}
print(json.dumps({'counts':{a:{b:v for (x,b),v in counts.items() if x==a} for a,_ in counts},'smallest_accepted':small},indent=2))
