"""One explicitly hypothetical naming projection, NOT output of a newer evaluator."""
import json,sys,pathlib
p=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
r=list(map(json.loads,p.read_text().splitlines()))
assert len(r)==9 and [x['event'] for x in r[:-1]]==['entry','local','literal','add','local','literal','add','tuple']
for i in [3,6,7]:
 e=r[i];stage=next(f for f in e['fragments'] if f['phase']=='Stage');pub=next(f['publication'] for f in e['fragments'] if f['phase']=='Commit')
 assert stage['interned']==pub['interned']==(i==6)
 for x in (stage,pub):
  del x['interned']; x['reference']=['formed',{3:1,6:2,7:3}[i]]
  if i==7:x['slots']=[['formed',1],['formed',2]]
 if i==6:e['primitive']['result_source']['reference']=['formed',2]
 if i==7:
  e['fragments'][0]['contribution_reads'][1]['reference']=['formed',2]
  e['source']['operands'][1]['reference']=['formed',2]
a=r[-1]['private_projection_accesses'];assert len(a)==5
for i in [0,1,3]:a[i]['reference']=['formed',3]
a[3]['obtained_reference']=['formed',2];a[4]['reference']=['formed',2]
for e in r:
 e['start']='FRESH-PROJECTION-ONLY'
 if 'start_context' in e:e['start_context']['program']='FRESH-PROJECTION-ONLY'
out.write_text(''.join(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n' for e in r))
