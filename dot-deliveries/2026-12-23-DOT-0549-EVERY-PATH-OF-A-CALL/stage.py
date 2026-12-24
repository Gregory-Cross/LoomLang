import pathlib,json,re,subprocess,hashlib
q=pathlib.Path('q0549').resolve();src=q/'stage';src.mkdir(exist_ok=True);fs=json.loads((q/'public-inputs.json').read_text())['files'];base='875e89adacfd5bb1d9f25c46ac66f5e5d81348d2'
# copy only individually bound base files, no broad repository acquisition
for f in fs:
 if f['commit']!=base:continue
 p=src/f['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((q/'inputs'/f['path']).read_bytes())
p=q/'inputs/cloud-deliveries/2026-12-23-edition-four-whole/patches';log=[]
for i in range(1,8):
 pt=next(p.glob(f'{i}-*.patch'));print('PATCH',pt.name,flush=True);excl=[]
 # Exact original-context full patch dry-run; then separately scope unavailable old paths only.
 r=subprocess.run(['git','apply','--check',str(pt)],cwd=src,capture_output=True,text=True);print('FULL',r.returncode,r.stderr,end='\n');
 for diff in pt.read_text().split('diff --git ')[1:]:
  f=diff.splitlines()[0].split(' ')[0][2:];m=re.search(r'^index ([a-f0-9]+)\.\.([a-f0-9]+)',diff,re.M)
  if m and m[1]!='0'*len(m[1]) and not (src/f).exists():excl.append(f)
 opts=['--exclude='+f for f in excl];z=subprocess.run(['git','apply','--check',*opts,str(pt)],cwd=src,capture_output=True,text=True);print('SCOPED',z.returncode,'excluded',excl,z.stderr,end='\n');row={'patch':pt.name,'full_check_exit':r.returncode,'excluded_unbound':excl,'scope_check_exit':z.returncode};log.append(row)
 if z.returncode:print('STOP SCOPED');break
 z=subprocess.run(['git','apply',*opts,str(pt)],cwd=src,capture_output=True,text=True);row['apply_exit']=z.returncode;print('APPLY',z.returncode,z.stderr,end='\n')
 if z.returncode:break
(q/'delivery/STAGE-STATUS.json').write_text(json.dumps(log,indent=2)+'\n')
