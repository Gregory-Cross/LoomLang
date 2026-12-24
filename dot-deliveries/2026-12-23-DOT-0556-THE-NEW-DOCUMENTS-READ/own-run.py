import pathlib,subprocess,json,csv,hashlib,sys,fcntl,resource,time,collections
r=pathlib.Path(sys.argv[1]);w=r/'work';o=r/'delivery';folder=w/'compiler/m2/editions/E4/tests'
old=list(csv.DictReader((folder/'SET.tsv').open(),delimiter='\t'));new=list(csv.DictReader((w/'added-set.tsv').open(),delimiter='\t'));names=[x['name'] for x in old+new]
allbytes=(folder/'starts.jsonl').read_bytes()+(w/'final-added-starts.jsonl').read_bytes();(w/'combined-starts.jsonl').write_bytes(allbytes)
expect=list(csv.DictReader((folder/'expected.tsv').open(),delimiter='\t'))
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def trip(x):return x['exit'],x['bytes'],x['sha256']
def run(mod):
 with open(r.parent/'loom-workshop-r5/build.lock','w') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:q=subprocess.run(['node',str(o/'compare-run.mjs'),str(mod),str(w/'combined-starts.jsonl')],capture_output=True,timeout=120,preexec_fn=cap)
  except subprocess.TimeoutExpired:return None,'timeout'
  finally:fcntl.flock(lock,fcntl.LOCK_UN)
 if q.returncode:return None,'exit '+str(q.returncode)
 xs=list(map(json.loads,q.stdout.splitlines()));assert len(xs)==len(names)*2
 return xs,'ok'
base,msg=run(o/'model/blind.mjs');assert base is not None,msg
assert len(expect)==len(old)*2
for x,y in zip(base,expect):assert trip(x)==(int(y['exit']),int(y['bytes']),y['sha256']),('baseline old mismatch',y['name'])
(w/'own-baseline.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in base))
results=[];table=[];t=time.monotonic()
for m in json.loads((o/'OWN-MUTATIONS.json').read_text()):
 mod=w/'own-variants'/f"{m['index']:02}-{m['name']}"/'blind.mjs';xs,msg=run(mod)
 row=dict(index=m['index'],name=m['name'],status=msg,old_detected=0,new_detected=0,old_incomplete=0,new_incomplete=0,old_first=None,new_first=None)
 if xs is not None:
  for i,(a,b) in enumerate(zip(base,xs)):
   assert a['index']==b['index'] and a['observer']==b['observer']
   if trip(a)==trip(b):continue
   cohort='old' if i//2<len(old) else 'new';status='detected' if b['exit'] in (0,2) else 'incomplete'
   row[cohort+'_'+status]+=1
   if not row[cohort+'_first']:row[cohort+'_first']=names[i//2]+'/'+a['observer']
   table.append(dict(mutant=m['index'],name=names[i//2],cohort=cohort,observer=a['observer'],status=status,healthy=trip(a),mutant_output=trip(b)))
 results.append(row);print(row,flush=True)
 (w/'own-results.json').write_text(json.dumps(results,indent=2)+'\n')
 (w/'own-changes.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in table))
print('done',len(results),'seconds',round(time.monotonic()-t,2))
