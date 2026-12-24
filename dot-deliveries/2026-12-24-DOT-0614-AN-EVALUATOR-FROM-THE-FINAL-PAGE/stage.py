"""Prepare the scoped final reference and test set, not an installation."""
from pathlib import Path
import json,hashlib,shutil,subprocess,sys
q=Path(sys.argv[1]).resolve();t=Path(sys.argv[2]).resolve();t.mkdir()
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=json.loads((q/'public-inputs.json').read_text())['files']
for r in rows:
 src=q/'inputs'/r['path']; assert src.stat().st_size==r['bytes'] and H(src)==r['sha256'],r
 if r['path'].startswith(('reference/ocaml/','compiler/m2/editions/')) or r['path']=='.gitattributes':
  dest=t/r['path'];dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
series=q/'inputs/cloud-deliveries/2026-12-24-last-lines-four/series'
for p in sorted(series.glob('*.patch')):
 for check in [True,False]:
  subprocess.run(['git','apply',*(['--check'] if check else []),'--include=reference/ocaml/*','--include=compiler/m2/editions/*',str(p)],cwd=t,check=True)
folder=t/'compiler/m2/editions/E4/tests'
for line in (folder/'SHA256SUMS').read_text().splitlines():
 h,n=line.split('  ',1);assert H(folder/n)==h,n
print('verified',len(rows),'and scoped final test-set sums')
