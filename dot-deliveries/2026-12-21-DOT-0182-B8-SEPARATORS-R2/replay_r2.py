"""Replay this packet into a new temp directory and compare all retained bytes."""
import argparse,hashlib,subprocess,sys,tempfile
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('public_source_folder',type=Path)
a=p.parse_args()
base=Path(__file__).resolve().parent
expected=base/'evidence'
with tempfile.TemporaryDirectory(prefix='.r2-replay-',dir=base) as d:
 got=Path(d)/'new'
 subprocess.run([sys.executable,'-B',str(base/'score_r2.py'),str(a.public_source_folder),str(got)],check=True)
 before={f.name for f in expected.iterdir()}
 after={f.name for f in got.iterdir()}
 assert before==after
 for n in sorted(before):
  a0=(expected/n).read_bytes()
  b=(got/n).read_bytes()
  assert a0==b,n
  print(n,len(b),hashlib.sha256(b).hexdigest())
 print(len(before),'evidence files byte-identical; original packet unchanged')
