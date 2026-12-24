"""Linux: run a single public mathematical certificate, streamed."""
import sys,json
from pathlib import Path
from finder import check
from start import value
from measure import run
r=json.loads(Path(sys.argv[1]).read_text())
if not check(r['n'],r['proof']):raise SystemExit('Certificate did not pass the independent mathematical check')
lock=Path(sys.argv[3] if len(sys.argv)>3 else 'own-prime.lock');lock.touch(exist_ok=True)
row=run(value(r['n'],r['proof']),'own',True,Path(sys.argv[2]).resolve(),lock.resolve())
print(json.dumps(row,ensure_ascii=False,indent=2))
if not row['matches_expected']:sys.exit(1)
