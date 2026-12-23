import pathlib,hashlib,json,gzip,base64,tarfile,io,re
P=pathlib.Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
for fn in ['EXERCISES.md','ANSWERS.md']:
 t=(P/fn).read_text()
 for x in re.findall(r'\]\((starts/[^)]+)\)',t):assert (P/x).is_file(),x
 assert len(re.findall(r'^## \d+\. ',t,re.M))==10
def read(p,fs):return b''.join(base64.b64decode((p/f).read_bytes()) for f in fs)
n=0
for fn in ['CAPTURES.jsonl','RETEST.jsonl','EXTRA-MUTANTS.jsonl','EXTRA-MUTANTS-RETRY.jsonl']:
 for r in map(json.loads,(P/fn).read_text().splitlines()):
  for k in ('stdout','stderr'):
   x=r[k];z=read(P,x['chunks']);assert sha(z)==x['gzip_sha256'];raw=gzip.decompress(z);assert len(raw)==x['bytes'] and sha(raw)==x['sha256'];n+=1
print('verified raw capture streams',n)
n=0
for d in sorted((P/'readers').iterdir()):
 idx=json.load(open(d/'COLLECTION.json'));z=read(d,idx['chunks']);assert sha(z)==idx['gzip_sha256'];raw=gzip.decompress(z);assert sha(raw)==idx['tar_sha256'] and len(raw)==idx['tar_bytes']
 with tarfile.open(fileobj=io.BytesIO(raw)) as tf:
  for r in idx['files']:
   b=tf.extractfile(r['source']).read();assert sha(b)==r['logical_sha256'] and len(b)==r['logical_bytes'];n+=1
print('verified reader archive members',n)
