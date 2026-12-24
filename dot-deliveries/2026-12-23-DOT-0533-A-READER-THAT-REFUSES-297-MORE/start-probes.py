'''Targeted start+record schema alterations, separate from fixed-start blind panel.'''
import pathlib,lzma,csv,hashlib,json,copy,re
from reader import read,wire
p=pathlib.Path('work/compiler/m2/editions/E4/tests');docs={r['name']:b+b'\n' for r,b in zip(csv.DictReader((p/'SET.tsv').open(),delimiter='\t'),(p/'starts.jsonl').read_bytes().split(b'\n')[:-1])}
sha=lambda b:hashlib.sha256(b).hexdigest()
done=set();records=[]
for name,obs,text in map(json.loads,lzma.open(p/'records.jsonl.xz','rt')):
 if obs!='ordinary' or not text:continue
 lines=[json.loads(l) for l in text.split('\n')[:-1]]
 if lines[-1]['kind']!='public-projection':continue
 d=json.loads(docs[name]);records.append((len(text),name,obs,d,lines))
for _,name,obs,d,lines in sorted(records,key=lambda x:(x[0],x[1])):
 def change(label,doc,row):
  if label in done:return
  a=copy.deepcopy(d);xs=copy.deepcopy(lines);doc(a)
  for x in xs:row(x)
  start=wire(a);record=b''.join(map(wire,xs));v,_,_=read(start,record,obs)
  done.add(label);print(json.dumps(dict(case=name,observer=obs,mutation=label,start_sha256=sha(start),record_sha256=sha(record),verdict=v)))
 if 'schedule-extra-member' not in done and type(d['context']['schedule'])==dict:
  change('schedule-extra-member',lambda a:a['context']['schedule'].update(invented=0),lambda x:x.get('start_context',{}).get('schedule',{}).update(invented=0))
 if 'batch-number' not in done:change('batch-number',lambda a:a.update(batch=1),lambda x:x.update(batch=1))
 if 'unknown-profile' not in done and all(n[0]!='prim' for de in d['program']['definitions'].values() for n in de['sites'].values()):
  change('unknown-profile',lambda a:a['context']['descriptors'].update(profile='not-a-profile'),lambda x:x.get('start_context',{}).get('descriptors',{}).update(profile='not-a-profile'))
 if 'negative-zero' not in done:
  # exact source lexical -0; JSON parse treats it as 0 even though E4-a forbids sign
  start,n=re.subn(rb'(?<=[\[,:\s])0(?=[\],}\s])',b'-0',docs[name],count=1)
  if n:
   same_record=b''.join(map(wire,lines));v,_,_=read(start,same_record,obs);done.add('negative-zero');print(json.dumps(dict(case=name,observer=obs,mutation='negative-zero',start_sha256=sha(start),record_sha256=sha(same_record),verdict=v)))
 if len(done)==4:break
