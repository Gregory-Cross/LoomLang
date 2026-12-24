import hashlib,json,pathlib,shutil,subprocess,sys
q=pathlib.Path('q0619')
st=pathlib.Path('/tmp/loom-0619-text-stage');st.mkdir(exist_ok=False)
m=json.loads((q/'public-inputs.json').read_text())
for row in m['files']:
 p=q/'inputs'/row['path'];raw=p.read_bytes()
 assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
 if row['path'].startswith(('compiler/m2/','reference/ocaml/')):
  dest=st/row['path'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
p=q/'inputs/cloud-deliveries/2026-12-24-last-lines-four/series'
scopes=['reference/ocaml/*','compiler/m2/machine/*','compiler/m2/runtime/*','compiler/m2/editions/E4/*']
for name in ('1-evaluator.patch','2-edition.patch','3-compiler.patch','4-judges.patch','5-last-place.patch','6-design.patch','7-lean.patch','8-old-gaps.patch'):
 args=['git','apply','--check',*[f'--include={s}' for s in scopes],str((p/name).resolve())]
 subprocess.run(args,cwd=st,check=True)
 subprocess.run([x for x in args if x!='--check'],cwd=st,check=True)
 print('scope applied',name,flush=True)
