"""CLI for a resolved, admitted E3 document. Not an E3 reader or evaluator."""
import argparse,json,resource,sys
from pathlib import Path
from bounds import Unknown
from calculator import certify
from checker import check
p=argparse.ArgumentParser();p.add_argument('command',choices=['make','check']);p.add_argument('document',type=Path);p.add_argument('certificate',type=Path);a=p.parse_args()
resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3))
doc=json.loads(a.document.read_bytes())
if a.command=='make':
    try:c=certify(doc)
    except (Unknown,RecursionError) as exc:print('UNKNOWN:',exc,file=sys.stderr);raise SystemExit(3)
    if not check(doc,c):print('REFUSED: produced table failed replay',file=sys.stderr);raise SystemExit(2)
    a.certificate.write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n');print('PASS')
else:
    c=json.loads(a.certificate.read_bytes());ok=check(doc,c);print('PASS' if ok else 'REFUSED');raise SystemExit(0 if ok else 2)
