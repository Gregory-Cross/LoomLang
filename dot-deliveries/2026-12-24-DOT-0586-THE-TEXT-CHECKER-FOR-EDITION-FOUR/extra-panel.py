import pathlib,sys,json,hashlib,importlib.util,time,resource
q=pathlib.Path(sys.argv[1]).resolve();sys.path[:0]=[str(q/'delivery/checker'),str(q/'tree/compiler/m2/machine'),str(q/'delivery')]
import checker,a1_emit,examples
p=q/'delivery/fixtures-0582.py';sp=importlib.util.spec_from_file_location('fixture',p);f=importlib.util.module_from_spec(sp);sp.loader.exec_module(f)
def docs():
 for k in 'ABCDE':yield f'fixture-{k}',f.start(k,4)
 for d in examples.starts(q):yield 'example15-'+d['start'],d
 seen=set()
 for raw in (q/'tree/compiler/m2/editions/E4/tests/starts.jsonl').open('rb'):
  try:d=json.loads(raw);c,_=a1_emit.emit(raw,'production');m,reason=checker.relation(c,d)
  except Exception:continue
  if m is None:continue
  tests={'shared':len(set(m['first']))<len(m['first']),'numeric':len(m['rows'])>100 and any(r['op']=='DIVMOD' for r in m['rows']),'pattern':bool(m['ruled']) and any(r['op']=='ANALYSIS' for r in m['rows'])}
  found=[k for k,v in tests.items() if v and k not in seen]
  if found:
   seen.add(found[0]);yield 'archive-'+found[0],d
  if len(seen)==3:break
if __name__=='__main__':
 for name,d in docs():
  r=dict(name=name);t=time.monotonic()
  raw=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
  try:c,_=a1_emit.emit(raw,'production')
  except Exception as e:r.update(outcome='NO_TEXT',reason=str(e)[:150])
  else:
   m,why=checker.relation(c,d);r.update(outcome='YES_STATIC' if m else 'NO_STATIC',reason=why,bytes=len(c),sha=hashlib.sha256(c).hexdigest())
   if m:r.update(groups=len(m['groups']),rows=len(m['rows']))
  r['seconds']=time.monotonic()-t;r['rss_kb']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss;print(json.dumps(r),flush=True)
