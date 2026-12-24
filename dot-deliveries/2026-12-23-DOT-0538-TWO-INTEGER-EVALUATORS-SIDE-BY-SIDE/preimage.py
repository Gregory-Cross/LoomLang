import re,pathlib,hashlib,json,sys
q=pathlib.Path('q0538');src=q/'stage';src.mkdir(exist_ok=True)
# Only individually bound base inputs (not general historical checkout).
files=json.loads((q/'public-inputs.json').read_text())['files'];base='875e89adacfd5bb1d9f25c46ac66f5e5d81348d2'
for f in files:
 if f['commit']!=base:continue
 p=src/f['path']; p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((q/'inputs'/f['path']).read_bytes())
