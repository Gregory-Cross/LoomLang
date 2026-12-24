"""Validate identical staged source and own prior Linux evaluator before reusing it."""
from pathlib import Path
import hashlib, json, shutil
Q=Path(__file__).resolve().parent.parent
old=Q.parent/'q0514/build'; fresh=Q/'prepared/staged'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pairs=[(x,old/x.name) for x in sorted(fresh.glob('*')) if x.is_file()]
pairs.append((next((Q/'inputs/dot-deliveries').glob('*0302*/evaluator/compat.ml')),old/'compat.ml'))
assert len(pairs)==19 and all(sha(a)==sha(b) for a,b in pairs)
exe=old/'evaluator'; assert sha(exe)==(old/'executable.sha256').read_text().split()[0]
# bound 0514 report + workshop build.sh say OCaml 4.14.1 and 18+compat modules.
shutil.copy2(exe,Q/'build/evaluator')
print(json.dumps({'source_matches':[{'name':a.name,'sha256':sha(a)} for a,b in pairs],
'executable_sha256':sha(exe),'compiler':'OCaml 4.14.1','previous_card':'0514','fresh_build':'NOT RUN; slot acquisition reached 120s timeout'},indent=2))
