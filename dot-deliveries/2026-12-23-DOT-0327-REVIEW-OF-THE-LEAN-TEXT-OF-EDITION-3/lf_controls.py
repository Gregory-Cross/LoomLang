"""Direct record framing fixture checks, no new executable run."""
from pathlib import Path
import json,importlib.util,sys
Q=Path(sys.argv[1]);P=Q/'work/examples/0000-arithmetic-ordinary.jsonl';b=P.read_bytes();assert b.endswith(b'\n');rr=[json.loads(l) for l in b.split(b'\n')[:-1]];assert rr[-1]['kind']=='public-projection'
# Change only benign synthetic rendered value to a literal Unicode line separator; JSON LF boundaries unchanged.
rr[-1]['projection']['result']='review\u2028example';uni=('\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in rr)+'\n').encode()
res=[]
for side in ('peer','proposed'):
 path=Q/side/'checks/compare.py';spec=importlib.util.spec_from_file_location(side,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 for n,data in [('normal',b),('missing-final-LF',b[:-1]),('embedded-U2028',uni)]:
  try:z=m.answer(0,data,'','ordinary');res.append({'checker':side,'case':n,'pass':True,'result':z['run']['end']['result']})
  except Exception as e:res.append({'checker':side,'case':n,'pass':False,'reason':type(e).__name__+':'+str(e)[:150]})
print(json.dumps(res,ensure_ascii=False,indent=2))
