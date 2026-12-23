import json,pathlib,base64,hashlib,tarfile,gzip,io,tempfile,subprocess,sys
P=pathlib.Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
m=json.loads((P/'SAMPLE-ARCHIVE.json').read_text())
def part(x):
 f=P/x['path']
 if f.exists():b=f.read_bytes()
 else:
  idx=json.loads((P/'ARCHIVE-RECHUNK.json').read_text());b=b''.join((P/y).read_bytes() for y in idx[x['path']]['pieces'])
 assert sha(b)==x['sha256'] and len(b)==x['bytes'];return b
z=base64.b64decode(b''.join(part(x).strip() for x in m['parts'])); assert sha(z)==m['compressed_sha256']
raw=gzip.decompress(z);assert sha(raw)==m['tar_sha256']
with tarfile.open(fileobj=io.BytesIO(raw)) as tf,tempfile.TemporaryDirectory() as tmp:
 t=pathlib.Path(tmp);(t/'delivery').symlink_to(P,target_is_directory=True);(t/'work/runs').mkdir(parents=True)
 for r in m['members']:
  b=tf.extractfile(r['path']).read();assert sha(b)==r['sha256'] and len(b)==r['bytes']
  if r['path'].startswith('author/01-prime'): (t/'work/runs'/pathlib.Path(r['path']).name).write_bytes(b)
 rc=subprocess.run([sys.executable,'-B',str(P/'controls.py'),str(t),str(pathlib.Path(sys.argv[1]).resolve()),str(pathlib.Path(sys.argv[2]).resolve())],timeout=120).returncode
 sys.exit(rc)
