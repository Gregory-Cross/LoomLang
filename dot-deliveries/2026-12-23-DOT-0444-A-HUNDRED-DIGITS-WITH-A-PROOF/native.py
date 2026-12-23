"""Run on Linux by Dot, pinned patched evaluator, stream-digest all output."""
import hashlib,json,pathlib,subprocess,time,tempfile,sys
D=pathlib.Path(__file__).resolve().parent;exe=pathlib.Path(sys.argv[1]).resolve()
watched={r['kind']+str(r['digits']):r for r in map(json.loads,(D/'RESULTS.jsonl').open())}
def printed(x):return '⟨'+','.join(map(printed,x))+'⟩' if isinstance(x,list) else str(x)
for key in ('check_sqrt23','check_sqrt23003','check_sqrt23004','library0','check_sqrt225','sqrt225','pi25','log225','e25','phi25','check_phi25','check_sqrt2100','sqrt2100','check_sqrt2200'):
 r=watched[key];raw=(D/'starts'/f'{key}.json').read_bytes();doc=json.loads(raw);assert hashlib.sha256(raw).hexdigest()==r['start_sha256']
 t=time.monotonic();h=hashlib.sha256();nb=lines=E=W=C=bad=0;out=pre=None
 with tempfile.TemporaryFile()as err:
  p=subprocess.Popen(['timeout','25',str(exe),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err)
  p.stdin.write(raw);p.stdin.close()
  for line in p.stdout:
   nb+=len(line);lines+=1;h.update(line)
   try:z=json.loads(line)
   except ValueError:bad+=1;continue
   if z.get('kind')=='private-event':W,C=z.get('committed_pair',[W,C]);E=z.get('committed_prefix_after',E)
   if z.get('kind')=='pre-entry':pre=z.get('report')
   if z.get('kind')=='public-projection':out=z.get('projection',{})
  rc=p.wait();err.seek(0);eb=err.read()
 result=out.get('result') if isinstance(out,dict) else None
 exp=printed(r['result'])
 print(json.dumps(dict(case=key,exit=rc,result=result,expected=exp,W=W,C=C,E=E,expectedW=r['W'],expectedC=r['C'],expectedE=r['events'],match=rc==0 and not eb and not bad and (result,W,C,E)==(exp,r['W'],r['C'],r['events']),bytes=nb,lines=lines,sha256=h.hexdigest(),seconds=round(time.monotonic()-t,6),stderr_bytes=len(eb),stderr_sha256=hashlib.sha256(eb).hexdigest(),stderr_head=eb[:200].decode(errors='replace'),pre=pre,bad=bad),ensure_ascii=False),flush=True)
