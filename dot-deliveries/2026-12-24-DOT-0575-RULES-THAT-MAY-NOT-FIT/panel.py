"""Native compiler/evaluator full byte and exit comparison, live aggregate checks, no raw output delivered."""
import pathlib,sys,json,collections,time,hashlib,subprocess,re
import driver,draw
q=pathlib.Path(sys.argv[1]).resolve();tree=q/'work/tree';out=q/'work';au,em=driver.modules(tree);ref=out/'eval4/evaluator';folder=out/'native';shim=q/'delivery/linux'
sha=driver.sha
def fresh(lo,hi,profile):
 for i in range(lo,hi):
  d=draw.draw(i,profile);yield str(i),d
def stored(profile):
 names=['a-failure-after-two-rejected-heads-names-three-arguments','a-failure-ends-everything-without-a-cut','a-failure-names-one-value-twice','a-failure-passes-every-kind-of-place','a-head-tests-every-tag-below-the-first','a-stop-before-quote-precedes-refusal-and-closes-subjects','a-variable-inside-an-argument-that-is-a-bare-none','names-of-formed-values-in-analysis-and-rules','reader-64-open-containers','rules-count-down-until-none-fits','six-fields-over-analyses-rules-and-compare','the-example-of-the-page']
 for n in names:
  d=json.loads((tree/'compiler/m2/editions/E3/tests/documents'/f'{n}.json').read_bytes());d['context']['descriptors']['profile']=profile;yield n,d
def live_ok(b,stdout,ready,rc):
 try:l=json.loads(b)
 except:return False
 return ready==b'R' and l['evidence']=='ok' and l['final_acquired']==l['final_released'] and l['blocks_allocated']==l['blocks_freed'] and l['held_before_close']==l['held_by_walk']==l['backstop_releases']==0 and l['stdout_bytes']==len(stdout) and l['stdout_transport']=='ok' and (rc!=0 or l['status'] in ('done','report'))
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
 return None
def compare(a,b):
 if a==b:return 'exact'
 A=a.splitlines();B=b.splitlines()
 for j,(x,y) in enumerate(zip(A,B),1):
  if x!=y:
   try:return f'{j} '+(first(json.loads(x),json.loads(y)) or 'serialization')
   except:return f'{j} non-json'
 return 'line count'
def main(items,label,profile):
 c=collections.Counter();why=collections.Counter();ledger=[];h=hashlib.sha256();t0=time.monotonic()
 for name,d in items:
  raw=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode();c['starts']+=1
  t=time.monotonic()
  try:exe,text=driver.build_bundle(au,raw,folder,shim,profile);c['text']+=1
  except subprocess.CalledProcessError as e:c['build refused']+=1;why['build '+e.stderr.decode().splitlines()[-1][:120]]+=1;continue
  except Exception as e:c['no text']+=1;why[type(e).__name__+':'+str(e)[:100]]+=1;continue
  for obs in ('ordinary','linked-exact'):
   try:
    _,offer,_=em.prepare(raw,obs);rc,b,err,ready,l=driver.native(exe,offer);rr,real,rerr=driver.reference(ref,raw,d,obs)
   except Exception as e:c['unknown']+=1;why[type(e).__name__+':'+str(e)[:100]]+=1;continue
   c['offers']+=1;equal=rc==rr and b==real and not err and not rerr;clean=live_ok(l,b,ready,rc)
   c['whole exact' if equal else 'different']+=1;c['clean' if clean else 'not clean']+=1
   if equal:c['bytes']+=len(b);c['lines']+=len(b.splitlines())
   if rc==rr==0 and b:
    try:end=json.loads(b.splitlines()[-1])['projection'];c['failure' if 'failure'in end else 'return' if 'result'in end else 'stop']+=1
    except Exception:c['other end']+=1
   if not equal or not clean:
    z=compare(b,real);why[z]+=(not equal);why['live mismatch']+=(not clean);ledger.append([name,obs,rc,rr,z,clean,sha(b),sha(real)])
   h.update(hashlib.sha256(b).digest());h.update(hashlib.sha256(real).digest())
 print(label,profile,'counts',sorted(c.items()),'why',why.most_common(20),'digest',h.hexdigest(),'seconds',round(time.monotonic()-t0,3),flush=True)
 (out/f'ledger-{profile}-{label}.json').write_text(json.dumps(ledger,indent=2)+'\n')
if __name__=='__main__':
 label=sys.argv[2];profile=sys.argv[3];items=stored(profile) if label=='stored' else fresh(*map(int,label.split('-')),profile)
 main(items,label,profile)
