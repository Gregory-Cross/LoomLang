"""Four ways: actual emitted C, independent model, actual reference, Linux image. No raw records persisted."""
import pathlib,sys,json,hashlib,time,collections,tempfile,importlib.util
import driver,draw,meetings
q=pathlib.Path(sys.argv[1]).resolve();tree=q/'tree';sys.path.insert(0,str(q/'delivery/reader'))
import rule_reader,rule_machine
au,em=driver.modules(tree);ref=q/'build/evaluator';folder=q/'native';shim=q/'delivery/linux'
sha=driver.sha
NAMES=['a-failure-after-two-rejected-heads-names-three-arguments','a-failure-ends-everything-without-a-cut','a-failure-names-one-value-twice','a-failure-passes-every-kind-of-place','a-head-tests-every-tag-below-the-first','a-stop-before-quote-precedes-refusal-and-closes-subjects','a-variable-inside-an-argument-that-is-a-bare-none','names-of-formed-values-in-analysis-and-rules','reader-64-open-containers','rules-count-down-until-none-fits','six-fields-over-analyses-rules-and-compare','the-example-of-the-page']
def stored(profile):
 for n in NAMES:
  d=json.loads((tree/'compiler/m2/editions/E3/tests/documents'/f'{n}.json').read_bytes());d['context']['descriptors']['profile']=profile;yield n,d
def live_ok(b,stdout,ready,rc):
 try:l=json.loads(b)
 except:return False
 return ready==b'R' and l['evidence']=='ok' and l['final_acquired']==l['final_released'] and l['blocks_allocated']==l['blocks_freed'] and l['held_before_close']==l['held_by_walk']==l['backstop_releases']==0 and l['stdout_bytes']==len(stdout) and l['stdout_transport']=='ok' and rc==0 and l['status'] in ('done','report')
def first(a,b,path=''):
 if type(a)!=type(b):return path+' type'
 if isinstance(a,dict):
  for k in sorted(set(a)|set(b)):
   if k not in a or k not in b:return path+'/'+k+' presence'
   z=first(a[k],b[k],path+'/'+k)
   if z:return z
 elif isinstance(a,list):
  if len(a)!=len(b):return path+' length'
  for i,(x,y) in enumerate(zip(a,b)):
   z=first(x,y,path+'/'+str(i))
   if z:return z
 elif a!=b:return path+' value'
def compare(a,b):
 if a==b:return 'exact'
 A=a.splitlines();B=b.splitlines()
 for j,(x,y) in enumerate(zip(A,B),1):
  if x!=y:
   try:return f'{j} '+(first(json.loads(x),json.loads(y)) or 'serialization')
   except:return f'{j} non-json'
 return 'line count'
def get_shelf():
 sp=importlib.util.spec_from_file_location('shelf',tree/'examples/run.py');shelf=importlib.util.module_from_spec(sp);sp.loader.exec_module(shelf)
 p=next((tree/'examples').glob('07*/program.json'));t=json.loads(p.read_bytes())
 for profile in ('a3b-pair','a4-pair'):
  for i in (1,2):
   d,raw,_=shelf.make_start(t,'value',json.loads((p.parent/f'input-{i}.json').read_bytes()));d['context']['descriptors']['profile']=profile;yield f'07-{i}-{profile}',d
def rawdoc(d):return (json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def run_one(name,d,cohort,changed=None,mutfolder=None,observers=('ordinary','linked-exact')):
 raw=rawdoc(d);profile=d['context']['descriptors']['profile'];begin=time.monotonic();base=dict(name=name,cohort=cohort,profile=profile,start_sha=sha(raw));ma=None
 try:
  bundle,_=au.bundle(raw,'production',None,0);text=bundle['program.c'];base['C_sha']=sha(text);base['C_bytes']=len(text)
  m=rule_reader.read(text,d);ma=rule_machine.Machine(m,d,limit=100000);_,end,sample,steps=ma.run();base.update(model_end=end,model_steps=steps,model='complete')
 except Exception as e:base.update(model='incomplete',model_reason=type(e).__name__+': '+str(e)[:180])
 try:
  exe,h=driver.build_bundle(au,raw,mutfolder or folder,shim,profile,changed=changed);assert h==base['C_sha'];base['C_bound']=True
 except Exception as e:
  yield dict(base,status='native unavailable',reason=type(e).__name__+': '+str(e)[:180]);return
 for obs in observers:
  row=dict(base,observer=obs)
  try:
   _,offer,_=em.prepare(raw,obs);rc,b,err,ready,l=driver.native(exe,offer);rr,real,rerr=driver.reference(ref,raw,d,obs)
   clean=live_ok(l,b,ready,rc);pred=ma.printer.render(obs,end,sample) if ma is not None and base.get('model')=='complete' else b''
   if len(real)>8_000_000 or len(b)>8_000_000 or len(pred)>8_000_000:raise ValueError('capture bound')
   final=json.loads(real.split(b'\n')[-2]);actual_end=final.get('projection')
   exact=rc==rr==0 and b==real==pred and not err and not rerr and clean and final.get('kind')=='public-projection'
   row.update(status='exact' if exact else 'difference/incomplete',native_exit=rc,reference_exit=rr,live_clean=clean,native_sha=sha(b),reference_sha=sha(real),model_sha=sha(pred),bytes=len(real),lines=real.count(b'\n'),ending=('failure' if 'failure'in actual_end else 'return' if 'result'in actual_end else 'stop') if actual_end is not None else 'other',native_ref=compare(b,real),model_ref=compare(pred,real) if base.get('model')=='complete' else 'NOT RUN',stderr_bytes=len(err),ref_stderr_bytes=len(rerr),seconds=round(time.monotonic()-begin,6))
   # safe per-line digests for final page-only controls
   if cohort=='six':
    row['last_ten_sha']=[sha(l+b'\n')for l in real.split(b'\n')[:-1][-10:]]
  except Exception as e:row.update(status='incomplete',reason=type(e).__name__+': '+str(e)[:180])
  yield row
def main():
 tag=sys.argv[2];items=stored('a4-pair') if tag=='stored' else get_shelf() if tag=='shelf' else ((str(x['start']),x)for x in meetings.examples()) if tag=='six' else ((str(i),draw.draw(i,'a4-pair') if tag=='fresh' else meetings.meeting(i)) for i in range(int(sys.argv[3]),int(sys.argv[4])))
 for name,d in items:
  for row in run_one(name,d,tag):print(json.dumps(row,ensure_ascii=False,separators=(',',':')),flush=True)
if __name__=='__main__':main()
