import pathlib,json,hashlib,gzip,base64,tarfile,io,re
P=pathlib.Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
ex=(P/'EXERCISES.md').read_text()
assert sha(ex.encode())=='7450bda2ff1cb61ecf0e855463c3e92cb51cdd6ed037c925e40dbebe3fd2ee63'
blocks=re.split(r'^## (\d+)\. ',ex,flags=re.M)[1:]
assert len(blocks)==20
for i,s in zip(blocks[::2],blocks[1::2]):
 s=s.split('\n[Run it]:')[0];assert len(s.split())<250,(i,len(s.split()));assert s.count('Hint:')==1,(i,s)
 print('Exercise',i,len(s.split()),'words, 1 hint')
for x in re.findall(r'\]\((starts/[^)]+)\)',(P/'ANSWERS.md').read_text()):assert (P/x).is_file(),x
pred={r['start']:r for r in json.load(open(P/'PREDICTIONS.json'))};runs=[json.loads(s) for s in open(P/'RUNS.jsonl')]
assert len(runs)==34
for r in runs:
 assert r['pass'] and sha((P/pred[r['start']]['file']).read_bytes())==r['input_sha256']
def zread(p,fs):return b''.join(base64.b64decode((p/f).read_bytes()) for f in fs)
for r in map(json.loads,open(P/'CAPTURES.jsonl')):
 for k in ('stdout','stderr'):
  x=r[k];z=zread(P,x['chunks']);assert sha(z)==x['gzip_sha256'];b=gzip.decompress(z);assert len(b)==x['bytes'] and sha(b)==x['sha256']
for d in sorted((P/'readers').iterdir()):
 idx=json.load(open(d/'COLLECTION.json'));z=zread(d,idx['chunks']);assert sha(z)==idx['gzip_sha256'];raw=gzip.decompress(z);assert sha(raw)==idx['tar_sha256'] and len(raw)==idx['tar_bytes']
 with tarfile.open(fileobj=io.BytesIO(raw)) as tf:
  for r in idx['files']:
   b=tf.extractfile(r['source']).read();assert sha(b)==r['logical_sha256'] and len(b)==r['logical_bytes']
 print('Verified reader',d.name,'archive entries',len(idx['files']))
print('All 34 answer input/capture hashes, independent reader archives and final questions validated.')
