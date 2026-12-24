"""Rerun prior E3 draw and stored panel against a fresh source-matched evaluator."""
import sys,pathlib,json,hashlib,collections,subprocess,ast,random
q=pathlib.Path(sys.argv[1]);sys.path[:0]=[str(q/'delivery/code'),str(q/'tree/compiler/m2/machine')]
from panel import pred,compare,h
prior=next((q/'inputs/dot-deliveries').glob('*0562*/panel0553.py'))
tree=ast.parse(prior.read_text());fun=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='fresh_draw');ns={'random':random};exec(compile(ast.Module(body=[fun],type_ignores=[]),'bound fresh_draw','exec'),ns);draw=ns['fresh_draw']
e=q/'e3build/evaluator';assert h(e.read_bytes())=='eea5f67072f0fefebd120d7839e8237c3714d56078f7d3474d95b33f7adcc840'
def main(lo,hi):
 files=sorted((q/'tree/compiler/m2/editions/E3/tests/documents').glob('*.json'));items=[('stored',p.stem,p.read_bytes()[:-1]) for p in files]+[('drawn',str(i),(json.dumps(draw(i),separators=(',',':'))+'\n').encode()) for i in range(500)]
 stats=collections.Counter();rows=[]
 for cohort,name,raw in items[lo:hi]:
  stats[cohort,'offered']+=1
  try:d,b,rs,n=pred(raw)
  except Exception as ex:stats[cohort,'outside']+=1;continue
  stats[cohort,'model']+=1
  for obs,p in rs.items():
   try:
    key=d.get('fixture_key') or d['batch']+'/'+d['start'];assert isinstance(key,str) and '\0' not in key
   except Exception:key='start/unread'
   try:
    a=subprocess.run([str(e),key,obs,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=10)
    r=a.stdout
    if a.returncode==2 and not r and a.stderr:kind='document-refused'
    elif a.returncode:kind='incomplete'
    else:
     rr=[json.loads(l) for l in r.splitlines()]
     if len(rr)==1 and rr[0].get('kind')=='pre-entry':kind='pre-entry'
     elif rr and rr[-1].get('kind')=='public-projection':kind='admitted'
     else:kind='unknown'
    stats[cohort,kind]+=1
    if kind!='admitted':continue
    why,line=compare(p,r);stats[cohort,'exact' if why=='exact' else 'different']+=1
    if why=='exact':stats[cohort,'lines']+=line
    rows.append(dict(cohort=cohort,name=name,observer=obs,pred_sha=h(p),actual_sha=h(r),bytes=len(r),reason=why,first=line))
   except Exception as ex:stats[cohort,'capture-unknown']+=1
 print(lo,hi,repr(sorted(stats.items())),flush=True)
 (q/'panel'/f'e3-{lo}.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
if __name__=='__main__':main(int(sys.argv[2]),int(sys.argv[3]))
