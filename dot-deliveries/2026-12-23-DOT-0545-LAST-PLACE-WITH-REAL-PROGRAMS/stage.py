import pathlib,hashlib,re,subprocess,json,sys
q=pathlib.Path('q0545').resolve();src=q/'stage';src.mkdir(exist_ok=True);base='875e89adacfd5bb1d9f25c46ac66f5e5d81348d2';fs=json.loads((q/'public-inputs.json').read_text())['files']
for f in fs:
 if f['commit']!=base:continue
 p=src/f['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((q/'inputs'/f['path']).read_bytes())
p=q/'inputs/cloud-deliveries/2026-12-23-edition-four-reader/patches';paths=[next(p.glob(f'{i}-*.patch')) for i in range(1,18)];p=q/'inputs/cloud-deliveries/2026-12-23-last-place-final/patches';paths +=[p/x for x in ['1-last-place.patch','2-room-in-driver.patch','3-named-calls.patch','4-kept-tests.patch','5-page-on-fourteen.patch','6-shelf.patch']]
log=[]
for pt in paths:
 print('PATCH',pt.parent.parent.name,pt.name,flush=True)
 matched=[];different=[]
 for diff in pt.read_text().split('diff --git ')[1:]:
  a=diff.splitlines()[0].split(' ')[0][2:];m=re.search(r'^index ([a-f0-9]+)\.\.([a-f0-9]+)',diff,re.M)
  if not m:continue
  old=m[1];f=src/a;b=f.read_bytes() if f.is_file() else None;h=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest() if b is not None else None
  if (h is None if old=='0'*len(old) else h is not None and h.startswith(old)):matched.append(a)
  else:different.append([a,old,h])
 # git apply --check, with original patch contexts all exact, no --3way, no --reject, no whitespace and no fuzz options.
 r=subprocess.run(['git','apply','--check',str(pt)],cwd=src,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);print(r.stdout.decode(),end='')
 row={'patch':pt.parent.parent.name+'/'+pt.name,'check_exit':r.returncode,'index_same':len(matched),'index_different':different};log.append(row)
 if r.returncode:print('STOP FULL APPLICATION',flush=True);break
 r=subprocess.run(['git','apply',str(pt)],cwd=src,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);print(r.stdout.decode(),end='');row['apply_exit']=r.returncode
 if r.returncode:break
 print('APPLIED',flush=True)
(q/'delivery/PATCH-STATUS.json').write_text(json.dumps(log,indent=2)+'\n')
