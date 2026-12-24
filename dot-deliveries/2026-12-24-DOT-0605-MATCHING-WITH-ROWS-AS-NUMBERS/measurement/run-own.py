"""Run the exact packed checker on a six-field certificate; no host verdict."""
import argparse,json
from pathlib import Path
from measure import run
p=argparse.ArgumentParser()
p.add_argument('certificate',type=Path);p.add_argument('evaluator',type=Path);p.add_argument('lock',type=Path)
a=p.parse_args()
x=json.loads(a.certificate.read_text())
try:r=run('packed',{},'own',None,a.evaluator.resolve(),a.lock.resolve(),override=x)
except TimeoutError:p.exit(3,'shared lock timed out before launch\n')
r.pop('expected',None);r.pop('match',None)
print(json.dumps(r,ensure_ascii=False))
raise SystemExit(0 if r['complete'] else 3)
