import json,sys,runpy,hashlib
from pathlib import Path
root,d=map(Path,sys.argv[1:3]);s=runpy.run_path(str(root/'examples/run.py'))
kinds={'06':'value','07':'value','09':'shortest','11':'planarity','12':'polynomial','14':'table'}
d.mkdir(exist_ok=True);rows=[]
for code in kinds:
 p=next((root/'examples').glob(code+'-*'))
 graph=json.loads((p/'program.json').read_text());answers=json.loads((p/'answers.json').read_text())
 for ans in answers[:1]: # first question per program
  x=json.loads((p/ans['input']).read_text());w,c=ans['paid']
  for arm,W,C in [('exact',w,c),('Wshort',w-1,c),('Cshort',w,c-1)]:
   if W<0 or C<0:continue
   x['grant']={'W':W,'C':C}
   doc,_,claim=s['make_start'](graph,kinds[code],x)
   doc['context']['descriptors']['profile']='a4-pair';doc['start']+=f'-e4-{arm}'
   path=d/(code+'-'+arm+'.json');b=s['raw'](doc);path.write_bytes(b)
   rows.append(dict(name=path.stem,code=code,arm=arm,grant=[W,C],proposed_price=[w,c],expected=ans['ending'],sha256=hashlib.sha256(b).hexdigest()))
print(json.dumps(rows,indent=2))
