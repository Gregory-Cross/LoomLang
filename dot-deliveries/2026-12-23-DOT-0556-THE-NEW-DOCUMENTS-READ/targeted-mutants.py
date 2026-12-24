import pathlib,json,csv,hashlib,subprocess,sys,resource,fcntl
r=pathlib.Path(sys.argv[1]);w=r/'work';t=w/'compiler/m2/editions/E4/tests';d=r/'delivery'
docs={}
for f,s in [(t/'starts.jsonl',t/'SET.tsv'),(w/'final-added-starts.jsonl',w/'added-set.tsv')]:
 for x,b in zip(csv.DictReader(s.open(),delimiter='\t'),f.read_bytes().split(b'\n')[:-1]):docs[x['name']]=b+b'\n'
for p in (d/'thirty-starts').glob('*.json'):docs[p.stem]=p.read_bytes()
h=lambda b:hashlib.sha256(b).hexdigest()
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
rows=[]
for i,n,cohort in [(29,'stop-mul-before-quote','old'),(29,'row-top-entry-before','new'),(1,'leading-zero','supplement'),(2,'negative-zero','supplement')]:
 v=next((w/'own-variants').glob(f'{i:02}-*/blind.mjs'));f=w/'targeted-start.json';f.write_bytes(docs[n])
 for o in ('ordinary','linked-exact'):
  with open(r.parent/'loom-workshop-r5/build.lock','w') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   try:
    def go(mod):
     try:
      x=subprocess.run(['node',str(mod),str(f),o],capture_output=True,timeout=12,preexec_fn=cap);return [x.returncode,len(x.stdout),h(x.stdout)]
     except subprocess.TimeoutExpired:return ['timeout',None,None]
    a,b=go(d/'model/blind.mjs'),go(v)
   finally:fcntl.flock(lock,fcntl.LOCK_UN)
  rows.append(dict(index=i,name=n,cohort=cohort,observer=o,start_sha=h(docs[n]),healthy=a,mutant=b,detected=a!=b and a[0] in (0,2) and b[0] in (0,2)))
print(json.dumps(rows,indent=2))
