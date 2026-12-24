import pathlib,sys,json,hashlib,time,collections,resource
q=pathlib.Path(sys.argv[1]).resolve()
sys.path[:0]=[str(q/'delivery/checker'),str(q/'tree/compiler/m2/machine')]
import checker,a1_emit
sha=lambda b:hashlib.sha256(b).hexdigest()
starts=q/'tree/compiler/m2/editions/E4/tests/starts.jsonl'
a,b=map(int,sys.argv[2:4])
for j,raw in enumerate(starts.open('rb')):
 if not a<=j<b:continue
 t=time.monotonic()
 try:d=json.loads(raw);name=d.get('start',str(j))
 except Exception as e:print(json.dumps(dict(index=j,start_sha=sha(raw),outcome='invalid JSON',reason=type(e).__name__)),flush=True);continue
 r=dict(index=j,name=name,start_sha=sha(raw))
 try:c,_=a1_emit.emit(raw,'production')
 except Exception as e:r.update(outcome='NO_TEXT',reason=type(e).__name__+': '+str(e)[:150])
 else:
  r.update(text_sha=sha(c),text_bytes=len(c))
  m,why=checker.relation(c,d);r.update(outcome='YES_STATIC' if m is not None else 'NO_STATIC',reason=why)
  if m is not None:r.update(rows=len(m['rows']),groups=len(m['groups']))
 r['seconds']=round(time.monotonic()-t,6);r['rss_kb']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 print(json.dumps(r,ensure_ascii=False),flush=True)
