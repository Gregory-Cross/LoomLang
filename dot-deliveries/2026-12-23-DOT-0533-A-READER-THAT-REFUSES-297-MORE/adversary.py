"""Target unchecked semantic subfields; independent from main 360 panel. No raw export."""
import json,copy,hashlib,pathlib,lzma,csv,collections
from reader import read,wire
p=pathlib.Path('work/compiler/m2/editions/E4/tests')
docs={x['name']:b+b'\n' for x,b in zip(csv.DictReader((p/'SET.tsv').open(),delimiter='\t'),(p/'starts.jsonl').read_bytes().split(b'\n')[:-1])}
done=set()
for n,o,t in map(json.loads,lzma.open(p/'records.jsonl.xz','rt')):
 if not t:continue
 rows=[json.loads(l) for l in t.split('\n')[:-1]]
 def tryone(f,i,fn):
  if f in done:return
  a=copy.deepcopy(rows);fn(a[i]);b=b''.join(map(wire,a));assert b!=t.encode()
  status,line,item=read(docs[n],b,o)
  print(json.dumps(dict(family=f,name=n,observer=o,sha256=hashlib.sha256(b).hexdigest(),verdict=status,line=line,item=item)))
  done.add(f)
 for i,x in enumerate(rows):
  if x.get('transition')=='analysis-select':
   if x.get('accesses'):tryone('analysis-accesses-omitted',i,lambda z:z.update(accesses=[]))
   tryone('analysis-prefix-wrong',i,lambda z:z.update(subject_prefix_before=z['subject_prefix_before']+1))
  if x.get('transition')=='rule-selection' and x.get('rejected'):
   tryone('rule-rejected-witness-omitted',i,lambda z:z.update(rejected=[]))
  if x.get('transition')=='rule-selection' and x.get('selected') and x['selected'].get('accesses'):
   tryone('rule-selected-accesses-omitted',i,lambda z:z['selected'].update(accesses=[]))
  if x.get('kind')=='private-event':
   if x.get('event')=='get':
    for f in x['fragments']:
     if f['phase']=='PositionCheck' and f.get('accesses'):
      tryone('get-index-accesses-omitted',i,lambda z:next(t for t in z['fragments'] if t['phase']=='PositionCheck').update(accesses=[]))
   if x.get('event')=='call':
    for f in x['fragments']:
     if f['phase']=='Quote' and f.get('prepayment'):
      tryone('call-argument-position-wrong',i,lambda z:next(t for t in z['fragments'] if t['phase']=='Quote')['prepayment'][0].update(position=99))
   if x.get('phase')=='Commit':
    def extra(z):
     fs={t['phase']:t for t in z['fragments']};fs['Stage']['alien']=0;fs['Commit']['publication']['alien']=0
    tryone('extra-stage-publication-field',i,extra)
   for f in x['fragments']:
    if f.get('work_certificate'):
     tryone('certified-shift-symbolic-work-wrong',i,lambda z:next(t for t in z['fragments'] if t.get('work_certificate'))['work_certificate']['symbolic_deficit'].update(expression='0'))
 if len(done)>=8:break
