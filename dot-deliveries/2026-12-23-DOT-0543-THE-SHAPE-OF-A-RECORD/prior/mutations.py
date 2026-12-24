"""Frozen deterministic mutation families; no raw record stored or exported."""
import json,copy,hashlib,pathlib,lzma,csv,collections,sys
from reader import read,wire
P=pathlib.Path('work/compiler/m2/editions/E4/tests')
docs={r['name']:b+b'\n' for r,b in zip(csv.DictReader((P/'SET.tsv').open(),delimiter='\t'),(P/'starts.jsonl').read_bytes().split(b'\n')[:-1])}
families=['digit','amount','name','drop','duplicate','move','cut','coherent-price','coherent-result']
def change(rows,f):
 a=copy.deepcopy(rows)
 events=[i for i,x in enumerate(a) if x['kind']=='private-event']
 if not events or a[-1]['kind']!='public-projection':return
 if f=='drop':
  if len(events)<2:return
  del a[events[1]]
 elif f=='duplicate':a.insert(events[0],copy.deepcopy(a[events[0]]))
 elif f=='move':
  if len(events)<2:return
  i,j=events[:2];a[i],a[j]=a[j],a[i]
 elif f=='cut':return b''.join(map(wire,a))[:-1]
 elif f=='amount':a[events[0]]['event_debit'][0]+=1
 elif f=='name':a[events[0]]['source']['reference']=['formed',999999]
 else:
  i=events[-1];x=a[i]
  if x['phase']!='Commit' or x['event'] not in ('add','sub','mul','shl','shr','and','or','xor'):return
  if i!=len(a)-2 or 'result' not in a[-1]['projection'] or type(a[-1]['projection']['result'])!=int:return
  fs={z['phase']:z for z in x['fragments']};st=fs.get('Stage')
  if not st or 'natural' not in st:return
  if f=='digit':
   st['binary_digits']='1' if st['binary_digits']=='0' else '0'+st['binary_digits'][1:];fs['Commit']['publication']['binary_digits']=st['binary_digits']
  elif f=='coherent-result':
   old=st['natural'];new=old^1
   if (max(1,old.bit_length())!=max(1,new.bit_length())):return
   for z in (st,fs['Commit']['publication']):z['natural']=new;z['binary_digits']=format(new,'b')
   a[-1]['projection']['result']=new
  else:
   q=fs['Quote'];v=q.get('e4_price')
   if not v or 'gamma' not in v or x['balances_before'][0]<=x['requested'][0]:return
   # add one work consistently to local quote, phases and aggregate; keep construction and answer.
   v['gamma']+=1;q['requested'][0]+=1
   for k in ['WorkHold','FullHold']:
    if k in fs:
     z=fs[k];z['pair'][0]+=1;z['unreserved'][0]-=1
     if 'replaces' in z:z['replaces'][0]+=1
   fs['Commit']['debit'][0]+=1
   for k in ['requested','attempted_debit','event_debit','latest_debit','committed_pair']:x[k][0]+=1
   x['settled'][0]-=1
   for k in ['holds_consumed','holds_reached']:
    for h in x[k]:h[0]+=1
   proj=a[-1]['projection']
   if 'selected_debit' in proj:
    selection=json.loads(docs_active)['selection']
    if selection==[x['definition'],x['occurrence'],x['visit']]:proj['selected_debit'][0]+=1;proj['available'][0]-=1
    elif proj['selected_debit']==[0,0]:proj['available'][0]-=1
 return b''.join(map(wire,a))
counts=collections.Counter();det=collections.Counter();out=[]
for name,obs,text in map(json.loads,lzma.open(P/'records.jsonl.xz','rt')):
 if not text:continue
 rows=[json.loads(l) for l in text.split('\n')[:-1]];docs_active=docs[name]
 for f in families:
  if counts[f]>=40:continue
  b=change(rows,f)
  if b is None or b==text.encode():continue
  counts[f]+=1
  if '--plan' in sys.argv:print(json.dumps(dict(family=f,name=name,observer=obs,sha256=hashlib.sha256(b).hexdigest())));continue
  status,line,item=read(docs[name],b,obs);det[f]+=status=='NO'
  print(json.dumps(dict(family=f,name=name,observer=obs,sha256=hashlib.sha256(b).hexdigest(),verdict=status,line=line,item=item)),flush=True)
 if all(counts[f]>=40 for f in families):break
print(dict(counts),dict(det),file=sys.stderr)
