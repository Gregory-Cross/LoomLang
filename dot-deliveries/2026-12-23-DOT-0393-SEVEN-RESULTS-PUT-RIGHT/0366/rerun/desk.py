import sys,pathlib,resource,json,base64,hashlib,io,lzma,tempfile,importlib.util
p=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(p));from record_words import discover
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
index=json.loads((p/'ARCHIVE-INDEX.json').read_text())
def read(k):
 z=index[k];h=hashlib.sha256();size=0;n=0
 with lzma.LZMAFile(io.BytesIO(base64.b64decode(b''.join((p/f).read_bytes().strip()for f in z['chunks']),validate=True)))as f:
  while True:
   line=f.readline()
   if not line:break
   j=json.loads(line);xs=[f.read(j[t+'_bytes'])for t in ('input','stdout','stderr')]
   for t,x in zip(('input','stdout','stderr'),xs):assert hashlib.sha256(x).hexdigest()==j[t+'_sha256']
   for b in [line]+xs:size+=len(b);h.update(b)
   n+=1;yield j,xs
 assert n==z['records'] and size==z['raw_bytes'] and h.hexdigest()==z['sha256']
for k,prefix in [('corpus_records','RECORD'),('ground_records','GROUND')]:
 with tempfile.TemporaryDirectory()as d:
  t=pathlib.Path(d)
  for j,xs in read(k):
   name=j['id']+('-'+j['observer'] if k=='corpus_records' else '')+'.jsonl';(t/name).write_bytes(xs[1])
  a=discover(t)
  for typ,fn in [('fixed_keys','FIXED-KEYS'),('fixed_tags','FIXED-TAGS'),('dynamic_keys','DYNAMIC-KEYS')]:
   old=json.loads((p/(prefix+'-'+fn+'.json')).read_text());r=a[typ];print(k,typ,len(r),len(old),r==old)
d=pathlib.Path(sys.argv[1]).resolve();sys.path.insert(0,str(d))
def module(n,f):
 s=importlib.util.spec_from_file_location(n,d/f);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
check=module('bound_check','check.py');cr=module('bound_cr','compare-r2.py')
old={x['start']:x for x in map(json.loads,(p/'TOOLS-RUN.jsonl').open())}
for j,xs in read('collision_records'):
 if j['id'] not in old:continue
 oo=old[j['id']];a=check.observation(check.lines(xs[1]),{'exit':0,'incomplete':None});got={k:a[k] for k in oo['observation']};row=cr.final_row(xs[1]);print(j['id'],got==oo['observation'],list(row)==oo['final_row'],got)
