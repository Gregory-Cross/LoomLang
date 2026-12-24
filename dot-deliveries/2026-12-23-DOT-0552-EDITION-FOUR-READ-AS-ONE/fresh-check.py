import pathlib,subprocess,json,sys,fcntl,resource,hashlib,importlib.util,collections,time,select
p=pathlib.Path(sys.argv[1]);sp=importlib.util.spec_from_file_location('g',p/'delivery/fresh-generate.py');g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
rows=list(map(json.loads,(p/'fresh.jsonl').read_text().splitlines()))
m=subprocess.Popen(['node',str(p/'delivery/fresh-check.mjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1,preexec_fn=cap)
cnt=collections.Counter();bad=[];t=time.monotonic()
with open(p.parent/'loom-workshop-r5/build.lock','w') as lock:
 try:
  for i,op,arm,o,d in g.starts():
   if i%100==0:fcntl.flock(lock,fcntl.LOCK_EX)
   b=(json.dumps(d,separators=(',',':'))+'\n');m.stdin.write(json.dumps(dict(start=b,observer=o))+'\n');m.stdin.flush()
   if not select.select([m.stdout],[],[],12)[0]:raise TimeoutError(i)
   v=json.loads(m.stdout.readline());a=rows[i];agree=(v['exit'],v['sha'])==(a['model'][0],a['model'][2])
   x,y=d['pool']['x'],d['pool']['y'];w,c,result=g.tariff(op,x,y)
   if x==y:good=v['exit']==2 and v['projection'] is None;tag='document-refusal'
   else:
    proj=v['projection'] or {};good=v['exit']==0 and v['requested'][0]==w
    tag='work' if arm=='W-1' else 'construction' if arm=='C-1' else 'return'
    if tag=='return':
     expected='⟨'+str(result[0])+','+str(result[1])+'⟩' if isinstance(result,tuple) else result
     good=good and proj.get('result')==expected and v['debit']==[w,c] and v['requested']==[w,c]
    else:good=good and proj.get('stop')=={'axis':tag} and v['debit']==[0,0]
    if o=='linked-exact':
     selected=[w,c] if tag=='return' else [0,0]
     avail=[d['grant']['W']-3-(w if tag=='return' else 0),d['grant']['C']-(c if tag=='return' else 0)]
     good=good and proj['selected_debit']==selected and proj['available']==avail
   cnt[op,arm,tag,'match' if good and agree else 'difference']+=1
   if not (good and agree):bad.append(dict(i=i,op=op,arm=arm,tag=tag,hash=v['sha'],digest_agrees=agree))
   if i%100==99:fcntl.flock(lock,fcntl.LOCK_UN)
 finally:
  fcntl.flock(lock,fcntl.LOCK_UN);m.stdin.close();m.terminate();m.wait(timeout=10)
print(json.dumps(dict(counts=[(*k,n) for k,n in sorted(cnt.items())],differences=bad,seconds=round(time.monotonic()-t,3)),indent=2))
