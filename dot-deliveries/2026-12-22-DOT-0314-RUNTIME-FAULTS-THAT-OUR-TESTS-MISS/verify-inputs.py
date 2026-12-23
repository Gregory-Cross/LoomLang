"""Recheck exact public card bytes and additional source blobs before native replay."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('input_root',type=Path);p.add_argument('public_tree',type=Path);p.add_argument('evaluator',type=Path);a=p.parse_args();d=Path(__file__).resolve().parent
for root,files in [(a.input_root,json.loads((d/'INPUT_BINDINGS.json').read_bytes())['files']),(a.public_tree,json.loads((d/'PUBLIC-COMPILER-BLOBS.json').read_bytes()))]:
 for x in files:
  f=root/x['path'];assert hashlib.sha256(f.read_bytes()).hexdigest()==x['sha256'],x['path']
 print('checked',len(files),'public file hashes')
assert hashlib.sha256(a.evaluator.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
print('regular Linux evaluator hash checked')
