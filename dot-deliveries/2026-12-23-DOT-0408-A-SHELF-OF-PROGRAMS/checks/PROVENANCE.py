"""Read-only hash comparison of publicly bound source locks, no source body analysis."""
import pathlib,json,hashlib,subprocess
p=pathlib.Path(__file__).resolve().parents[2]
i=next((p/'inputs/dot-deliveries').glob('*0302*'))/'evaluator'
x=json.loads((i/'DEPENDENCIES.json').read_text())
for r in x['files']:
 if not (r['path'].startswith('reference/ocaml/') and r['authority']=='source/input lock'):continue
 for commit,label in [('3208040f034c5e68302cc7f29de4a9c4fd25dd5a','historical'),('f2d9b0480f0deb57398248f51657434c8d57fa4d','card-base')]:
  # Hash-only comparison. Never execute this code or inspect other files.
  b=subprocess.check_output(['git','--git-dir=public-queue-r4/repo.git','show',commit+':'+r['path']])
  h=hashlib.sha256(b).hexdigest()
  print(label,r['path'],len(b),h,h==r['sha256'] and len(b)==r['bytes'])
