import sys,pathlib,json
from checkers_compact import *
P=pathlib.Path(sys.argv[1])
# Reuse already read runner semantics with exact alternate generator, no code edits in repo.
import runpy
orig=sys.argv[:]
# Prepare compact graph and model direct; native runner imported via isolated alias in its globals is avoided.
x=next(r for r in json.loads((P/'PANEL.json').read_text())if r['kind']=='mersenne' and r['name']=='historic')
(P/'mersenne-compact-E3.json').write_text(json.dumps(program('mersenne'),separators=(',',':'))+'\n')
(P/'mersenne-compact-START.json').write_text(json.dumps(start('mersenne',x['input'],'historic'),separators=(',',':'))+'\n')
